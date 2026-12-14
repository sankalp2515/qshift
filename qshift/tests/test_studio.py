"""Studio server: security gates and the main API paths, on the bundled real evidence."""

import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from qshift import model, studio

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = (ROOT / "examples" / "session-client" / "slm.xml").read_text(encoding="utf-8")


class StudioServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = studio.State(ROOT / "evidence", guest="qshift-qnx", key=None, ssh_port=2222)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), studio.make_handler(cls.state, 0))
        cls.port = cls.server.server_address[1]
        cls.server.RequestHandlerClass = studio.make_handler(cls.state, cls.port)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None, token=True, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Host": host or f"127.0.0.1:{self.port}"}
        if token:
            headers["X-QShift-Token"] = self.state.token
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=headers)
        res = conn.getresponse()
        payload = res.read()
        conn.close()
        return res.status, payload

    def test_rejects_foreign_host(self):
        status, _ = self.request("GET", "/api/runs", host="evil.example:80")
        self.assertEqual(status, 421)

    def test_rejects_missing_token(self):
        status, body = self.request("GET", "/api/runs", token=False)
        self.assertEqual(status, 403)
        self.assertIn(b"token", body)

    def test_lists_real_runs_with_verdicts(self):
        status, body = self.request("GET", "/api/runs")
        self.assertEqual(status, 200)
        runs = {r["id"]: r for r in json.loads(body)}
        mutated = next(r for r in runs.values() if r["path"].endswith("real-mutated"))
        baseline = next(r for r in runs.values() if r["path"].endswith("real-baseline"))
        self.assertIs(mutated["equivalent"], False)
        self.assertEqual(mutated["failing"], ["O4", "O5", "O6"])
        self.assertIs(baseline["equivalent"], True)

    def test_run_model_and_unknown_run(self):
        runs = json.loads(self.request("GET", "/api/runs")[1])
        rid = next(r["id"] for r in runs if r["path"].endswith("real-mutated"))
        status, body = self.request("GET", f"/api/runs/{rid}")
        self.assertEqual(status, 200)
        m = json.loads(body)
        self.assertEqual(m["headline"]["state"], "not_equivalent")
        self.assertEqual(len(m["traces"]["plms"]["events"]), 6)
        self.assertEqual(self.request("GET", "/api/runs/..~..~etc")[0], 404)

    def test_convert_and_mistake(self):
        status, body = self.request("POST", "/api/convert", {"slm": EXAMPLE, "name": "slm.xml"})
        self.assertEqual(status, 200)
        m = json.loads(body)
        self.assertEqual(m["headline"]["state"], "unverified")
        ids = [x["id"] for x in m["mistakes"]]
        self.assertIn("stateless:client:server", ids)
        status, body = self.request("POST", "/api/mistake", {"plms": m["source"]["plms"], "id": "stateless:client:server"})
        self.assertEqual(status, 200)
        self.assertIn('"server:stateless"', json.loads(body)["plms"])

    def test_bad_xml_is_a_400_not_a_crash(self):
        status, body = self.request("POST", "/api/convert", {"slm": "<SLM:system><oops"})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body))

    def test_verify_validates_guest(self):
        status, _ = self.request("POST", "/api/verify", {"slm": EXAMPLE, "guest": "a b; rm -rf /"})
        self.assertEqual(status, 400)

    def test_json_embedding_is_script_safe(self):
        text = model.to_json({"x": "</script><script>alert(1)</script>"})
        self.assertNotIn("</script>", text)
        self.assertEqual(json.loads(text)["x"], "</script><script>alert(1)</script>")


class MistakeTest(unittest.TestCase):
    def test_only_named_component_changes(self):
        cfg = 'component "client" {\n    depend = ["server:session"]\n}\n\ncomponent "other" {\n    depend = ["server:session"]\n}\n'
        out = studio.apply_mistake(cfg, "stateless:client:server")
        self.assertIn('component "client" {\n    depend = ["server:stateless"]', out)
        self.assertIn('component "other" {\n    depend = ["server:session"]', out)


if __name__ == "__main__":
    unittest.main()
