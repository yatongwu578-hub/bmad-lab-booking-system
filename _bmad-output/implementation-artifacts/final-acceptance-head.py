"""Add only HEAD authorization evidence missing from the historical GET matrices."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request
from uuid import uuid4
from wsgiref.simple_server import make_server
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import django

django.setup()
from django.conf import settings
from django.contrib.sessions.models import Session
from django.db import connections, transaction
from django.urls import reverse

from accounts.models import Role, User
from audit.models import OperationHistory
from equipment.models import Equipment, EquipmentStatus
from equipment.services import change_equipment_status
from lab_booking.database_config import HOST
from lab_booking.test_runner import IsolatedPostgresRunner
from reservations.management.commands.verify_admin_reservations import database_snapshot
from reservations.management.commands.verify_reservation_transactions import (
    Experiment, ProbeWSGI, QuietHandler, ThreadedServer, query, require, target,
)

CANDIDATE = "69321fdefe7a109dd15e15f2e7ec9bbdab0bba66"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8").splitlines()


def inputs():
    scope = ["accounts", "audit", "equipment", "lab_booking", "reservations", "manage.py", "requirements.txt"]
    require(git("rev-parse", "HEAD") == [CANDIDATE] and
            not git("status", "--porcelain", "-uall", "--", *scope), "Candidate source guard failed")
    return {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in git("ls-files", "--", *scope)}


def run(log):
    initial = inputs()
    log(event="source-before", head=CANDIDATE, at=datetime.now().astimezone(), inputs=initial,
        probe_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    require(settings.LAB_BOOKING_DB_MODE == "test" and list(connections) == ["default"],
            "Requires the guarded test database")
    app = connections["default"]
    runner = IsolatedPostgresRunner(verbosity=0, parallel=1, keepdb=True)
    identity = target(app)
    require(query(app, "SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() "
                       "AND backend_type='client backend' AND pid<>pg_backend_pid()") == (0,),
            "Fixture database is not exclusive")
    runner.setup_databases(aliases={"default": True})
    before = database_snapshot(app, runner)
    require(len(before["schema"][0]) == 12 and len(before["schema"][1]) == 19
            and all(row["count"] == 0 for row in before["rows"].values()), "Fixture baseline changed")
    log(event="isolated-before", identity=identity, snapshot=before)
    cases, prefix = {}, "FAHEAD-" + uuid4().hex[:10] + "-"
    with make_server(HOST, 0, ProbeWSGI(cases), server_class=ThreadedServer,
                     handler_class=QuietHandler) as server:
        exp = Experiment(app, server, cases, prefix, log)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            roles = {"student": Role.STUDENT, "teacher": Role.TEACHER, "admin": Role.ADMIN,
                     "flagged-student": Role.STUDENT, "inactive-admin": Role.ADMIN}
            jars = {None: exp.pair(None)[0]}
            for key, role in roles.items():
                exp.users[key] = User.objects.create_user(username=prefix + key, role=role,
                    password=exp.password, is_staff=key == "flagged-student",
                    is_superuser=key == "flagged-student")
                jars[key] = exp.pair(key, reverse("identity"))[0]
            User.objects.filter(pk=exp.users["inactive-admin"].pk).update(is_active=False)
            device = exp.fixture()
            change_equipment_status(exp.users["admin"], device.pk, EquipmentStatus.MAINTENANCE)
            require(len(exp.snapshot(device)["history"]) == 1, "Committed nonempty history fixture missing")

            def head(kind, actor, route, obj, expected):
                request_id = uuid4().hex
                trace = {}
                cases[request_id] = trace, {"capture_principal": True}
                pre = exp.snapshot(device)
                try:
                    response = jars[actor].open(Request(exp.base + route, method="HEAD",
                        headers={"X-Story21-Probe": request_id}), timeout=20)
                except HTTPError as err:
                    response = err
                with response:
                    status, body, redirect = response.code, response.read(), response.headers.get("Location")
                    headers = str(response.headers)
                cases.pop(request_id)
                post = exp.snapshot(device)
                principal = trace.get("principal")
                stable = exp.unchanged(pre, post)
                private = [u.username for u in exp.users.values()] + [device.name, device.number]
                no_leak = not body and not any(value in headers for value in private)
                allowed_location = reverse("login") + "?next=" + route if expected == 302 else None
                expected_role = roles.get(actor) if actor != "inactive-admin" else None
                sql = trace.get("sql", [])
                sql_ok = (not sql if kind != "legal-control" else
                          all(s.startswith("SELECT ") and "FOR UPDATE" not in s for s in sql))
                ok = (status == expected and no_leak and redirect == allowed_location and stable and sql_ok
                      and principal and principal["role"] == expected_role)
                log(event="case", kind=kind, actor=actor or "anonymous", principal=principal, method="HEAD",
                    route=route, object=obj, status=status, expected=expected, no_protected_content=no_leak,
                    redirect_matches=redirect == allowed_location, no_unexpected_business_sql=sql_ok,
                    snapshot_equal=stable, before_fingerprint=exp.fingerprint(pre),
                    after_fingerprint=exp.fingerprint(post), ok=bool(ok))
                require(ok, f"HEAD authorization assertion failed: {kind}/{actor}/{obj}")

            for actor in (None, "inactive-admin", "student", "teacher", "flagged-student"):
                denial = 302 if actor in (None, "inactive-admin") else 403
                for label, pk in (("existing-history", device.pk), ("missing-device", 2**62)):
                    head("anonymous" if actor is None else "role-or-session-denial", actor,
                         reverse("equipment-history", args=[pk]), label, denial)
            for actor in (None, "inactive-admin", "student", "teacher", "admin"):
                expected = 302 if actor in (None, "inactive-admin") else 200
                head("anonymous" if actor is None else "session-denial" if expected == 302 else "legal-control",
                     actor, reverse("identity"), "current-principal", expected)
            head("legal-control", "admin", reverse("equipment-history", args=[device.pk]), "existing-history", 200)
            head("legal-control", "admin", reverse("equipment-history", args=[2**62]), "missing-device", 404)
        finally:
            server.shutdown()
            thread.join(10)
            server.server_close()
            with transaction.atomic():
                fixture_devices = Equipment.objects.filter(number__startswith=prefix)
                OperationHistory.objects.filter(equipment__in=fixture_devices).delete()
                fixture_devices.delete()
                Session.objects.filter(session_key__in=exp.session_keys).delete()
                User.objects.filter(username__startswith=prefix).delete()
            after = database_snapshot(app, runner)
            log(event="isolated-after", cleanup=after == before, server_stopped=not thread.is_alive(), snapshot=after)
            require(after == before and not thread.is_alive(), "Failed to restore fixture database")
    require(inputs() == initial, "Source changed during probe")
    log(event="source-after", unchanged=True, head=CANDIDATE)


with Path(sys.argv[1]).open("x", encoding="utf-8") as stream:
    def log(**item):
        stream.write(json.dumps(item, ensure_ascii=False, default=str) + "\n")
        stream.flush()

    run(log)
print("FINAL_HEAD_PROBE_OK")
