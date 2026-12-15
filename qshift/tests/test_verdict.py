import hashlib
import json
import shutil
from pathlib import Path

import pytest

from qshift.verdict import evaluate, verify_digests


DATA = Path(__file__).parent / "data"
OBLIGATIONS = [
    {"id": identifier, "kind": kind, "subject": subject, "phase": phase, **fields}
    for identifier, kind, subject, phase, fields in (
        ("O-start-client", "started_before", "server", "before_marker", {"other": "client"}),
        ("O-start-control", "started_before", "server", "before_marker", {"other": "control"}),
        ("O-term", "term_before", "client", "after_marker", {"other": "server"}),
        ("O-relaunched", "relaunched", "client", "after_marker", {}),
        ("O-restarted-server", "relaunched", "server", "after_marker", {}),
        ("O-restart-order", "start_after", "client", "after_marker", {"other": "server"}),
        ("O-untouched", "untouched", "control", "after_marker", {}),
    )
]


def _synthetic(name):
    path = DATA / name
    assert json.loads((path / "run.json").read_text(encoding="utf-8"))["synthetic"] is True
    return path


def test_session_baseline():
    verdict = evaluate(OBLIGATIONS, _synthetic("baseline"))
    expected = {obligation["id"]: "PASS" for obligation in OBLIGATIONS}
    assert verdict["slm"] == verdict["plms"] == expected
    assert verdict["equivalent"] is True
    assert verdict["reasons"] == []
    assert verdict["details"]["plms"]["O-relaunched"]["events"] == [2, 5, 8]


def test_stateless_client_keeps_pid():
    verdict = evaluate(OBLIGATIONS, _synthetic("mutated"))
    assert verdict["equivalent"] is False
    assert verdict["slm"]["O-relaunched"] == "PASS"
    assert verdict["plms"]["O-relaunched"] == "FAIL"
    assert verdict["plms"]["O-untouched"] == "PASS"
    assert "O-relaunched relaunched(client): FAIL under plms: kept pid 4123" in verdict["reasons"]


def test_missing_plms_trace(tmp_path):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "missing")
    (evidence / "plms" / "events.tsv").unlink()
    verdict = evaluate(OBLIGATIONS, evidence)
    assert verdict["equivalent"] is None
    assert set(verdict["plms"].values()) == {"MISSING"}
    assert set(verdict["slm"].values()) == {"PASS"}


def test_malformed_line_reports_file_and_line(tmp_path):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "malformed")
    with (evidence / "plms" / "events.tsv").open("a", encoding="utf-8") as trace:
        trace.write("START\tclient\tinvalid-pid\n")
    with pytest.raises(ValueError, match=r"events\.tsv:9: malformed trace line"):
        evaluate(OBLIGATIONS, evidence)


@pytest.mark.parametrize(("filename", "before", "after"), [
    ("events.tsv", "START\tclient\t4132\n", ""),
    ("events.tsv", "START\tclient\t4132\n", "START\tclient\t4123\n"),
    ("events.tsv", "START\tclient\t4132\n", "START\tclient\t4132\nSTART\tclient\t4133\n"),
    ("liveness.txt", "client 4132 alive", "client 4132 dead"),
])
def test_relaunch_requires_one_new_start_and_a_live_pid(tmp_path, filename, before, after):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "bad-relaunch")
    path = evidence / "plms" / filename
    content = path.read_text(encoding="utf-8")
    assert before in content
    path.write_text(content.replace(before, after), encoding="utf-8")
    verdict = evaluate(OBLIGATIONS, evidence)
    assert verdict["plms"]["O-relaunched"] == "FAIL"
    assert verdict["equivalent"] is False


