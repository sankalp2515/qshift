import json
import shutil
from pathlib import Path

import pytest

from qshift.verdict import evaluate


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
