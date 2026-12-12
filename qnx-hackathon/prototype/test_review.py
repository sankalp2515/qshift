"""Exercise the host CLI against positive, negative, and unsupported inputs."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"


class ReviewTest(unittest.TestCase):
    def run_review(self, baseline, candidate, contract, as_json=False):
        with TemporaryDirectory() as directory:
            base_path = Path(directory) / "baseline.xml"
            candidate_path = Path(directory) / "candidate.xml"
            contract_path = Path(directory) / "contract.json"
            for path, contents in zip(
                (base_path, candidate_path, contract_path), (baseline, candidate, contract)
            ):
                path.write_text(contents, encoding="utf-8")
            command = [sys.executable, "-X", "utf8", str(ROOT / "review.py"),
                       str(base_path), str(candidate_path), str(contract_path)]
            if as_json:
                command.append("--json")
            return subprocess.run(command, cwd=directory, capture_output=True, encoding="utf-8")

    def test_illustrative_configurations(self):
        baseline = (EXAMPLES / "baseline.xml").read_text(encoding="utf-8")
        candidate = (EXAMPLES / "candidate.xml").read_text(encoding="utf-8")
        contract = (EXAMPLES / "contract.json").read_text(encoding="utf-8")
        original_wait = '    <SLM:waitfor wait="pathname">/dev/demo-sensor</SLM:waitfor>\n'
        cases = [
            ("unchanged", baseline, 0, "PASS"),
            ("cosmetic", baseline.replace("    <SLM:depend>", "      <SLM:depend>"), 0, "PASS"),
            ("no wait", candidate, 1, "REGRESSION"),
            ("omitted wait", baseline.replace(original_wait, ""), 1, "REGRESSION"),
            ("wrong path", baseline.replace("/dev/demo-sensor", "/dev/wrong"), 1, "REGRESSION"),
            ("lost chain", baseline.replace("<SLM:depend>status-service</SLM:depend>", ""), 1, "REGRESSION"),
            ("malformed", baseline[:-20], 2, "INDETERMINATE"),
            ("missing reference", baseline.replace("<SLM:depend>status-service", "<SLM:depend>missing"), 2, "INDETERMINATE"),
            ("cycle", baseline.replace("<SLM:depend>sensor-service", "<SLM:depend>operator-display"), 2, "INDETERMINATE"),
            ("DTD", "<!DOCTYPE test>\n" + baseline, 2, "INDETERMINATE"),
            ("module", baseline.replace("</SLM:system>", '<SLM:module name="test"/></SLM:system>'), 2, "INDETERMINATE"),
        ]
        for name, revision, exit_code, verdict in cases:
            with self.subTest(name=name):
                result = self.run_review(baseline, revision, contract)
                self.assertEqual(result.returncode, exit_code, result.stderr)
                self.assertTrue((result.stderr or result.stdout).startswith(verdict))

    def test_qnx_network_example(self):
        # Minimal host fixture modeled on the QNX 8.0 SLM network example.
        baseline = (EXAMPLES / "baseline.xml").read_text(encoding="utf-8")
        names = {
            "sensor-service": "io-sock", "status-service": "if_up",
            "operator-display": "ifconfig", "/dev/demo-sensor": "/dev/socket",
        }
        for old, new in names.items():
            baseline = baseline.replace(old, new)
        baseline = baseline.replace("/opt/demo/bin/", "/sbin/")
        baseline = baseline.replace(
            "<SLM:depend>io-sock</SLM:depend>",
            '<SLM:depend>io-sock</SLM:depend>\n    <SLM:waitfor wait="exits"/>',
        )
        candidate = baseline.replace('wait="pathname">/dev/socket', 'wait="delay">100')
        contract = json.dumps({"consumer": "ifconfig", "producer": "io-sock", "pathname": "/dev/socket"})
        result = self.run_review(baseline, candidate, contract, as_json=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["baseline"]["passes"])
        self.assertEqual(report["verdict"], "REGRESSION")
        self.assertEqual(report["candidate"]["wait_line"], 4)
        self.assertEqual([edge["requires"] for edge in report["candidate"]["chain"]], ["if_up", "io-sock"])


if __name__ == "__main__":
    unittest.main()
