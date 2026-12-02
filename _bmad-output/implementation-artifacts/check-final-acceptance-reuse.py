"""Offline, JSON-only verification of the archived concurrency and UI evidence."""
import ast
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
A = Path(__file__).resolve().parent
CANDIDATE = "69321fdefe7a109dd15e15f2e7ec9bbdab0bba66"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def manifest(path):
    return {name: value.upper() for value, name in (
        row.split("  ", 1) for row in path.read_text(encoding="utf-8-sig").splitlines()
    )}


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()]


def named(rev, path, name):
    module = ast.parse(git("show", f"{rev}:{path}"))
    for node in module.body:
        if getattr(node, "name", None) == name or (
            isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name
        ):
            return ast.dump(node)
    raise AssertionError(name)


def archive(directory):
    entries = manifest(directory / "archive.sha256")
    assert entries and all(digest((directory / f).read_bytes()) == h for f, h in entries.items())
    return {"path": directory.relative_to(ROOT).as_posix(), "members": len(entries),
            "sha256": digest((directory / "archive.sha256").read_bytes())}


def same_blob(rev, path, expected):
    blob = git("show", f"{rev}:{path}")
    return expected in {digest(blob), digest(re.sub(b"(?<!\r)\n", b"\r\n", blob))}


assert git("rev-parse", "HEAD").decode().strip() == CANDIDATE
standard = next(A.glob("story-2-1-recheck-*/story-2-1-run-20261126-173610-155-*/nfr001-standard.jsonl"))
header, *rounds, footer = read_jsonl(standard)
assert len(rounds) == 10 and footer["cleanup"] and header["before"] == footer["after"]
assert header["schema_before"] == footer["schema_after"]
assert header["database"][:-1] == ["test_lab_booking", "lab_booking_test", "lab_booking_test",
                                  "127.0.0.1", 5433, "170012", "read committed", False, False]
std_receipt = []
for number, row in enumerate(rounds, 1):
    status = dict(collections.Counter(r["response"]["status"] for r in row["responses"]))
    pids = {r["server"]["pid"] for r in row["responses"]}
    offsets = row["start_distribution_ns"]
    assert row["round"] == number and len(pids) == len(offsets) == 20
    assert row["counts"] == {"success": 1, "conflict": 19, "no_response": 0, "other": 0}
    assert status == {201: 1, 409: 19} and all(r["role"] in {"student", "teacher"} for r in row["responses"])
    assert all("有效预约冲突" in r["response"]["body"] for r in row["responses"] if r["response"]["status"] == 409)
    assert len({r["path"] for r in row["responses"]}) == len({tuple(r["input"].items()) for r in row["responses"]}) == 1
    assert row["before"]["device"]["status"] == "available" and not row["before"]["effective"]
    assert len(row["after"]["rows"]) == len(row["after"]["effective"]) == 1
    assert row["after"]["effective"][0]["status"] == "pending" and row["observed_overlaps"]
    std_receipt.append({"round": number, "responses": status, "distinct_backends": len(pids),
                        "start_offset_min_ns": min(offsets), "start_offset_max_ns": max(offsets),
                        "start_spread_ns": max(offsets) - min(offsets),
                        "observed_lock_overlaps": len(row["observed_overlaps"])})
assert len({r["before"]["device"]["id"] for r in rounds}) == len(rounds)
assert "nfr001-standard exit=0" in (standard.parent / "stages.txt").read_text(encoding="utf-8-sig")
std_inputs = manifest(standard.parent / "before.sha256")
s21_paths = ("reservations/services.py", "reservations/models.py", "reservations/migrations/0001_initial.py",
             "equipment/services.py", "audit/services.py", "lab_booking/settings.py",
             "lab_booking/database_config.py", "requirements.txt")
