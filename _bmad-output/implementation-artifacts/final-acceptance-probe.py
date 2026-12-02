"""Candidate-only HTTP evidence, driven by the existing isolated probe helpers."""

import json
import sys
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from threading import Thread
from uuid import uuid4
from wsgiref.simple_server import make_server

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import django

    django.setup()

from django.conf import settings
from django.contrib.sessions.models import Session
from django.db import connections, transaction
from django.urls import reverse

from accounts.models import Role, User
from audit.models import OperationHistory
from equipment.models import Equipment
from lab_booking.database_config import HOST
from lab_booking.test_runner import IsolatedPostgresRunner
from reservations.management.commands.verify_admin_reservations import database_snapshot
from reservations.management.commands.verify_reservation_transactions import (
    Experiment, ProbeWSGI, QuietHandler, ThreadedServer, query, require, target, url,
)
from reservations.models import Reservation, ReservationStatus


def run(evidence):
    require(settings.LAB_BOOKING_DB_MODE == "test" and list(connections) == ["default"],
            "Final acceptance requires the sole guarded test database")
    app = connections["default"]
    runner = IsolatedPostgresRunner(verbosity=0, parallel=1, keepdb=True)
    identity = target(app)
    require(query(app, "SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() "
                       "AND backend_type='client backend' AND pid<>pg_backend_pid()") == (0,),
            "No concurrent clients allowed during fixture verification")
    runner.setup_databases(aliases={"default": True})
    before = database_snapshot(app, runner)
    require(len(before["schema"][0]) == 12 and len(before["schema"][1]) == 19
            and all(value["count"] == 0 for value in before["rows"].values()),
            "Expected the known empty and migrated fixture baseline")
    prefix = f"FA-{uuid4().hex[:12]}-"
    cases = {}
    with Path(evidence).open("x", encoding="utf-8") as stream:
        def report(**record):
            stream.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
            stream.flush()

        report(event="isolated-before", identity=identity, snapshot=before)
        with make_server(HOST, 0, ProbeWSGI(cases), server_class=ThreadedServer,
                         handler_class=QuietHandler) as server:
            exp = Experiment(app, server, cases, prefix, report)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for role in (Role.STUDENT, Role.TEACHER, Role.ADMIN):
                    exp.users[role] = User.objects.create_user(username=prefix + role, role=role,
                                                              password=exp.password)
                device = exp.fixture()
                at = exp.now()
                start, end = exp.future()
                due = exp.make(device, at - timedelta(hours=1), at + timedelta(hours=1))
                future = exp.make(device, start, end, Role.TEACHER)
                due_url = url("admin-reservation-reject", due.pk)
                future_url = url("admin-reservation-reject", future.pk)
                admin_detail = url("admin-reservation-detail", future.pk)
                reason = "FINAL-FIXTURE-REASON-" + uuid4().hex
                teacher = exp.pair(Role.TEACHER, reverse("identity"))
                anon = exp.pair(None)
                # Read the future fixture only. An admin read of the due fixture
                # would legitimately trigger FR-018 before the negative test.
                admin = exp.pair(Role.ADMIN, admin_detail)

                def probe(kind, pair, route, role, status, marker, *, csrf=True, values=None,
                          same=True, allow_subject_read=False, expected_location=None):
                    pre = exp.snapshot(device)
                    send, trace = exp.prepare(pair, route, values, control={"capture_principal": True},
                                              use_csrf=csrf, role=role)
                    observed = send()["response"]
                    post = exp.snapshot(device)
                    body = observed.get("body", "")
                    protected = (device.name, device.number, reason, exp.users[Role.STUDENT].username,
                                 exp.users[Role.TEACHER].username, url("admin-reservation-detail", due.pk),
                                 admin_detail, due.start_at.strftime("%Y-%m-%d %H:%M"),
                                 "name=\"reason\"", "name=\"csrfmiddlewaretoken\"")
                    # Rendered invalid-input forms legitimately contain their own controls and back link.
                    if kind == "invalid-format":
                        protected = protected[:5]
                    no_leak = not any(secret in body for secret in protected)
                    stable = exp.unchanged(pre, post)
                    sql = trace.get("sql", [])
                    principal = trace.get("principal")
                    principal_agrees = (principal is not None and principal["role"] == role
                                        and principal["is_authenticated"] == (role is not None))
                    # ProbeWSGI records the principal before Django's process_view chain.
                    subject_query_ok = not sql or (allow_subject_read and all(
                        stmt.startswith("SELECT ") and "FOR UPDATE" not in stmt
                        and "clock_timestamp" not in stmt for stmt in sql))
                    status_ok = observed.get("status") == status and (marker is None or marker in body)
                    expected_redirect = observed.get("location") == expected_location
                    ok = status_ok and expected_redirect and principal_agrees
                    if same:
                        ok = ok and stable and no_leak and subject_query_ok
                    report(event="case", kind=kind, path=route, method="POST" if values is not None else "GET",
                           role=role, status=observed.get("status"), expected=status, explanation_marker=marker,
                           status_and_marker_ok=status_ok, location_match=expected_redirect, principal=principal,
                           csrf_input=("session-form" if csrf else "omitted") if values is not None else None,
                           no_protected_content=no_leak, business_sql_count=len(sql),
                           no_business_sql=not sql, rows_unchanged=pre["rows"] == post["rows"],
                           occupancy_unchanged=pre["effective"] == post["effective"],
                           history_unchanged=pre["history"] == post["history"],
                           before=pre, after=post, payload_sha256=sha256(body.encode()).hexdigest(), ok=ok)
                    require(ok, "Final acceptance case failed: " + kind)
                    return pre, post, trace, observed

                values = {"reason": reason}
                probe("role-denial-due", teacher, due_url, Role.TEACHER, 403, "无权拒绝预约。", values=values)
                probe("anonymous", anon, due_url, None, 302, None, values=values,
                      expected_location=reverse("login") + "?next=" + due_url)
                foreign = url("reservation-result", due.pk)
                _, _, _, other = probe("foreign-object", teacher, foreign, Role.TEACHER, 404, "预约记录不存在",
                                       allow_subject_read=True)
                _, _, _, missing = probe("missing-object-control", teacher,
                                          url("reservation-result", 2**62), Role.TEACHER, 404, "预约记录不存在",
                                          allow_subject_read=True)
                require(other["body"] == missing["body"], "Foreign and missing responses must be indistinguishable")
                report(event="foreign-missing-parity", same_response=True)
                probe("csrf", admin, future_url, Role.ADMIN, 403, "表单安全验证未通过", csrf=False, values=values)
                probe("invalid-format", admin, future_url, Role.ADMIN, 400, None,
                      values={"reason": "synthetic", "status": "approved"})
                original, rejected, trace, _ = probe("legal-admin", admin, future_url, Role.ADMIN, 302, None,
                                                    values=values, same=False, expected_location=admin_detail)
                history, = rejected["history"]
                expected_rows = [{**row, "status": ReservationStatus.REJECTED} if row["id"] == future.pk else row
                                 for row in original["rows"]]
                require(rejected["rows"] == expected_rows and rejected["device"] == original["device"]
                        and [row["id"] for row in original["effective"]] == [future.pk]
                        and rejected["effective"] == [] and original["history"] == []
                        and history["reservation_id"] == future.pk and history["action"] == "reject"
                        and history["actor_id"] == exp.users[Role.ADMIN].pk and history["reason"] == reason
                        and history["before_status"] == ReservationStatus.PENDING
                        and history["after_status"] == ReservationStatus.REJECTED
                        and history["decision_at"] <= history["recorded_at"] <= rejected["observed_at"]
                        and trace["pid"] != identity[-1], "Admin control did not commit the expected business delta")
                report(event="legal-admin-committed", occupancy_released=True, history_count=1,
                       independent_observer=True, due_control_unchanged=True)
                own = exp.http(teacher[0], url("reservation-result", future.pk))
                require(own["status"] == 200 and reason in own["body"] and "已拒绝" in own["body"],
                        "Teacher cannot read their own committed rejection reason")
                report(event="legal-teacher-own-result", status=200, reason_visible_to_owner=True)
            finally:
                server.shutdown()
                thread.join(10)
                server.server_close()
                with transaction.atomic():
                    owned = Reservation.objects.filter(equipment__number__startswith=prefix)
                    OperationHistory.objects.filter(reservation__in=owned).delete()
                    owned.delete()
                    Equipment.objects.filter(number__startswith=prefix).delete()
                    Session.objects.filter(session_key__in=exp.session_keys).delete()
                    User.objects.filter(username__startswith=prefix).delete()
                after = database_snapshot(app, runner)
                report(event="isolated-after", server_stopped=not thread.is_alive(),
                       cleanup=after == before, snapshot=after)
                require(after == before and not thread.is_alive(), "Final fixture cleanup did not restore the baseline")
    print("FINAL_PERMISSION_PROBE_OK")


if __name__ == "__main__":
    run(sys.argv[1])