def test_timed_crash_relaunch_requires_old_pid_dead(tmp_path):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "timed-kill")
    checks = [
        {**check, "kind": "term_after_kill"} if check["id"] == "O-term" else check
        for check in OBLIGATIONS
    ]
    for side in ("slm", "plms"):
        trace = evidence / side / "events.tsv"
        rows = trace.read_text().splitlines()
        initial = next(row for row in rows if row.startswith("START\tserver\t"))
        old = initial.split("\t")[2]
        timed = [
            f"{row}\t{index}.125" if row != "RESTART" else f"KILL\t\t\t{index}.125"
            for index, row in enumerate(rows) if row != f"TERM\tserver\t{old}"
        ]
        trace.write_text("\n".join(timed) + "\n", encoding="utf-8")
        liveness = evidence / side / "liveness.txt"
        with liveness.open("a", encoding="utf-8") as values:
            values.write(f"server {old} dead\n")

    assert evaluate(checks, evidence)["equivalent"] is True
    assert evaluate(OBLIGATIONS, evidence)["equivalent"] is True
    liveness.write_text(liveness.read_text().replace(f"server {old} dead", f"server {old} alive"))
    verdict = evaluate(checks, evidence)
    assert verdict["plms"]["O-restarted-server"] == "FAIL"
    assert verdict["equivalent"] is False


def test_verify_digests_reports_changed_and_missing_files(tmp_path):
    slm = tmp_path / "slm"
    slm.mkdir()
    original = b"trace\n"
    trace = slm / "events.tsv"
    trace.write_bytes(original)
    digest = hashlib.sha256(original).hexdigest()
    (tmp_path / "run.json").write_text(json.dumps({"files": {"slm/events.tsv": digest}}))
    assert verify_digests(tmp_path) == []
    trace.write_bytes(b"trace\r\n")
    assert verify_digests(tmp_path) == ["sha256 mismatch: slm/events.tsv"]
    trace.unlink()
    assert verify_digests(tmp_path) == ["missing or unreadable evidence: slm/events.tsv"]


def test_repeated_term_of_same_pid_does_not_change_relaunch(tmp_path):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "duplicate-term")
    trace = evidence / "plms" / "events.tsv"
    content = trace.read_text(encoding="utf-8")
    term = next(row for row in content.splitlines(keepends=True) if row.startswith("TERM\tclient\t"))
    trace.write_text(content.replace(term, term * 2), encoding="utf-8")
    verdict = evaluate(OBLIGATIONS, evidence)
    assert verdict["equivalent"] is True
    assert "recorded 2 TERM events" in verdict["details"]["plms"]["O-relaunched"]["observed"]


@pytest.mark.parametrize(
    "change", [None, "kind", "component", "pid", "order", "extra", "missing", "file", "empty"],
)
def test_slog2_must_match_the_probe_events_in_order(tmp_path, change):
    evidence = shutil.copytree(_synthetic("baseline"), tmp_path / "slog2")
    (evidence / "run.json").write_text(json.dumps({"slog2_probe_events": True}), encoding="utf-8")
    for side in ("slm", "plms"):
        events = (evidence / side / "events.tsv").read_text(encoding="utf-8").splitlines()
        records = [" ".join(row.split("\t")[:3]) for row in events if row != "RESTART"]
        path = evidence / side / "slog2.txt"
        if side == "plms":
            if change == "file":
                path.unlink(missing_ok=True)
                continue
            if change == "order":
                records[0], records[1] = records[1], records[0]
            elif change == "kind":
                records[0] = records[0].replace("START", "TERM")
            elif change == "component":
                records[0] = records[0].replace("server", "other")
            elif change == "pid":
                records[0] = "START server 123"
            elif change == "missing":
                records.pop()
            elif change == "extra":
                records.append(records[0])
            elif change == "empty":
                records.clear()
        prefix = "Dec 15 13:00:00.000  qshift_probe.25  events*  0  QSHIFT_PROBE "
        path.write_text("".join(f"{prefix}{record}\n" for record in records), encoding="utf-8")

    result = evaluate(OBLIGATIONS, evidence)
    if change is None:
        assert result["equivalent"] is True
        assert result["reasons"] == []
    else:
        assert result["equivalent"] is None
        assert any(reason.startswith("plms:") and "slog2.txt" in reason for reason in result["reasons"])
