"""Report page, view model and the CLI's report / --json paths, on the bundled real evidence."""

import io
import json
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from qshift import cli, model, obligations, report, verdict
from qshift.slm import parse

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "session-client" / "slm.xml"
MUTATED = ROOT / "evidence" / "real-mutated"
BASELINE = ROOT / "evidence" / "real-baseline"


def build(evidence):
    system = parse(EXAMPLE)
    v = verdict.evaluate(obligations.derive(system, {"op": "restart", "target": "server"}), evidence)
    return model.build(system, slm_text=EXAMPLE.read_text(encoding="utf-8"), source_name="slm.xml",
                       verdict=v, evidence_dir=evidence)


def embedded(page):
    raw = re.search(r'<script id="qshift-boot" type="application/json">(.*?)</script>', page, re.S).group(1)
    return json.loads(raw)


class ModelTest(unittest.TestCase):
    def test_headline_names_the_failing_behaviour(self):
        m = build(MUTATED)
        self.assertEqual(m["headline"]["state"], "not_equivalent")
        self.assertEqual([f["id"] for f in m["headline"]["failing"]], ["O4", "O5", "O6"])
        self.assertIn("under QPLMS", m["headline"]["sentence"])
        self.assertTrue(m["source"]["plms_edited"])  # the mutated bundle ran a hand-edited config

    def test_baseline_is_not_marked_edited(self):
        m = build(BASELINE)
        self.assertEqual(m["headline"]["state"], "equivalent")
        self.assertFalse(m["source"]["plms_edited"])

    def test_unverified_without_evidence(self):
        system = parse(EXAMPLE)
        m = model.build(system, slm_text=EXAMPLE.read_text(encoding="utf-8"), source_name="slm.xml")
        self.assertEqual(m["headline"]["state"], "unverified")
        self.assertIsNone(m["traces"])

    def test_events_accept_optional_timestamps(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "events.tsv"
            p.write_text("START\tserver\t1\t10.5\nRESTART\t\t\t20.0\nTERM\tserver\t1\n", encoding="utf-8")
            ev = model.read_events(p)
        self.assertEqual([e["t"] for e in ev], [10.5, 20.0, None])
        self.assertEqual(ev[1]["kind"], "MARKER")

    def test_integrity_detects_a_changed_file(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "slm").mkdir()
            (d / "slm" / "events.tsv").write_text("START\tserver\t1\n", encoding="utf-8")
            good = model._sha256(d / "slm" / "events.tsv")
            self.assertTrue(model.integrity(d, {"files": {"slm/events.tsv": good}})["ok"])
            (d / "slm" / "events.tsv").write_text("START\tserver\t2\n", encoding="utf-8")
            check = model.integrity(d, {"files": {"slm/events.tsv": good}})
        self.assertFalse(check["ok"])
        self.assertEqual(check["mismatched"], ["slm/events.tsv"])


@unittest.skipUnless(report.UI_FILE.is_file(), "UI bundle not built")
class ReportPageTest(unittest.TestCase):
    def test_page_embeds_the_model_and_a_noscript_summary(self):
        page = report.build(build(MUTATED))
        self.assertEqual(embedded(page)["model"]["headline"]["state"], "not_equivalent")
        self.assertIn("<noscript><h1>QShift: Not equivalent</h1>", page)
        self.assertNotIn("<!--qshift:boot-->", page)
        self.assertNotRegex(page, r"https?://(?!www\.qnx\.com)[^\s\"']+\.(js|css|woff2?)")  # no network assets

    def test_cli_report_and_json(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.html"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["--no-color", "report", str(MUTATED), "-o", str(out)]), 0)
            self.assertIn("qshift-boot", out.read_text(encoding="utf-8"))
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            rc = cli.main(["--no-color", "verify", str(EXAMPLE), "--replay", str(MUTATED), "--json"])
        self.assertEqual(rc, 2)
        data = json.loads(buf.getvalue())
        self.assertIs(data["equivalent"], False)
        self.assertEqual([o["id"] for o in data["obligations"] if o["plms"] == "FAIL"], ["O4", "O5", "O6"])


class RecoveryTimeTest(unittest.TestCase):
    """Recovery time is information only: marker to the last START after it, from events.tsv."""

    def test_kill_baseline_times_match_the_trace(self):
        kill = ROOT / "evidence" / "real-kill-baseline"
        self.assertEqual(model.recovery_ms(model.read_events(kill / "slm" / "events.tsv")), 1386.3)
        self.assertEqual(model.recovery_ms(model.read_events(kill / "plms" / "events.tsv")), 1306.6)

    def test_no_start_after_the_operation_gives_none(self):
        dead = ROOT / "evidence" / "real-repair-backoff-mutated" / "plms" / "events.tsv"
        self.assertIsNone(model.recovery_ms(model.read_events(dead)))
        self.assertIsNone(model.recovery_ms([]))


if __name__ == "__main__":
    unittest.main()