s21_matching = {f: same_blob("930d3cb", f, std_inputs[f]) for f in s21_paths}
assert all(s21_matching.values()), s21_matching
nodes = {
    "reservations/services.py": ["BEIJING", "LOCAL_INPUT", "COMMIT_CANCELLATION_STATES", "ReservationFailed",
                                 "ReservationUnknown", "Submission", "require_applicant", "_recheck_applicant",
                                 "_decision_time", "_parse_local", "valid_window", "_expire",
                                 "_durable_operation", "submit_reservation"],
    "equipment/services.py": ["lock_equipment"],
    "accounts/policies.py": ["can_reserve", "RESERVATION_ROLES"],
    "audit/services.py": ["append_reservation_expiry", "EXPIRY_REASON"],
    "reservations/forms.py": ["ReservationForm"],
}
for f, names in nodes.items():
    for name in names:
        assert named("930d3cb", f, name) == named(CANDIDATE, f, name), (f, name)
stable = ("reservations/models.py", "reservations/migrations", "equipment/models.py", "equipment/migrations",
          "audit/models.py", "audit/migrations", "accounts/models.py", "lab_booking/database_config.py",
          "lab_booking/postgresql", "lab_booking/transactions.py", "requirements.txt")
assert not git("diff", "--name-only", "930d3cb", CANDIDATE, "--", *stable)
assert named("930d3cb", "lab_booking/settings.py", "DATABASES") == named(CANDIDATE, "lab_booking/settings.py", "DATABASES")

boundary = []
for pattern, rev, length in (("story-2-8-run-20261128-234855-*", "850d5fe", 36),
                             ("story-3-1-run-20261130-170421-*", "49f0b94", 45)):
    directory = next(A.glob(pattern))
    result = archive(directory)
    rows = read_jsonl(directory / "probe.jsonl")
    labels = [row["case"] for row in rows if "case" in row]
    assert len(labels) == length and rows[-1]["cleanup"] and rows[0]["before"] == rows[-1]["after"]
    assert rows[-1]["completed"] == labels
    before = manifest(directory / "source-before.sha256")
    assert before == manifest(directory / "source-after.sha256")
    paths = [p for p in ("audit/services.py", "equipment/services.py", "reservations/services.py",
                         "lab_booking/settings.py", "lab_booking/database_config.py") if p in before]
    assert all(same_blob(rev, path, before[path]) for path in paths)
    result.update(representative_commit=git("rev-parse", rev).decode().strip(), core_manifest_matches=paths,
                  cases=labels, native_probe_exit=json.loads(
                    (directory / "probe.receipt.json").read_text(encoding="utf-8-sig"))["exit"], cleanup=True)
    assert result["native_probe_exit"] == 0
    boundary.append(result)
assert not git("diff", "--name-only", "49f0b94", CANDIDATE, "--", "accounts/policies.py", "audit/services.py",
               "equipment/services.py", "reservations/services.py", "equipment/forms.py", "reservations/forms.py",
               "lab_booking/database_config.py", "lab_booking/postgresql", "requirements.txt")

ui = []
for pattern in ("ui-run-20261201-001936-*", "ui-review-fixes-20261201-145421-*"):
    directory = next(A.glob(pattern))
    result = archive(directory)
    prior = manifest(directory / "source-after.sha256")
    assert prior == manifest(directory / "source-before.sha256")
    result["source_count"] = len(prior)
    result["different_from_candidate_worktree"] = [p for p in prior if digest((ROOT / p).read_bytes()) != prior[p]]
    ui.append(result)
assert not ui[1]["different_from_candidate_worktree"]

print(json.dumps({"candidate": CANDIDATE, "standard_group": {
    "archive_source": standard.relative_to(ROOT).as_posix(), "archive_sha256": digest(standard.read_bytes()),
    "manifest_sha256": digest((standard.parent / "before.sha256").read_bytes()),
    "representative_commit": git("rev-parse", "930d3cb").decode().strip(), "matching_blobs": s21_matching,
    "unchanged_core_nodes": nodes, "unchanged_db_files": stable, "host": header["hostname"], "os": header["machine"],
    "python": header["python"], "database": header["database"][:-1], "cleanup": True, "rounds": std_receipt,
}, "later_boundary_batches": boundary, "ui_batches": ui}, ensure_ascii=True, indent=2))
