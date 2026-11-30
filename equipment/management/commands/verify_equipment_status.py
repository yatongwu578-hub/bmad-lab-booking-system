"""Record Story 3.1 PostgreSQL and loopback HTTP evidence in the guarded test slot."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from http.client import HTTPConnection
from pathlib import Path
from threading import Event, Thread
from time import monotonic_ns
from unittest.mock import patch
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor
from uuid import uuid4
from wsgiref.simple_server import make_server

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand
from django.db import connections, transaction
from django.db.models import Q
from django.urls import reverse

from accounts.models import Role, User
from audit.models import OperationHistory
from equipment import services as equipment
from equipment.models import Equipment, EquipmentStatus as S
from lab_booking.database_config import HOST
from lab_booking.test_runner import IsolatedPostgresRunner
from reservations import services as reservations
from reservations.management.commands.verify_admin_cancellation import AdminCancellationExperiment
from reservations.management.commands.verify_admin_reservations import database_snapshot
from reservations.management.commands.verify_own_cancellation import CancellationWSGI
from reservations.management.commands.verify_own_reservations import CLOCK, EQUIPMENT, HISTORY, RESERVATIONS
from reservations.management.commands.verify_reservation_transactions import (
    PROBE, QuietHandler, ThreadedServer, is_account_recheck, observe_decision, query, require, target, url, wait_for, window,
)
from reservations.models import Reservation, ReservationStatus as R


HOUR = timedelta(hours=1)
FAULT_STATUS = "invalid_status"
REASON = "设备故障，确认人工处置"
CHANGED = "状态已从"
SAME = "状态未变化"
REAL_EQUIPMENT_DECISION = equipment._decision_time
UPDATE = f'UPDATE {EQUIPMENT} SET "status" = %s WHERE {EQUIPMENT}."id" = %s'
HISTORY_READ = "FROM public.audit_operationhistory AS h"


def observe_equipment_decision(connection):
    value = REAL_EQUIPMENT_DECISION(connection)
    trace = PROBE.get()
    if trace is not None:
        trace["decisions"].append(value)
    return value


class StatusWSGI(CancellationWSGI):
    def get_response(self, request):
        case = self.cases.get(request.headers.get("X-Story21-Probe"))
        if case is None:
            return super().get_response(request)
        trace, controls = case
        app = connections["default"]

        def observe(execute, sql, params, many, context):
            if PROBE.get() is trace:
                if sql == UPDATE and controls.get("fault") == "status-write":
                    trace["equipment_update_fault"] = dict(intended=list(params), submitted=[FAULT_STATUS, params[1]])
                    params = (FAULT_STATUS, params[1])
                if "FOR UPDATE" in sql and controls.get("before_device_lock") and not trace.get("reached_device_lock"):
                    trace["reached_device_lock"] = monotonic_ns()
                    controls["before_device_lock"]()
                if HISTORY_READ in sql and "h.equipment_id" in sql:
                    trace["device_history_reads"] = [*trace.get("device_history_reads", ()), dict(sql=sql, params=list(params))]
            return execute(sql, params, many, context)

        with app.execute_wrapper(observe):
            return super().get_response(request)


class StatusExperiment(AdminCancellationExperiment):
    @staticmethod
    def filter_path(device):
        return reverse("admin-reservation-list") + "?" + urlencode({"equipment": device.number})

    def status_post(self, actor, dev, status, *, control=None):
        path = url("equipment-status", dev.pk)
        return self.prepare(self.pair(actor, path), path, {"status": status},
                            control={"capture_principal": True, **(control or {})})

    def assert_transition_trace(self, result, actor, dev, status, *, writes=2, commits=1):
        trace = result["server"]
        entries = trace["bindings"]
        lock, = [i for i, item in enumerate(entries) if "FOR UPDATE" in item["sql"]]
        account, = [i for i, item in enumerate(entries) if is_account_recheck(item["sql"])]
        reread, = [i for i, item in enumerate(entries) if item["sql"].startswith(f'SELECT {EQUIPMENT}."number"')]
        clock, = [i for i, item in enumerate(entries) if item["sql"] == CLOCK]
        dml = [i for i, item in enumerate(entries) if item["sql"].startswith(("UPDATE ", "INSERT ", "DELETE "))]
        require(lock < account < reread < clock and len(dml) == writes and all(clock < i for i in dml)
                and trace["lock_acquired_ns"] < entries[clock]["at_ns"], "Unexpected status statement order")
        require(entries[lock]["executed"] == entries[reread]["executed"] == [dev.pk]
                and entries[account]["executed"] == [self.users[actor].pk]
                and trace["principal"]["user_id"] == self.users[actor].pk and trace["pid"] != self.observer_pid,
                "Status query did not use the device and actual administrator scopes")
        require(trace["commit_attempts"] == commits and trace["history_attempts"] == int(writes == 2)
                and len(trace["decisions"]) == 1 and not any(RESERVATIONS in item["sql"] for item in entries),
                "Unexpected booking work, clock, COMMIT or audit attempts in status transaction")
        if writes:
            update = entries[dml[0]]
            expected = [status, dev.pk]
            fault = trace.get("equipment_update_fault")
            if fault is not None:
                # The outer injector captures application parameters before the inherited
                # SQL recorder sees the substituted values. Check both sides, not just either.
                require(fault["intended"] == expected and fault["submitted"] == [FAULT_STATUS, dev.pk],
                        "Wrong original or injected device UPDATE binding")
                expected = fault["submitted"]
            require(update["sql"] == UPDATE and update["intended"] == update["executed"] == expected,
                    f"Wrong status-only UPDATE binding for device {dev.pk}: {update!r}")
        if writes == 2:
            require(entries[dml[1]]["sql"].startswith(f"INSERT INTO {HISTORY}")
                    and "STATEMENT_TIMESTAMP()" in entries[dml[1]]["sql"], "Device audit did not use an independent recorded clock")
        return trace["decisions"][0]

    def device_audit(self, before, after, dev, expected, *, edits=None, no_reservation_change=False):
        final = expected[-1][1] if expected else before["device"]["status"]
        require(after["device"] == {**before["device"], **(edits or {}), "status": final}, "Other device fields changed")
        old = [entry for entry in before["history"] if entry["equipment_id"] == dev.pk]
        new = [entry for entry in after["history"] if entry["equipment_id"] == dev.pk]
        require(new[:len(old)] == old and len(new) == len(old) + len(expected), "Device history is missing or duplicated")
        for entry, (prior, next_status, actor, at) in zip(new[len(old):], expected, strict=True):
            require((entry["object_type"], entry["equipment_id"], entry["reservation_id"], entry["actor_type"],
                     entry["actor_id"], entry["action"], entry["before_status"], entry["after_status"], entry["reason"],
                     entry["decision_at"]) == ("equipment", dev.pk, None, "admin", self.users[actor].pk,
                                                 "equipment_status", prior, next_status, "", at)
                    and at <= entry["recorded_at"] <= after["observed_at"], "Incorrect device history data or time")
        if no_reservation_change:
            require(all(before[field] == after[field] for field in ("rows", "effective"))
                    and [item for item in after["history"] if item["reservation_id"] is not None]
                    == [item for item in before["history"] if item["reservation_id"] is not None],
                    "Status operation unexpectedly changed a reservation or its history")

    def status_pair(self, admin, other, *, same):
        dev = self.fixture()
        before = self.snapshot(dev)
        entered, release, hold = self.commit_latch()
        first = self.status_post(admin, dev, S.MAINTENANCE, control=hold)
        target_status = S.MAINTENANCE if same else S.DISABLED
        second = self.status_post(other, dev, target_status)
        lead, follow, blockers, during = self.overlap(first, second, entered, release, dev, before)
        self.expect(lead, 200, CHANGED)
        self.expect(follow, 200, SAME if same else CHANGED)
        a = self.assert_transition_trace(lead, admin, dev, S.MAINTENANCE)
        b = self.assert_transition_trace(follow, other, dev, target_status, writes=0 if same else 2)
        require(a < b, "Status follower sampled before lead")
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.AVAILABLE, S.MAINTENANCE, admin, a)] +
                          ([] if same else [(S.MAINTENANCE, S.DISABLED, other, b)]), no_reservation_change=True)
        self.report(case="status-same" if same else "status-different", before=before, during=during,
                    after=after, lead=lead, follow=follow, blockers=blockers)

    def edit_pair(self, admin, other, *, status_first):
        dev = self.fixture()
        before = self.snapshot(dev)
        entered, release, hold = self.commit_latch()
        path = url("equipment-edit", dev.pk)
        edit = dict(name="updated name", category="updated category", location="updated room", description="updated notes")
        change = self.status_post(admin, dev, S.MAINTENANCE, control=hold if status_first else None)
        basic = self.prepare(self.pair(other, path), path, edit, control=None if status_first else hold)
        first, second = (change, basic) if status_first else (basic, change)
        lead, follow, blockers, during = self.overlap(first, second, entered, release, dev, before)
        result, edited = (lead, follow) if status_first else (follow, lead)
        self.expect(result, 200, CHANGED)
        self.expect(edited, 302)
        at = self.assert_transition_trace(result, admin, dev, S.MAINTENANCE)
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.AVAILABLE, S.MAINTENANCE, admin, at)], edits=edit, no_reservation_change=True)
        self.report(case=f"edit-{'status' if status_first else 'basic'}-first", before=before, during=during,
                    after=after, lead=lead, follow=follow, blockers=blockers)

    def booking_operation(self, action, admin, student, dev, row, start, end, *, control=None, due=None):
        if action == "submit":
            path, actor, payload = url("reservation-submit", dev.pk), student, window(start, end)
        elif action in {"approve", "reject", "admin-cancel"}:
            endpoint = "admin-reservation-" + ("cancel" if action == "admin-cancel" else action)
            path, actor = url(endpoint, row.pk), admin
            payload = {} if action == "approve" else {"reason": REASON}
        elif action == "owner-cancel":
            path, actor, payload = url("reservation-cancel", row.pk), student, {}
        elif action == "own-list":
            path, actor, payload = reverse("reservation-list"), student, None
        elif action == "admin-list":
            path, actor, payload = self.filter_path(dev), admin, None
        else:
            require(action == "occupancy", "Unknown booking verification action")
            date = (due or start).astimezone(reservations.BEIJING).date().isoformat()
            path, actor, payload = url("equipment-occupancy", dev.pk) + "?date=" + date, student, None
        return self.prepare(self.pair(actor), path, payload, control={"capture_principal": True, **(control or {})}), path

    def booking_pair(self, admin, other, student, action, *, status_first, status=S.MAINTENANCE):
        dev = self.fixture()
        start, end = self.future()
        is_query = action in {"own-list", "admin-list", "occupancy"}
        old = self.put(student, dev, start) if action != "submit" else None
        if is_query:
            due_start = self.now() - 3 * HOUR
            due = self.put(student, dev, due_start)
            # Keep one row visible on the same queried day, including when due crosses midnight.
            occupied = self.put(student, dev, due_start + HOUR, R.APPROVED)
            if action == "own-list":
                second_device = self.fixture()
                self.put(student, second_device, start)
        else:
            due = occupied = None
        before = self.snapshot(dev)
        entered, release, hold = self.commit_latch()
        change = self.status_post(admin, dev, status, control=hold if status_first else None)
        booking, _ = self.booking_operation(action, other, student, dev, old, start, end,
                                            control=None if status_first else hold, due=due.start_at if due else None)
        first, second = (change, booking) if status_first else (booking, change)
        lead, follow, blockers, during = self.overlap(first, second, entered, release, dev, before)
        result, counterpart = (lead, follow) if status_first else (follow, lead)
        self.expect(result, 200, CHANGED)
        at = self.assert_transition_trace(result, admin, dev, status)
        observed, = counterpart["server"]["decisions"]
        require((at < observed) if status_first else (observed < at), "Booking counterpart did not decide in its lock order")
        lock_ids = [item["executed"][0] for item in counterpart["server"]["bindings"] if "FOR UPDATE" in item["sql"]]
        if action == "own-list":
            require(lock_ids[0] == dev.pk and lock_ids == sorted(set(lock_ids)) and second_device.pk in lock_ids,
                    "Owner query did not preserve ascending, distinct devices")
        else:
            require(lock_ids == [dev.pk], "Booking counterpart did not share the exact device lock")
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.AVAILABLE, status, admin, at)])
        state = {row["id"]: row["status"] for row in after["rows"]}
        if action in {"submit", "approve"}:
            self.expect(counterpart, 409 if status_first else (201 if action == "submit" else 200),
                        "设备当前不可用" if status_first else None)
            if action == "submit":
                require(len(after["rows"]) == len(after["effective"]) == (0 if status_first else 1)
                        and (status_first or list(state.values()) == [R.PENDING]), "Incorrect application or occupation result")
            else:
                require(state == {old.pk: R.PENDING if status_first else R.APPROVED} and len(after["effective"]) == 1,
                        "Incorrect approval or occupation result")
        elif is_query:
            self.expect(counterpart, 200, (status if status_first else S.AVAILABLE).label)
            self.expiry(after, due.pk, observed)
            require(state[occupied.pk] == R.APPROVED and state[old.pk] == R.PENDING, "Query expired an ineligible row")
            if action == "occupancy":
                require(self.users[student].username not in counterpart["response"]["body"], "Occupancy exposed an applicant")
        else:
            self.expect(counterpart, 302 if action == "reject" else 200)
            final = R.REJECTED if action == "reject" else R.CANCELLED
            require(state == {old.pk: final} and not after["effective"], "Allowed rejection or cancellation did not release occupancy")
            entry, = [entry for entry in after["history"] if entry["reservation_id"] == old.pk]
            require(entry["reason"] == ("" if action == "owner-cancel" else REASON)
                    and entry["decision_at"] == observed and entry["before_status"] == R.PENDING
                    and entry["after_status"] == final, "Incorrect reservation handling history")
        self.report(case=f"{action}-{status}-{'status' if status_first else 'booking'}-first", before=before,
                    during=during, after=after, lead=lead, follow=follow, blockers=blockers, lock_ids=lock_ids)

    def freeze(self, admin, other, student, action):
        dev = self.fixture(S.MAINTENANCE)
        start, end = self.future()
        old = self.put(student, dev, start)
        entered, release = Event(), Event()

        def hold():
            entered.set()
            require(release.wait(25), "Frozen-candidate latch timed out")

        read, _ = self.booking_operation(action, other, student, dev, old, start, end,
                                         control={"before_device_lock": hold})
        change = self.status_post(admin, dev, S.AVAILABLE)
        submit, _ = self.booking_operation("submit", other, student, dev, None, end, end + HOUR)
        before = self.snapshot(dev)
        with ThreadPoolExecutor(max_workers=1) as staff:
            running = staff.submit(read[0])
            try:
                require(entered.wait(10), "Query did not fix candidates before the device lock")
                change_result = change[0]()
                self.expect(change_result, 200, CHANGED)
                submit_result = submit[0]()
                self.expect(submit_result, 201)
            finally:
                release.set()
            first = running.result()
        instant = self.assert_transition_trace(change_result, admin, dev, S.AVAILABLE)
        self.expect(first, 200, "可用")
        second = self.booking_operation(action, other, student, dev, old, start, end)[0][0]()
        self.expect(second, 200, "可用")
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.MAINTENANCE, S.AVAILABLE, admin, instant)])
        new, = [item for item in after["rows"] if item["id"] != old.pk]
        first_rows = [item["executed"] for item in first["server"]["bindings"] if RESERVATIONS in item["sql"]
                      and " IN (" in item["sql"]]
        second_rows = [item["executed"] for item in second["server"]["bindings"] if RESERVATIONS in item["sql"]
                       and " IN (" in item["sql"]]
        require(first_rows and second_rows and all(new["id"] not in args for args in first_rows)
                and any(new["id"] in args for args in second_rows), "Frozen scope included a newer appointment or next query omitted it")
        self.report(case=f"{action}-frozen-candidates", before=before, after=after, first=first, second=second,
                    recovery=change_result, application=submit_result, fixed_ids=[old.pk], next_ids=[old.pk, new["id"]])

    def history_and_access(self, admin, student):
        dev, unrelated = self.fixture(), self.fixture()
        student_pair = self.pair(student)
        due = self.put(student, dev, self.now() - 3 * HOUR)
        paths = {"status": url("equipment-status", dev.pk), "history": url("equipment-history", dev.pk),
                 "edit": url("equipment-edit", dev.pk), "detail": url("equipment-detail", dev.pk),
                 "filter": self.filter_path(dev)}
        admin_pair = self.pair(admin, paths["status"])
        empty = self.prepare(admin_pair, paths["history"])[0]()
        self.expect(empty, 200, "暂无设备状态变更记录")
        before = self.snapshot(dev)
        first = self.status_post(admin, dev, S.MAINTENANCE)[0]()
        second = self.status_post(admin, dev, S.DISABLED)[0]()
        self.expect(self.status_post(admin, unrelated, S.MAINTENANCE)[0](), 200, CHANGED)
        a = self.assert_transition_trace(first, admin, dev, S.MAINTENANCE)
        b = self.assert_transition_trace(second, admin, dev, S.DISABLED)
        current = self.snapshot(dev)
        self.device_audit(before, current, dev, [(S.AVAILABLE, S.MAINTENANCE, admin, a), (S.MAINTENANCE, S.DISABLED, admin, b)],
                          no_reservation_change=True)
        positives = [empty]
        for _ in range(2):
            read = self.prepare(admin_pair, paths["history"])[0]()
            self.expect(read, 200, "设备状态变更历史")
            body = read["response"]["body"]
            for entry in current["history"]:
                for time in (entry["decision_at"], entry["recorded_at"]):
                    require(time.astimezone(reservations.BEIJING).replace(tzinfo=None).isoformat(sep=" ") in body,
                            "Device history did not display the actual time in Beijing")
            trace = read["server"]
            require(self.users[admin].username in body and unrelated.number not in body and "<form" not in body
                    and not trace["decisions"] and not trace["commit_attempts"]
                    and not any("FOR UPDATE" in statement or RESERVATIONS in statement for statement in trace["sql"])
                    and [entry["params"] for entry in trace["device_history_reads"]] == [[dev.pk]],
                    "History escaped device scope, wrote, locked, or triggered FR-018")
            positives.append(read)
        denied = []
        flagged = self.actor(Role.STUDENT)
        for actor in (None, student, self.actor(Role.TEACHER), self.actor(Role.STUDENT), self.actor(Role.ADMIN), flagged):
            if actor is None:
                pair, expected = self.pair(None), 302
            elif self.users[actor].role == Role.ADMIN:
                pair, expected = self.pair(actor), 302
                User.objects.filter(pk=self.users[actor].pk).update(is_active=False)
            else:
                pair, expected = self.pair(actor), 403
                if actor == flagged:
                    User.objects.filter(pk=self.users[actor].pk).update(is_staff=True, is_superuser=True)
            for pk in (dev.pk, dev.pk + 1_000_000):
                for method, name, path in (
                    ("GET", "status", url("equipment-status", pk)),
                    ("GET", "history", url("equipment-history", pk) + "?role=admin"),
                    ("POST", "status", url("equipment-status", pk)),
                    ("GET", "filter", paths["filter"] if pk == dev.pk else reverse("admin-reservation-list") + "?equipment=ABSENT"),
                ):
                    data = self.confirmation_body(pair) + b"&status=available&actor_id=1" if method == "POST" else None
                    result = self.raw(pair, path, method, body=data)
                    self.expect(result, expected)
                    trace = result["server"]
                    require(dev.number not in result["response"]["body"] and self.users[admin].username not in result["response"]["body"]
                            and not trace["decisions"] and not trace["commit_attempts"] and not trace["bindings"]
                            and not trace.get("device_history_reads") and self.unchanged(current, self.snapshot(dev)),
                            "Unauthorized request disclosed content or performed business work")
                    denied.append(dict(entry=name, target_exists=pk == dev.pk, result=result))
        detail = self.prepare(student_pair, paths["detail"])[0]()
        self.expect(detail, 200, S.DISABLED.label)
        require(all(path not in detail["response"]["body"] for path in (paths["status"], paths["history"], paths["filter"]))
                and self.snapshot(dev)["rows"][0]["status"] == R.PENDING, "Catalog visibility expanded to audit/management, or expired a row")
        self.report(case="history-and-access", legal=positives, unauthorized_passed=len(denied), unauthorized_total=len(denied),
                    unauthorized=denied, due_reservation=due.pk, before=before, after=current, student_detail=detail)

    def unlocked_queries(self, other, student):
        for action in ("own-list", "admin-list", "occupancy"):
            dev = self.fixture()
            start, end = self.future()
            approved = self.put(student, dev, start, R.APPROVED)
            request, _ = self.booking_operation(action, other, student, dev, approved, start, end)
            with transaction.atomic():
                self.hold_device(dev)
                result = request[0]()
            self.expect(result, 200, S.AVAILABLE.label)
            require(not any("FOR UPDATE" in sql for sql in result["server"]["sql"]), "No-pending query added a device lock")
            self.report(case=f"{action}-no-pending", result=result, after=self.snapshot(dev))

    def real_boundary(self, admin, other, student, *, approval, status_first):
        dev = self.fixture()
        start, end = self.future()
        row = self.put(student, dev, start, R.PENDING if approval else R.APPROVED)
        entered, release, hold = self.commit_latch()
        change = self.status_post(admin, dev, S.MAINTENANCE, control=hold if status_first else None)
        booking, _ = self.booking_operation("approve" if approval else "admin-cancel", other, student, dev, row, start, end,
                                            control=None if status_first else hold)
        boundary = self.now() + timedelta(seconds=3)
        if approval:
            Reservation.objects.filter(pk=row.pk).update(start_at=boundary, end_at=boundary + HOUR)
        else:
            Reservation.objects.filter(pk=row.pk).update(start_at=boundary - HOUR, end_at=boundary)
        before = self.snapshot(dev)
        first, second = (change, booking) if status_first else (booking, change)
        with ThreadPoolExecutor(max_workers=2) as workers:
            future_first = workers.submit(first[0])
            try:
                require(entered.wait(10), "Lead did not reach held COMMIT near boundary")
                future_second = workers.submit(second[0])
                blockers = self.wait_blocker(second[1], first[1]["pid"])
                observed_before_boundary = self.now()
                require(observed_before_boundary < boundary, "Second transaction did not begin waiting before real boundary")
                during = self.snapshot(dev)
                require(all(during[field] == before[field] for field in ("device", "rows", "history")),
                        "Observed uncommitted device or booking state")
                observed_after_boundary = wait_for(lambda: (now if (now := self.now()) >= boundary else None),
                                                   "real PostgreSQL start/end boundary")
            finally:
                release.set()
            lead, follow = future_first.result(), future_second.result()
        result, counterpart = (lead, follow) if status_first else (follow, lead)
        self.expect(result, 200, CHANGED)
        when = self.assert_transition_trace(result, admin, dev, S.MAINTENANCE)
        booked_at, = counterpart["server"]["decisions"]
        require(lead["server"]["decisions"][0] < boundary <= follow["server"]["decisions"][0],
                "Decision timestamps do not straddle the held boundary")
        self.expect(counterpart, 409 if status_first else 200)
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.AVAILABLE, S.MAINTENANCE, admin, when)])
        final, = after["rows"]
        expected = (R.EXPIRED if status_first else R.APPROVED) if approval else (R.APPROVED if status_first else R.CANCELLED)
        require(final["status"] == expected, "Booking boundary evaluated at wrong time")
        if expected == R.EXPIRED:
            self.expiry(after, row.pk, booked_at)
        self.report(case=f"real-{'start' if approval else 'end'}-{'status' if status_first else 'booking'}-first",
                    before=before, during=during, after=after, boundary=boundary, blockers=blockers,
                    observed_before_boundary=observed_before_boundary, observed_after_boundary=observed_after_boundary,
                    lead=lead, follow=follow)

    def client_disconnect(self, admin):
        dev = self.fixture()
        path = url("equipment-status", dev.pk)
        opener, csrf = self.pair(admin, path)
        cookiejar = next(handler.cookiejar for handler in opener.handlers if isinstance(handler, HTTPCookieProcessor))
        cookies = "; ".join(f"{cookie.name}={cookie.value}" for cookie in cookiejar)
        entered, release, hold = self.commit_latch()
        key = uuid4().hex
        trace = {}
        self.cases[key] = (trace, {"capture_principal": True, **hold})
        before = self.snapshot(dev)
        client = HTTPConnection(HOST, self.server_port, timeout=10)
        try:
            try:
                client.request("POST", path, urlencode({"status": S.DISABLED, "csrfmiddlewaretoken": csrf}), headers={
                    "Content-Type": "application/x-www-form-urlencoded", "Cookie": cookies, "X-Story21-Probe": key,
                })
                require(entered.wait(10), "Real HTTP request did not reach held database COMMIT")
                during = self.snapshot(dev)
                require(self.unchanged(before, during), "Independent connection detected partial results")
            finally:
                client.close()
                disconnected_at = monotonic_ns()
                release.set()
            wait_for(lambda: trace.get("server_end_ns"), "server completing transaction after client disconnected")
            require(trace.get("commit_return_ns", 0) > disconnected_at and not trace.get("sqlstate"),
                    "Guarded database did not confirm its own successful commit")
        finally:
            self.cases.pop(key, None)
        at = self.assert_transition_trace({"server": trace}, admin, dev, S.DISABLED)
        after = self.snapshot(dev)
        self.device_audit(before, after, dev, [(S.AVAILABLE, S.DISABLED, admin, at)], no_reservation_change=True)
        self.report(case="client-only-disconnect", before=before, during=during, after=after, server=trace,
                    client_disconnected_ns=disconnected_at, response_read=False)

    def revoke(self, admin, *, deactivate):
        dev = self.fixture()
        before = self.snapshot(dev)
        request, trace = self.status_post(admin, dev, S.DISABLED)
        with ThreadPoolExecutor(max_workers=1) as staff:
            with transaction.atomic():
                self.hold_device(dev)
                running = staff.submit(request)
                blockers = self.wait_blocker(trace, self.writer_pid)
                User.objects.filter(pk=self.users[admin].pk).update(**({"is_active": False} if deactivate else {"role": Role.STUDENT}))
            result = running.result()
        after = self.snapshot(dev)
        self.expect(result, 403)
        self.device_audit(before, after, dev, [], no_reservation_change=True)
        require(len(trace["bindings"]) == 2 and "FOR UPDATE" in trace["bindings"][0]["sql"]
                and is_account_recheck(trace["bindings"][1]["sql"]) and not trace["decisions"]
                and trace["commit_attempts"] == 0 and dev.number not in result["response"]["body"],
                "Revoked account read or wrote device data after its lock wait")
        self.report(case="wait-revoke-active" if deactivate else "wait-revoke-role", blockers=blockers,
                    before=before, after=after, result=result)

    def faults(self, admin, student):
        for fault in ("status-write", "F1-history", "F2", "F3", "F4"):
            dev = self.fixture()
            self.put(student, dev, self.future()[0])
            before = self.snapshot(dev)
            killed = []

            def terminate(pid):
                killer = connections["default"].copy(alias="story31-killer")
                try:
                    identity = target(killer)[-1]
                    require(identity != pid and query(killer, "SELECT pg_terminate_backend(%s, 3000)", [pid]) == (True,),
                            "Independent test backend did not disconnect guarded request")
                    killed.append(dict(killer=identity, request=pid))
                finally:
                    killer.close()

            result = self.status_post(admin, dev, S.DISABLED, control={"fault": fault, "terminate": terminate})[0]()
            trace = result["server"]
            after = self.snapshot(dev)
            try:
                unknown = fault in {"F3", "F4"}
                self.expect(result, 503, "提交结果待核查" if unknown else "本次变更未保存")
                body = result["response"]["body"]
                require(CHANGED not in body and "<form" not in body and ("本次变更未保存" not in body if unknown else "待核查" not in body),
                        "Fault response could misstate outcome or encourage replay")
                at = self.assert_transition_trace(result, admin, dev, S.DISABLED,
                                                  writes=1 if fault == "status-write" else 2,
                                                  commits=int(fault in {"F2", "F3", "F4"}))
                state = trace.get("sqlstate")
                expected = {"status-write": "23514", "F1-history": "23514", "F2": "23505"}.get(fault)
                require(state == expected if expected else state is None or state.startswith("08") or state == "57P01",
                        "Injected fault did not produce the expected SQLSTATE")
                require(fault != "F3" or [row["request"] for row in killed] == [trace["pid"]], "Missing real disconnect evidence")
                self.device_audit(before, after, dev, [(S.AVAILABLE, S.DISABLED, admin, at)] if fault == "F4" else [],
                                  no_reservation_change=True)
            except Exception as error:
                self.report(failed_case=f"fault-{fault}", error=str(error), before=before, after=after,
                            result=result, disconnected=killed)
                raise
            self.report(case=f"fault-{fault}", before=before, after=after, result=result, disconnected=killed,
                        simulated_confirmation_loss=fault == "F4", automatic_retry=False)


class Command(BaseCommand):
    help = "Verify Story 3.1 using only the prepared isolated PostgreSQL server and loopback HTTP."

    def add_arguments(self, parser):
        parser.add_argument("--evidence", required=True, type=Path)
        parser.add_argument("--faults-only", action="store_true")

    def handle(self, *args, **options):
        require(settings.LAB_BOOKING_DB_MODE == "test" and list(connections) == ["default"],
                "Use guarded test mode and an exclusive isolated database slot")
        app = connections["default"]
        observer = app.copy(alias="story31-observer")
        runner = IsolatedPostgresRunner(verbosity=0, parallel=1, keepdb=True)
        try:
            identity = target(observer)
            writer = target(app)[-1]
            require(writer != identity[-1] and app.get_autocommit() and not app.in_atomic_block,
                    "Fixture writer and independent observer must be distinct")
            require(query(observer, "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
                          "AND backend_type = 'client backend' AND pid NOT IN (%s, %s)", [writer, identity[-1]]) == (0,),
                    "Unexpected connection to isolated test database")
            runner.setup_databases(aliases={"default": True})
            before = database_snapshot(observer, runner)
            require(all(item["count"] == 0 for item in before["rows"].values()), "Unexpected existing test fixture")
            cases, completed, prefix = {}, [], f"S31-{uuid4().hex[:12]}-"
            with options["evidence"].open("x", encoding="utf-8") as evidence:
                def report(**record):
                    evidence.write(json.dumps(record, ensure_ascii=False, sort_keys=True, default=str) + "\n")
                    evidence.flush()
                    if "case" in record:
                        completed.append(record["case"])

                report(database=identity, writer_pid=writer, fixture_prefix=prefix, before=before)
                with make_server(HOST, 0, StatusWSGI(cases), server_class=ThreadedServer, handler_class=QuietHandler) as server:
                    probe = StatusExperiment(observer, server, cases, prefix, report)
                    probe.observer_pid = identity[-1]
                    probe.writer_pid = writer
                    probe.server_port = server.server_port
                    thread = Thread(target=server.serve_forever, name="story31-loopback")
                    thread.start()
                    try:
                        admin, other, student = map(probe.actor, (Role.ADMIN, Role.ADMIN, Role.STUDENT))
                        with patch.object(equipment, "_decision_time", observe_equipment_decision), \
                                patch.object(reservations, "_decision_time", observe_decision):
                            if not options["faults_only"]:
                                probe.history_and_access(admin, student)
                                for flag in (True, False):
                                    probe.status_pair(admin, other, same=flag)
                                    probe.edit_pair(admin, other, status_first=flag)
                                    for action in ("submit", "approve", "reject", "owner-cancel", "admin-cancel",
                                                   "own-list", "admin-list", "occupancy"):
                                        applicant = probe.actor(Role.STUDENT) if action == "own-list" else student
                                        probe.booking_pair(admin, other, applicant, action, status_first=flag)
                                    for action in ("submit", "approve", "admin-cancel"):
                                        probe.booking_pair(admin, other, student, action, status_first=flag, status=S.DISABLED)
                                    probe.revoke(probe.actor(Role.ADMIN), deactivate=flag)
                                for action in ("own-list", "admin-list", "occupancy"):
                                    applicant = probe.actor(Role.STUDENT) if action == "own-list" else student
                                    probe.freeze(admin, other, applicant, action)
                                probe.unlocked_queries(other, probe.actor(Role.STUDENT))
                                for approval in (True, False):
                                    for flag in (True, False):
                                        probe.real_boundary(admin, other, student, approval=approval, status_first=flag)
                            probe.faults(admin, student)
                            probe.client_disconnect(admin)
                    finally:
                        server.shutdown()
                        thread.join()
                        with transaction.atomic():
                            devices = Equipment.objects.filter(number__startswith=prefix)
                            reservations_for_probe = Reservation.objects.filter(equipment__in=devices)
                            OperationHistory.objects.filter(Q(equipment__in=devices) | Q(reservation__in=reservations_for_probe)).delete()
                            reservations_for_probe.delete()
                            devices.delete()
                            Session.objects.filter(session_key__in=probe.session_keys).delete()
                            User.objects.filter(username__startswith=prefix).delete()
                        after = database_snapshot(observer, runner)
                        report(cleanup=before == after, after=after, completed=completed)
                        require(before == after, "Isolated database baseline changed")
            self.stdout.write(f"STORY31_PROBE_OK cases={len(completed)} (F4 simulates confirmation loss after real COMMIT)")
        finally:
            observer.close()
            app.close()
