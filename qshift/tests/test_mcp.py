"""MCP server: protocol framing, tools, and the rule that only a QNX run can accept a fix."""

import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from qshift import mcp, target

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = (ROOT / "examples" / "session-client" / "slm.xml").read_text(encoding="utf-8")
MUTATED_CFG = (ROOT / "evidence" / "real-mutated" / "plms" / "config.cfg").read_text(encoding="utf-8")


class Client:
    def __init__(self, tools):
        self.out = io.StringIO()
        self.server = mcp.Server(tools, out=self.out)
        self.next_id = 0

    def raw(self, line):
        start = self.out.tell()
        self.server.handle(line)
        self.out.seek(start)
        replies = [json.loads(l) for l in self.out.read().splitlines() if l.strip()]
        self.out.seek(0, io.SEEK_END)
        return replies

    def request(self, method, params=None):
        self.next_id += 1
        replies = self.raw(json.dumps({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params or {}}))
        return replies[-1]

    def call(self, name, **arguments):
        return self.request("tools/call", {"name": name, "arguments": arguments})["result"]


class McpTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.client = Client(mcp.QShiftTools(ROOT / "evidence", guest=None, key=None))

    def test_initialize_and_list(self):
        init = self.client.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                                  "clientInfo": {"name": "test-agent", "version": "1"}})["result"]
        self.assertEqual(init["protocolVersion"], "2025-06-18")
        self.assertIn("tools", init["capabilities"])
        self.assertIn("Only qshift_verify", init["instructions"])
        self.assertEqual(self.client.raw('{"jsonrpc":"2.0","method":"notifications/initialized"}'), [])
        names = [t["name"] for t in self.client.request("tools/list")["result"]["tools"]]
        self.assertEqual(names, ["qshift_convert", "qshift_obligations", "qshift_diagnose", "qshift_runs", "qshift_verify"])
        verify = next(t for t in self.client.request("tools/list")["result"]["tools"] if t["name"] == "qshift_verify")
        self.assertIn("rationale", verify["inputSchema"]["required"])

    def test_unknown_version_gets_latest(self):
        init = self.client.request("initialize", {"protocolVersion": "1999-01-01"})["result"]
        self.assertEqual(init["protocolVersion"], mcp.PROTOCOL_VERSIONS[0])

    def test_protocol_errors(self):
        self.assertEqual(self.client.raw("{not json")[0]["error"]["code"], -32700)
        self.assertEqual(self.client.request("nope")["error"]["code"], -32601)
        self.assertEqual(self.client.request("tools/call", {"name": "rm_rf"})["error"]["code"], -32602)
        bad = self.client.call("qshift_convert", slm=EXAMPLE, evil="1")
        self.assertTrue(bad["isError"])
        self.assertIn("unknown argument", bad["content"][0]["text"])

    def test_convert_and_obligations(self):
        res = self.client.call("qshift_convert", slm=EXAMPLE)
        self.assertFalse(res["isError"])
        data = res["structuredContent"]
        self.assertIn('"server:session"', data["plms_config"])
        self.assertTrue(all(row["docs"] for row in data["ledger"]))
        obs = self.client.call("qshift_obligations", slm=EXAMPLE)["structuredContent"]
        self.assertEqual(len(obs["checks"]), 7)
        self.assertEqual(obs["operation"], {"op": "restart", "target": "server"})

    def test_bad_slm_is_a_tool_error(self):
        res = self.client.call("qshift_convert", slm="<SLM:system><broken")
        self.assertTrue(res["isError"])
        self.assertIn("SLM config rejected", res["content"][0]["text"])

    def test_diagnose_recorded_failure_points_at_the_line(self):
        data = self.client.call("qshift_diagnose", run_id="evidence~real-mutated")["structuredContent"]
        self.assertFalse(data["equivalent"])
        self.assertTrue(all(f["supervisor"] == "QPLMS" for f in data["failing_checks"]))
        diff = data["config_differences"]
        self.assertEqual(len(diff), 1)
        self.assertEqual(diff[0]["component"], "client")
        self.assertEqual(diff[0]["expected"], '"server:session"')
        self.assertEqual(diff[0]["found"], '"server:stateless"')
        self.assertEqual(diff[0]["slm_line"], 10)
        self.assertTrue(diff[0]["docs"])

    def test_diagnose_static_is_not_a_verdict(self):
        data = self.client.call("qshift_diagnose", slm=EXAMPLE, plms_config=MUTATED_CFG)["structuredContent"]
        self.assertIsNone(data["equivalent"])
        self.assertEqual(data["verdict"], "not run")
        self.assertEqual([d["component"] for d in data["config_differences"]], ["client"])

    def test_bad_run_id(self):
        self.assertTrue(self.client.call("qshift_diagnose", run_id="../../etc")["isError"])
        self.assertTrue(self.client.call("qshift_diagnose", run_id="evidence~nope")["isError"])

    def test_runs(self):
        runs = self.client.call("qshift_runs", limit=50)["structuredContent"]["runs"]
        self.assertIn("evidence~real-mutated", [r["id"] for r in runs])

    def test_verify_without_guest_refuses(self):
        res = self.client.call("qshift_verify", slm=EXAMPLE, plms_config=MUTATED_CFG, rationale="x")
        self.assertTrue(res["isError"])
        self.assertIn("without --guest", res["content"][0]["text"])

    def test_verify_needs_rationale(self):
        tools = mcp.QShiftTools(self.tmp, guest="qshift-qnx", key=None)
        res = Client(tools).call("qshift_verify", slm=EXAMPLE, plms_config=MUTATED_CFG)
        self.assertTrue(res["isError"])
        self.assertIn("rationale", res["content"][0]["text"])

    def _fake_run(self, bundle):
        def run(evidence, slm_text, plms_text, **_):
            shutil.copytree(ROOT / "evidence" / bundle, evidence)
        return run

    def test_verify_verdict_comes_from_the_trace_not_the_agent(self):
        tools = mcp.QShiftTools(self.tmp, guest="qshift-qnx", key=None, client="test-agent")
        client = Client(tools)
        fixed = MUTATED_CFG.replace('depend = ["server:stateless"]', 'depend = ["server:session"]', 1)
        # A correct config still fails when the trace says so: the verdict is the evidence's.
        with mock.patch.object(target, "run", self._fake_run("real-mutated")):
            res = client.call("qshift_verify", slm=EXAMPLE, plms_config=fixed, rationale="restore session dependency")
        self.assertFalse(res["isError"])
        self.assertFalse(res["structuredContent"]["equivalent"])
        with mock.patch.object(target, "run", self._fake_run("real-baseline")):
            res = client.call("qshift_verify", slm=EXAMPLE, plms_config=fixed, rationale="restore session dependency")
        data = res["structuredContent"]
        self.assertTrue(data["equivalent"])
        evidence = Path(data["evidence"])
        prov = json.loads((evidence / "agent.json").read_text(encoding="utf-8"))
        self.assertEqual(prov["author"], "agent")
        self.assertEqual(prov["client"], "test-agent")
        self.assertEqual(prov["rationale"], "restore session dependency")
        self.assertTrue((evidence / "report.html").is_file())

    def test_failed_run_leaves_no_bundle_and_no_verdict(self):
        tools = mcp.QShiftTools(self.tmp, guest="qshift-qnx", key=None)

        def boom(evidence, *a, **k):
            evidence.mkdir(parents=True)
            raise RuntimeError("guest unreachable: try --replay")
        with mock.patch.object(target, "run", boom):
            res = Client(tools).call("qshift_verify", slm=EXAMPLE, plms_config=MUTATED_CFG, rationale="x")
        self.assertTrue(res["isError"])
        self.assertIn("no verdict", res["content"][0]["text"])
        self.assertEqual(list((self.tmp / "agent").iterdir()), [])


class StdioTest(unittest.TestCase):
    def test_real_stdio_session(self):
        lines = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "qshift_obligations", "arguments": {"slm": EXAMPLE}}},
        ]
        proc = subprocess.run([sys.executable, "-m", "qshift", "mcp", "--evidence", str(ROOT / "evidence")],
                              input="\n".join(json.dumps(l) for l in lines) + "\n", capture_output=True,
                              text=True, encoding="utf-8", cwd=ROOT, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        replies = [json.loads(l) for l in proc.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2])
        self.assertEqual(len(replies[1]["result"]["structuredContent"]["checks"]), 7)


if __name__ == "__main__":
    unittest.main()
