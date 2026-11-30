import re
from datetime import timedelta
from itertools import product
from unittest.mock import patch
from urllib.parse import urlencode

from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError, connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from accounts.models import Role, User
from audit.models import HistoryObject, OperationHistory
from audit.services import EXPIRY_REASON
from reservations import services as reservations
from reservations.models import Reservation, ReservationStatus as R

from . import services
from .models import Equipment, EquipmentStatus as S


FORM = "application/x-www-form-urlencoded"
HOUR = timedelta(hours=1)
TICK = timedelta(microseconds=1)


class EquipmentStatusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username="status-admin", role=Role.ADMIN)
        cls.student = User.objects.create_user(username="status-student", role=Role.STUDENT)
        cls.peer = User.objects.create_user(username="status-peer", role=Role.STUDENT)
        cls.teacher = User.objects.create_user(username="status-teacher", role=Role.TEACHER)
        cls.inactive = User.objects.create_user(username="status-inactive", role=Role.ADMIN, is_active=False)
        cls.flagged = User.objects.create_user(username="status-flagged", role=Role.STUDENT,
                                               is_staff=True, is_superuser=True)
        cls.device = Equipment.objects.create(number="设备+A&", name="STATUS-PRIVATE-DEVICE", category="光学",
                                              location="A101", description="原始说明")
        cls.other = Equipment.objects.create(number="OTHER-STATUS", name="别的设备", category="光学", location="A102")

    def setUp(self):
        self.at = (timezone.now().astimezone(reservations.BEIJING) + timedelta(days=1)).replace(
            hour=12, minute=0, second=0, microsecond=0,
        )
        self.start = self.at + timedelta(days=1)
        self.detail = reverse("equipment-detail", args=[self.device.pk])
        self.status = reverse("equipment-status", args=[self.device.pk])
        self.history = reverse("equipment-history", args=[self.device.pk])
        self.listing = reverse("admin-reservation-list") + "?" + urlencode({"equipment": self.device.number})
        self.client = Client(enforce_csrf_checks=True, HTTP_HOST="localhost")
        self.client.force_login(self.admin)

    def reservation(self, start=None, status=R.PENDING, device=None):
        start = start or self.start
        return Reservation.objects.create(equipment=device or self.device, applicant=self.student,
                                          start_at=start, end_at=start + HOUR, applied_at=self.at - HOUR,
                                          status=status)

    def snapshots(self):
        return tuple(list(model.objects.order_by("pk").values())
                     for model in (Equipment, Reservation, OperationHistory))

    def token(self, client=None):
        response = (client or self.client).get(self.status)
        return re.search(r'name="csrfmiddlewaretoken" value="([A-Za-z0-9]+)"', response.content.decode())[1]

    def post(self, status, *, token=None, path=None):
        data = urlencode({"status": status, "csrfmiddlewaretoken": token or self.token()})
        return self.client.post(path or self.status, data, content_type=FORM)

    def raw_window(self, start, end):
        return tuple(value.strftime("%Y-%m-%dT%H:%M") for value in (start, end))

    def assert_no_business_queries(self, captured):
        for item in captured:
            self.assertNotRegex(item["sql"], r"FOR UPDATE|clock_timestamp|equipment_equipment|"
                               r"reservations_reservation|audit_operationhistory")

    def test_confirmation_abandon_and_encoded_manual_filter_do_not_trigger_expiry(self):
        self.reservation(self.at - 2 * HOUR)
        before = self.snapshots()
        with CaptureQueriesContext(connection) as captured:
            detail = self.client.get(self.detail)
            form = self.client.get(self.status)
            self.client.get(self.detail)
        for path in (self.status, self.history, self.listing):
            self.assertContains(detail, f'href="{path}"')
        for expected in (self.device.number, "确认变更", "放弃并返回设备详情", f'action="{self.status}"',
                         f'href="{self.detail}"', "csrfmiddlewaretoken", *S.values):
            self.assertContains(form, escape(expected) if expected == self.device.number else expected)
        for item in captured:
            self.assertNotRegex(item["sql"], r"FOR UPDATE|clock_timestamp|reservations_reservation|audit_operationhistory")
        self.assertEqual(self.snapshots(), before)

    def test_transition_matrix_and_exact_history(self):
        self.reservation()
        token = self.token()
        for before, target in product(S, repeat=2):
            with self.subTest(before=before, target=target):
                Equipment.objects.filter(pk=self.device.pk).update(status=before)
                devices, bookings, history = self.snapshots()
                response = self.post(target, token=token)
                if before == target:
                    self.assertContains(response, "未变化")
                    self.assertEqual(self.snapshots(), (devices, bookings, history))
                else:
                    self.assertContains(response, f"状态已从「{before.label}」变更为「{target.label}」")
                    self.assertContains(response, f'href="{self.listing}"')
                    new_devices, new_bookings, new_history = self.snapshots()
                    self.assertEqual(new_devices, [{**row, "status": target} if row["id"] == self.device.pk else row
                                                   for row in devices])
                    self.assertEqual(new_bookings, bookings)
                    self.assertEqual(new_history[:-1], history)
                    entry = new_history[-1]
                    self.assertEqual({key: entry[key] for key in (
                        "equipment_id", "reservation_id", "object_type", "action", "before_status", "after_status",
                        "actor_type", "actor_id", "reason",
                    )}, {"equipment_id": self.device.pk, "reservation_id": None, "object_type": HistoryObject.EQUIPMENT,
                         "action": "equipment_status", "before_status": before, "after_status": target,
                         "actor_type": "admin", "actor_id": self.admin.pk, "reason": ""})
                    self.assertLessEqual(entry["decision_at"], entry["recorded_at"])
                    self.assertContains(self.post(target, token=token), "未变化")
                    self.assertEqual(self.snapshots(), (new_devices, new_bookings, new_history))
                self.assertContains(response, f'href="{self.detail}"')
                self.assertContains(response, f'href="{self.history}"')
                self.assertNotContains(response, '<form method="post"')

    def test_malformed_requests_do_not_locate_devices(self):
        token = self.token()
        base = f"csrfmiddlewaretoken={token}&".encode()
        before = self.snapshots()
        forms = [b"", b"status=", b"status=retired", b"status=maintenance&status=disabled", b"status=%QZ",
                 b"status=%ff", b"status=\xff", b"status=maintenance&", b"=unused&status=maintenance",
                 b"status=maintenance&&", b"status=maintenance&pk=999", b"status=disabled&actor_id=1",
                 b"status=disabled&role=admin", b"status=disabled&number=hijack", b"status=disabled&name=changed",
                 b"status=disabled&description=changed", b"status=disabled&csrfmiddlewaretoken=" + token.encode()]
        locations = (self.status, reverse("equipment-status", args=[self.other.pk + 100_000]))
        for path in locations:
            for body in forms:
                with self.subTest(path=path, body=body), CaptureQueriesContext(connection) as captured:
                    response = self.client.post(path, base + body, content_type=FORM, HTTP_X_CSRFTOKEN=token)
                    self.assertEqual(response.status_code, 400)
                    self.assertNotContains(response, self.device.name, status_code=400)
                self.assert_no_business_queries(captured)
            for method, body, content_type, code in (
                ("POST", b'{"status": "disabled"}', "application/json", 400),
                ("POST", b"status=disabled&csrfmiddlewaretoken=", FORM, 400),
                ("POST", base + b"status=disabled", FORM + ";charset=iso-8859-1", 400),
                ("PUT", base + b"status=disabled", FORM, 405),
                ("DELETE", base + b"status=disabled", FORM, 405),
            ):
                with self.subTest(path=path, method=method, content_type=content_type), CaptureQueriesContext(connection) as captured:
                    response = self.client.generic(method, path, body, content_type, HTTP_X_CSRFTOKEN=token)
                    self.assertEqual(response.status_code, code)
                self.assert_no_business_queries(captured)
            with CaptureQueriesContext(connection) as captured:
                response = self.client.post(path, {"csrfmiddlewaretoken": token, "status": "disabled",
                                                   "file": SimpleUploadedFile("payload.txt", b"text")})
            self.assertEqual(response.status_code, 400)
            self.assert_no_business_queries(captured)
        self.assertEqual(self.snapshots(), before)

    def test_no_csrf_and_wrong_csrf_never_locate_device(self):
        token = self.token()
        self.reservation(self.at - 2 * HOUR)
        before = self.snapshots()
        for path, body in product((self.status, reverse("equipment-status", args=[self.other.pk + 100_000])),
                                  (b"status=maintenance", b"status=maintenance&csrfmiddlewaretoken=" + b"A" * len(token))):
            with self.subTest(path=path, body=body), CaptureQueriesContext(connection) as captured:
                response = self.client.post(path, body, content_type=FORM)
                self.assertNotContains(response, self.device.name, status_code=403)
            self.assert_no_business_queries(captured)
        body = urlencode({"status": S.MAINTENANCE, "csrfmiddlewaretoken": token})
        with CaptureQueriesContext(connection) as captured:
            response = self.client.post(self.status, body, content_type=FORM, HTTP_ORIGIN="https://invalid.example")
            self.assertNotContains(response, self.device.name, status_code=403)
        self.assert_no_business_queries(captured)
        self.assertEqual(self.snapshots(), before)

    def test_unauthorized_matrix_with_existing_and_missing_objects(self):
        due = self.reservation(self.at - 2 * HOUR)
        services.change_equipment_status(self.admin, self.device.pk, S.MAINTENANCE)
        before = self.snapshots()
        cases = [(None, 302), (self.inactive, 302), (self.student, 403), (self.peer, 403), (self.teacher, 403),
                 (self.flagged, 403)]
        for user, expected in cases:
            for pk in (self.device.pk, self.other.pk + 100_000):
                status_url = reverse("equipment-status", args=[pk])
                history_url = reverse("equipment-history", args=[pk])
                listing = self.listing if pk == self.device.pk else reverse("admin-reservation-list") + "?equipment=MISSING"
                for method, path in (("GET", status_url), ("GET", history_url), ("GET", history_url + "?role=admin"),
                                     ("POST", status_url), ("GET", listing)):
                    with self.subTest(user=user, pk=pk, method=method, path=path):
                        # Exercise the authenticated route guard after the separately tested CSRF middleware.
                        client = Client(HTTP_HOST="localhost")
                        if user is not None:
                            client.force_login(user)
                        with CaptureQueriesContext(connection) as captured:
                            response = (client.get(path) if method == "GET" else client.post(
                                path, "status=disabled&csrfmiddlewaretoken=fake&role=admin", content_type=FORM,
                            ))
                        self.assertEqual(response.status_code, expected)
                        self.assertNotIn(self.device.name.encode(), response.content)
                        self.assertNotIn(self.admin.username.encode(), response.content)
                        self.assertNotIn(self.student.username.encode(), response.content)
                        self.assert_no_business_queries(captured)
        self.assertEqual(self.snapshots(), before)
        self.assertEqual(Reservation.objects.get(pk=due.pk).status, R.PENDING)
        for user in (self.student, self.peer, self.teacher, self.flagged):
            self.client.force_login(user)
            page = self.client.get(self.detail)
            self.assertContains(page, "维修")
            for path in (self.status, self.history, self.listing):
                self.assertNotContains(page, f'href="{path}"')

    def test_service_guards_and_detects_stale_account_after_lock(self):
        before = self.snapshots()
        for user in (self.student, self.teacher, self.inactive, self.flagged):
            with self.subTest(user=user), CaptureQueriesContext(connection) as captured:
                with self.assertRaises(PermissionDenied):
                    services.change_equipment_status(user, self.device.pk, S.MAINTENANCE)
                with self.assertRaises(PermissionDenied):
                    services.get_equipment_history(user, self.device.pk)
            self.assert_no_business_queries(captured)
        with CaptureQueriesContext(connection) as captured, self.assertRaises(ValueError):
            services.change_equipment_status(self.admin, self.device.pk, "bogus")
        self.assert_no_business_queries(captured)
        for attrs in ({"is_active": False}, {"role": Role.STUDENT}):
            with self.subTest(attrs=attrs):
                User.objects.filter(pk=self.admin.pk).update(is_active=True, role=Role.ADMIN)
                User.objects.filter(pk=self.admin.pk).update(**attrs)
                with CaptureQueriesContext(connection) as captured, self.assertRaises(PermissionDenied):
                    services.change_equipment_status(self.admin, self.device.pk, S.DISABLED)
                sql = [item["sql"] for item in captured]
                self.assertTrue(any("FOR UPDATE" in statement for statement in sql))
                self.assertFalse(any("clock_timestamp" in statement for statement in sql))
                missing = self.other.pk + 100_000
                with self.assertRaises(PermissionDenied):
                    services.change_equipment_status(self.admin, missing, S.DISABLED)
                for pk in (self.device.pk, missing):
                    with CaptureQueriesContext(connection) as captured, self.assertRaises(PermissionDenied):
                        services.get_equipment_history(self.admin, pk)
                    self.assert_no_business_queries(captured)
                self.assertEqual(self.snapshots(), before)

    def test_sql_order_single_status_column_and_read_only_target_history(self):
        self.reservation(self.at - 2 * HOUR)
        with CaptureQueriesContext(connection) as captured:
            services.change_equipment_status(self.admin, self.device.pk, S.MAINTENANCE)
        sql = [item["sql"] for item in captured]
        lock = next(i for i, q in enumerate(sql) if '"equipment_equipment"' in q and "FOR UPDATE" in q)
        auth = next(i for i, q in enumerate(sql) if '"accounts_user"' in q)
        reread = next(i for i, q in enumerate(sql) if '"equipment_equipment"."status"' in q and q.startswith("SELECT"))
        clocks = [i for i, q in enumerate(sql) if "clock_timestamp()" in q]
        update = next(i for i, q in enumerate(sql) if q.startswith('UPDATE "equipment_equipment"'))
        audit = next(i for i, q in enumerate(sql) if q.startswith('INSERT INTO "audit_operationhistory"'))
        self.assertEqual(len(clocks), 1)
        self.assertEqual(sorted((lock, auth, reread, *clocks, update, audit)), [lock, auth, reread, *clocks, update, audit])
        self.assertEqual(re.findall(r'"(\w+)"\s*=', sql[update].split(" WHERE ")[0]), ["status"])
        self.assertIn("STATEMENT_TIMESTAMP()", sql[audit])
        services.change_equipment_status(self.admin, self.device.pk, S.DISABLED)
        services.change_equipment_status(self.admin, self.other.pk, S.MAINTENANCE)
        rows = list(OperationHistory.objects.filter(equipment=self.device).order_by("recorded_at", "pk"))
        before = self.snapshots()
        for _ in range(2):
            with CaptureQueriesContext(connection) as captured:
                page = self.client.get(self.history)
            sql = "\n".join(item["sql"] for item in captured)
            self.assertIn("WHERE h.equipment_id =", sql)
            self.assertNotRegex(sql, r"FOR UPDATE|clock_timestamp|reservations_reservation|\b(?:UPDATE|INSERT|DELETE)\b")
            self.assertContains(page, "记录时间（北京时间）")
            self.assertContains(page, "判定时刻（北京时间）")
            self.assertContains(page, "变更设备状态", count=2)
            self.assertContains(page, self.admin.username + "（账号 ID " + str(self.admin.pk) + "）", count=2)
            self.assertNotContains(page, self.other.number)
            self.assertNotContains(page, '<form')
            for row in rows:
                for at in (row.decision_at, row.recorded_at):
                    text = at.astimezone(reservations.BEIJING).replace(tzinfo=None).isoformat(sep=" ")
                    self.assertContains(page, text)
            self.assertEqual([row["id"] for row in page.context["history"]], [row.pk for row in rows])
            self.assertEqual(self.snapshots(), before)

    def test_empty_missing_and_history_http_method(self):
        self.assertContains(self.client.get(self.history), "暂无设备状态变更记录")
        with patch.object(services, "read_equipment_history", side_effect=DatabaseError("internal detail")):
            failed = self.client.get(self.history)
        self.assertContains(failed, "暂时无法读取设备状态历史", status_code=503)
        self.assertNotContains(failed, "internal detail", status_code=503)
        self.assertEqual(self.client.post(self.history, HTTP_X_CSRFTOKEN=self.token()).status_code, 405)
        missing = self.other.pk + 100_000
        self.assertEqual(self.client.get(reverse("equipment-status", args=[missing])).status_code, 404)
        self.assertEqual(self.client.get(reverse("equipment-history", args=[missing])).status_code, 404)
        self.assertEqual(self.post(S.DISABLED, path=reverse("equipment-status", args=[missing])).status_code, 404)

    def test_old_basic_edit_and_status_in_both_orders_preserve_each_other(self):
        edit_url = reverse("equipment-edit", args=[self.device.pk])
        client = Client(HTTP_HOST="localhost")
        client.force_login(self.admin)
        for status_first, target in ((True, S.MAINTENANCE), (False, S.DISABLED)):
            self.assertEqual(client.get(edit_url).status_code, 200)
            fields = dict(name=f"基本资料-{target}", category=self.device.category, location=self.device.location,
                          description=self.device.description)
            if status_first:
                self.post(target)
            self.assertEqual(client.post(edit_url, fields).status_code, 302)
            if not status_first:
                self.post(target)
            self.device.refresh_from_db()
            self.assertEqual((self.device.name, self.device.status), (fields["name"], target))

    def test_unavailable_blocks_only_new_or_approved_paths_manual_filter_runs_expiry(self):
        pending = self.reservation()
        approved = self.reservation(self.start + HOUR, R.APPROVED)
        due = self.reservation(self.at - 2 * HOUR)
        other_due = self.reservation(self.at - 2 * HOUR, device=self.other)
        for status in (S.MAINTENANCE, S.DISABLED):
            before = self.snapshots()
            self.assertContains(self.post(status), "已有预约没有被自动更改")
            after = self.snapshots()
            self.assertEqual(after[1], before[1])
            self.assertEqual(after[2][:-1], before[2])
            with patch.object(reservations, "_decision_time", return_value=self.at):
                # Business access can lawfully expire a due target even when an action is then rejected.
                self.assertEqual(reservations.submit_reservation(self.peer, self.device.pk, *self.raw_window(
                    self.start + 2 * HOUR, self.start + 3 * HOUR)).outcome, "unavailable")
                self.assertEqual(reservations.approve_reservation(self.admin, pending.pk), "unavailable")
        due.refresh_from_db()
        self.assertEqual(due.status, R.EXPIRED)
        retained = self.reservation(self.at - 3 * HOUR)
        self.client.get(self.history)
        retained.refresh_from_db()
        self.assertEqual(retained.status, R.PENDING)
        with patch.object(reservations, "_decision_time", return_value=self.at):
            self.assertEqual(self.client.get(self.listing).status_code, 200)
        self.assertEqual(Reservation.objects.get(pk=retained.pk).status, R.EXPIRED)
        self.assertEqual(Reservation.objects.get(pk=other_due.pk).status, R.PENDING)
        self.assertEqual(Reservation.objects.get(pk=pending.pk).status, R.PENDING)
        self.assertEqual(Reservation.objects.get(pk=approved.pk).status, R.APPROVED)

    def test_manual_handling_preserves_bookings_until_authorized_actions(self):
        pending = self.reservation(self.start)
        pending_cancel = self.reservation(self.start + HOUR)
        started = self.reservation(self.at)
        ended = self.reservation(self.at - 2 * HOUR)
        approved_future = self.reservation(self.start + 2 * HOUR, R.APPROVED)
        approved_current = self.reservation(self.at - HOUR / 2, R.APPROVED)
        approved_ended = self.reservation(self.at - HOUR, R.APPROVED)
        terminal = self.reservation(self.at - HOUR, R.REJECTED)
        unrelated = self.reservation(self.at - 2 * HOUR, device=self.other)

        def effective(rows):
            return {row["id"] for row in rows if row["end_at"] > self.at and (
                row["status"] == R.APPROVED or row["status"] == R.PENDING and row["start_at"] > self.at
            )}

        expected = {pending.pk, pending_cancel.pk, approved_future.pk, approved_current.pk}
        for target in (S.MAINTENANCE, S.DISABLED):
            before = self.snapshots()
            self.assertContains(self.post(target), "已有预约没有被自动更改")
            after = self.snapshots()
            self.assertEqual(after[1], before[1])
            self.assertEqual(effective(after[1]), effective(before[1]))
            self.assertEqual(after[2][:-1], before[2])

        reason = "故障需人工取消"
        with patch.object(reservations, "_decision_time", return_value=self.at):
            response = self.client.get(self.listing)
            self.assertEqual(response.status_code, 200)
            self.assertEqual({row["id"] for row in response.context["records"]}, expected)
            self.assertEqual(reservations.reject_reservation(self.admin, pending.pk, "故障需人工拒绝"), "rejected")
            for eligible in (pending_cancel, approved_current):
                self.assertEqual(reservations.cancel_admin_reservation(self.admin, eligible.pk, reason).outcome, "cancelled")
            self.assertEqual(reservations.cancel_admin_reservation(self.admin, approved_ended.pk, reason).outcome, "ended")
            self.client.force_login(self.student)
            self.assertContains(self.client.get(reverse("reservation-result", args=[approved_current.pk])), reason)
            self.client.force_login(self.peer)
            self.assertNotContains(self.client.get(reverse("reservation-result", args=[approved_current.pk])), reason,
                                   status_code=404)

        for row in (started, ended):
            self.assertEqual(Reservation.objects.get(pk=row.pk).status, R.EXPIRED)
            self.assertEqual(OperationHistory.objects.get(reservation=row).reason, EXPIRY_REASON)
        for row in (approved_future, approved_ended, terminal, unrelated):
            self.assertEqual(Reservation.objects.get(pk=row.pk).status, row.status)
            self.assertFalse(OperationHistory.objects.filter(reservation=row).exists())

    def test_recovery_future_boundary_terminal_conflict_and_separate_labels(self):
        for previous in (S.MAINTENANCE, S.DISABLED):
            with self.subTest(previous=previous):
                services.change_equipment_status(self.admin, self.device.pk, previous)
                start = self.start + (0 if previous == S.MAINTENANCE else 3) * HOUR
                future = self.reservation(start)
                exact = self.reservation(self.at)
                past = self.reservation(self.at - 2 * HOUR)
                terminal = [self.reservation(self.at - 3 * HOUR, status) for status in (R.REJECTED, R.CANCELLED, R.EXPIRED)]
                old_bookings = self.snapshots()[1]
                self.post(S.AVAILABLE)
                self.assertEqual(self.snapshots()[1], old_bookings)
                with patch.object(reservations, "_decision_time", return_value=self.at):
                    self.assertEqual(reservations.approve_reservation(self.admin, future.pk), "approved")
                    self.assertEqual(reservations.submit_reservation(self.peer, self.device.pk,
                                     *self.raw_window(start, start + HOUR)).outcome, "conflict")
                    self.assertEqual(reservations.submit_reservation(self.peer, self.device.pk,
                                     *self.raw_window(start + HOUR, start + 2 * HOUR)).outcome, "created")
                    self.assertEqual(reservations.submit_reservation(self.peer, self.device.pk,
                                     *self.raw_window(self.at - HOUR, self.at)).outcome, "invalid_time")
                    self.client.force_login(self.student)
                    for path in (reverse("reservation-list"), reverse("reservation-result", args=[future.pk])):
                        page = self.client.get(path)
                        for expected in ("设备当前状态", "预约状态", "可用", "已批准"):
                            self.assertContains(page, expected)
                    self.client.force_login(self.peer)
                    self.assertEqual(self.client.get(reverse("reservation-result", args=[future.pk])).status_code, 404)
                    self.client.force_login(self.admin)
                for row in (exact, past):
                    self.assertEqual(Reservation.objects.get(pk=row.pk).status, R.EXPIRED)
                    entry = OperationHistory.objects.get(reservation=row)
                    self.assertEqual((entry.action, entry.actor_type, entry.actor_id, entry.reason, entry.decision_at),
                                     ("expire", "system", None, EXPIRY_REASON, self.at))
                for row in terminal:
                    self.assertEqual(Reservation.objects.get(pk=row.pk).status, row.status)
                    self.assertFalse(OperationHistory.objects.filter(reservation=row).exists())

    def test_confirmed_write_failure_rolls_back_and_result_does_not_offer_retry(self):
        before = self.snapshots()
        token = self.token()
        with patch.object(services, "append_equipment_status", side_effect=DatabaseError("injected")) as append:
            response = self.post(S.DISABLED, token=token)
        append.assert_called_once()
        self.assertContains(response, "本次变更未保存", status_code=503)
        self.assertNotContains(response, "待核查", status_code=503)
        self.assertNotContains(response, '<form', status_code=503)
        self.assertEqual(self.snapshots(), before)
        with patch("equipment.views.change_equipment_status", side_effect=services.EquipmentStatusUnknown) as change:
            response = self.post(S.DISABLED, token=token)
        change.assert_called_once()
        self.assertContains(response, "提交结果待核查", status_code=503)
        self.assertNotContains(response, "本次变更未保存", status_code=503)
        self.assertNotContains(response, '<form', status_code=503)
