"""Run only unresolved NFR-002 HTTP cases on the isolated candidate."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from threading import Thread
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request
from uuid import uuid4
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = "69321fdefe7a109dd15e15f2e7ec9bbdab0bba66"
sys.path.insert(0, str(ROOT))
import django

django.setup()
from django.conf import settings
from django.contrib.sessions.models import Session
from django.db import connections, transaction
from django.middleware.csrf import CsrfViewMiddleware
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string

from accounts.models import Role, User
from audit.models import OperationHistory
from equipment.models import Equipment
from lab_booking.database_config import HOST
from lab_booking.test_runner import IsolatedPostgresRunner
from reservations.management.commands.verify_admin_reservations import database_snapshot
from reservations.management.commands.verify_reservation_transactions import (
    PROBE, Experiment, ProbeWSGI, QuietHandler, ThreadedServer, query, require, target,
)
from reservations.models import Reservation, ReservationStatus


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8").splitlines()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def inputs():
    scope = ["accounts", "audit", "equipment", "lab_booking", "reservations", "manage.py", "requirements.txt"]
    require(git("rev-parse", "HEAD") == [CANDIDATE] and
            not git("status", "--porcelain", "-uall", "--", *scope), "Candidate source guard failed")
    return {p: digest((ROOT / p).read_bytes()) for p in git("ls-files", "--", *scope)}


def run(log, scope):
    source = inputs()
    log(event="source-before", head=CANDIDATE, source=source, probe_sha256=digest(Path(__file__).read_bytes()),
        at=datetime.now().astimezone(), python=sys.version.split()[0], django=django.get_version(), scope=scope)
    require(settings.LAB_BOOKING_DB_MODE == "test" and list(connections) == ["default"],
            "Only the guarded isolated database is supported")
    conn = connections["default"]
    runner = IsolatedPostgresRunner(verbosity=0, parallel=1, keepdb=True)
    identity = target(conn)
    require(query(conn, "SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() "
                        "AND backend_type='client backend' AND pid<>pg_backend_pid()") == (0,),
            "Fixture database is not exclusive")
    runner.setup_databases(aliases={"default": True})
    before = database_snapshot(conn, runner)
    require(len(before["schema"][0]) == 12 and len(before["schema"][1]) == 19
            and all(row["count"] == 0 for row in before["rows"].values()), "Fixture baseline changed")
    log(event="isolated-before", identity=identity, snapshot=before)
    prefix = "NFR02-" + uuid4().hex[:10] + "-"
    cases = {}
    attempts = {}
    real_accept, real_reject = CsrfViewMiddleware._accept, CsrfViewMiddleware._reject

    def observe(method, outcome):
        def wrapped(self, request, *args):
            trace = PROBE.get()
            if trace is not None:
                trace.setdefault("csrf_decisions", []).append(outcome)
            return method(self, request, *args)
        return wrapped

    def track(app):
        def observed(environ, start_response):
            path = environ["PATH_INFO"]
            attempts[path] = attempts.get(path, 0) + 1
            return app(environ, start_response)
        return observed

    with make_server(HOST, 0, track(ProbeWSGI(cases)), server_class=ThreadedServer,
                     handler_class=QuietHandler) as server:
        exp = Experiment(conn, server, cases, prefix, log)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def fixture_user(key, role, flagged=False):
            exp.users[key] = User.objects.create_user(username=prefix + key, role=role, password=exp.password,
                                                      is_staff=flagged, is_superuser=flagged)

        def authentic_session(key):
            existing = set(exp.session_keys)
            pair = exp.pair(key, reverse("identity"))
            issued, = exp.session_keys - existing
            require(Session.objects.filter(pk=issued, expire_date__gt=timezone.now()).exists(),
                    "Expected a freshly issued session")
            return pair, issued

        def perform(label, method, path, pair, *, form=None, unknown_cookie=None, fixture=None,
                    condition=None, csrf_control=False, expected_role=None):
            key = uuid4().hex
            trace = {}
            cases[key] = (trace, {"capture_principal": True})
            opener, csrf = pair
            fields = None if form is None else dict(form)
            if fields is not None and not csrf_control:
                fields["csrfmiddlewaretoken"] = csrf
            if fields is not None:
                require(attempts.get(path, 0) == (1 if csrf_control else 0), "Unexpected prior entry request")
            headers = {"X-Story21-Probe": key}
            if unknown_cookie:
                headers["Cookie"] = settings.SESSION_COOKIE_NAME + "=" + unknown_cookie
            pre = database_snapshot(conn, runner)
            business_pre = exp.snapshot(fixture) if fixture else None
            try:
                try:
                    response = opener.open(Request(exp.base + path, data=(urlencode(fields).encode()
                        if fields is not None else None), headers=headers, method=method), timeout=20)
                except HTTPError as err:
                    response = err
                with response:
                    status, response_headers, body = response.code, response.headers, response.read()
            finally:
                cases.pop(key)
            post = database_snapshot(conn, runner)
            business_post = exp.snapshot(fixture) if fixture else None
            principal = trace.get("principal") or {}
            protected = [u.username for u in exp.users.values()] + list((form or {}).values())
            if fixture:
                protected += [fixture.number, fixture.name, reverse("admin-reservation-detail",
                    args=[int(path.strip("/").split("/")[-2])])]
            redirect = response_headers.get("Location")
            expected_login = reverse("login") + "?next=" + path
            # A verbatim echo of the request path in a validated login redirect is not a new detail link.
            inspected = body.decode("utf-8") + "\n".join(f"{name}: {value}"
                for name, value in response_headers.items()
                if not (name.lower() == "location" and value == expected_login))
            no_leak = not any(value in inspected for value in protected if value)
            no_leak = no_leak and not any(h in response_headers for h in
                ("X-Role", "X-User", "X-Username", "Authorization", "X-Authenticated-User"))
            cookies = response_headers.get_all("Set-Cookie", [])
            session_responses = [item for item in cookies if item.startswith(settings.SESSION_COOKIE_NAME + "=")]
            no_session_issued = all("Max-Age=0" in item and item.split(";", 1)[0].split("=", 1)[1] in ("", '""')
                                    for item in session_responses)
            identity_absent = principal.get("is_authenticated") is False and not principal.get("role") and not principal.get("user_id")
            decisions = trace.get("csrf_decisions", [])
            stable = pre == post
            changes = {name: business_pre[name] == business_post[name] for name in ("rows", "effective", "history")} if fixture else {}
            if fixture:
                require(len(business_pre["rows"]) == 2 and len(business_pre["effective"]) == 1
                        and business_pre["rows"][0]["status"] == ReservationStatus.PENDING,
                        "Expected both due pending and occupied future fixtures")
            if csrf_control:
                response_ok = status == 403 and redirect is None and "表单安全验证未通过".encode() in body and decisions == ["reject"]
            elif expected_role:
                response_ok = status == 403 and redirect is None and "无权查询管理员预约记录".encode() in body
            else:
                response_ok = status == 302 and redirect == reverse("login") + "?next=" + path
                if fields is not None:
                    # The global process_view accepted real CSRF before login_required stopped the request.
                    response_ok = response_ok and decisions == ["accept"] and "表单安全验证未通过".encode() not in body
                else:
                    response_ok = response_ok and not body
            principal_ok = (principal.get("role") == expected_role and principal.get("is_authenticated")
                            if expected_role else identity_absent)
            ok = (response_ok and no_leak and principal_ok and no_session_issued and stable
                  and not trace.get("sql") and not trace.get("decisions") and not trace.get("commit_attempts")
                  and all(changes.values()) and trace.get("pid") != identity[-1])
            log(event="case", case=label, method=method, path=path, condition=condition,
                status=status, redirect_matches=redirect == reverse("login") + "?next=" + path,
                csrf=decisions if fields is not None else "not-applicable",
                attempted_target_ordinal=attempts.get(path), actual_anonymous=identity_absent,
                business_role=principal.get("role"),
                no_protected_content=no_leak, no_session_issued=no_session_issued,
                session_cookie_cleared=bool(session_responses) and no_session_issued,
                business_sql_count=len(trace.get("sql", [])), no_business_clock=not trace.get("decisions"),
                independent_observer=trace.get("pid") != identity[-1], no_business_commit=not trace.get("commit_attempts"),
                body_bytes=len(body), snapshot_equal=stable,
                before=pre["rows"], after=post["rows"], target_projections_equal=changes, ok=bool(ok))
            require(ok, "NFR-002 direct case failed: " + label)

        def supplement():
            fixture_user("expired-get", Role.TEACHER)
            pair, expired_key = authentic_session("expired-get")
            Session.objects.filter(pk=expired_key).update(expire_date=timezone.now() - timedelta(minutes=5))
            require(Session.objects.filter(pk=expired_key, expire_date__lt=timezone.now()).exists(),
                    "Expected stored session already expired")
            perform("identity-get-expired", "GET", reverse("identity"), pair,
                    condition="issued-session-row-present-expiry-in-past")
            missing = 2**62
            require(not Reservation.objects.filter(pk=missing).exists(), "Expected a nonexistent reservation")
            route = reverse("admin-reservation-detail", args=[missing])
            perform("admin-detail-missing-anonymous", "GET", route, exp.pair(None), condition="missing-reservation")
            for actor, role in (("student", Role.STUDENT), ("teacher", Role.TEACHER),
                                ("flagged-student", Role.STUDENT), ("inactive-admin", Role.ADMIN)):
                fixture_user(actor, role, flagged=actor == "flagged-student")
                pair, _ = authentic_session(actor)
                if actor == "inactive-admin":
                    User.objects.filter(pk=exp.users[actor].pk).update(is_active=False)
                perform("admin-detail-missing-" + actor, "GET", route, pair, condition="missing-reservation",
                        expected_role=role if actor != "inactive-admin" else None)

        def initial():
            with (
                patch.object(CsrfViewMiddleware, "_accept", observe(real_accept, "accept")),
                patch.object(CsrfViewMiddleware, "_reject", observe(real_reject, "reject")),
            ):
                unknown = get_random_string(32).lower()
                require(not Session.objects.filter(pk=unknown).exists(), "Unknown fixture session unexpectedly exists")
                perform("identity-head-unknown", "HEAD", reverse("identity"), exp.pair(None),
                        unknown_cookie=unknown, condition="cookie-present-key-never-issued")
                fixture_user("expired", Role.TEACHER)
                expired_pair, expired_key = authentic_session("expired")
                Session.objects.filter(pk=expired_key).update(expire_date=timezone.now() - timedelta(minutes=5))
                require(Session.objects.filter(pk=expired_key, expire_date__lt=timezone.now()).exists(),
                        "Expected stored session already expired")
                perform("identity-head-expired", "HEAD", reverse("identity"), expired_pair,
                        condition="issued-session-row-present-expiry-in-past")
                fixture_user(Role.STUDENT, Role.STUDENT)
                for action in ("approve", "reject"):
                    fixture_user(action, Role.ADMIN)
                    valid_pair, valid_key = authentic_session(action)
                    twin_pair, twin_key = authentic_session(action)
                    require(valid_key != twin_key, "CSRF comparator must have its own real cookie jar")
                    User.objects.filter(pk=exp.users[action].pk).update(is_active=False)
                    require(User.objects.filter(pk=exp.users[action].pk, role=Role.ADMIN, is_active=False).exists(),
                            "Expected initial deactivation persisted before request")
                    device = exp.fixture()
                    now = exp.now()
                    start, end = exp.future()
                    due = exp.make(device, now - timedelta(hours=1), now + timedelta(hours=1))
                    exp.make(device, start, end)
                    path = reverse("admin-reservation-" + action, args=[due.pk])
                    form = {} if action == "approve" else {"reason": "NFR02-" + uuid4().hex}
                    perform(action + "-initial-inactive", "POST", path, valid_pair, form=form, fixture=device,
                            condition="live-issued-session-admin-disabled-before-first-entry")
                    perform(action + "-initial-inactive-no-csrf", "POST", path, twin_pair, form=form, fixture=device,
                            condition="separate-live-session-no-form-token-control", csrf_control=True)

        def lock_read():
            fixture_user(Role.STUDENT, Role.STUDENT)
            observer = conn.copy(alias="nfr02-lock-read-observer")
            identity2 = target(observer)
            require(identity2[-1] != identity[-1], "Expected an independent observer connection")

            def sanitized(**row):
                require(row["read"] and row["case"]=="I6", "Unexpected lock-read result")
                response, trace = row["response"]["response"], row["response"]["server"]
                pre, post = row["before"], row["after"]
                body = response["body"]
                protected = [exp.users[Role.STUDENT].username, pre["device"]["name"], pre["device"]["number"]]
                stable = exp.unchanged(pre,post)
                no_leak = not any(value in body for value in protected) and response["location"] is None
                no_work = not trace["decisions"] and not trace["commit_attempts"] and not trace["history_attempts"]
                ok = response["status"]==403 and stable and no_leak and no_work and bool(row["blockers"])
                phase = "inactive" if row["requested_revocation"][0]=="is_active" else "role"
                log(event="case",case="own-result-lock-"+phase,method="GET",path=row["response"]["path"],
                    status=response["status"],snapshot_equal=stable,no_protected_content=no_leak,
                    decision_absent=not trace["decisions"], no_business_commit=not trace["commit_attempts"],
                    observed_block=True, rows_unchanged=pre["rows"]==post["rows"],
                    occupancy_unchanged=pre["effective"]==post["effective"], history_unchanged=pre["history"]==post["history"],
                    before_fingerprint=exp.fingerprint(pre),after_fingerprint=exp.fingerprint(post),ok=ok)
                require(ok,"Lock-read authorization did not preserve the fixture")

            exp.observer, exp.report = observer, sanitized
            try:
                for deactivate in (True, False):
                    exp.i6(read=True,deactivate=deactivate)
            finally:
                observer.close()

        try:
            if scope == "Supplement":
                supplement()
            elif scope == "LockRead":
                lock_read()
            else:
                initial()
        finally:
            server.shutdown()
            thread.join(10)
            server.server_close()
            with transaction.atomic():
                owned_devices = Equipment.objects.filter(number__startswith=prefix)
                owned_bookings = Reservation.objects.filter(equipment__in=owned_devices)
                OperationHistory.objects.filter(reservation__in=owned_bookings).delete()
                owned_bookings.delete()
                owned_devices.delete()
                Session.objects.filter(pk__in=exp.session_keys).delete()
                User.objects.filter(username__startswith=prefix).delete()
            after = database_snapshot(conn, runner)
            log(event="isolated-after", cleanup=after == before, server_stopped=not thread.is_alive(), snapshot=after)
            require(after == before and not thread.is_alive(), "Fixture baseline not restored")
    require(inputs() == source, "Candidate changed during run")
    log(event="source-after", head=CANDIDATE, unchanged=True)


with Path(sys.argv[1]).open("x", encoding="utf-8") as stream:
    def log(**record):
        stream.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
        stream.flush()
    run(log, sys.argv[2] if len(sys.argv) > 2 else "Initial")
print("NFR002_CLOSEOUT_PROBE_OK")
