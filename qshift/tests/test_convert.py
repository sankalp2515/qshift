import unittest

from qshift import emit, lint, obligations
from qshift.slm import SlmError, parse_text

SESSION = """<SLM:system>
  <SLM:component name="server">
    <SLM:command>/bin/sh</SLM:command>
    <SLM:args>/qshift/probe.sh server</SLM:args>
    <SLM:waitfor wait="pathname">/tmp/server.ready</SLM:waitfor>
  </SLM:component>
  <SLM:component name="client">
    <SLM:command>/bin/sh</SLM:command>
    <SLM:args>/qshift/probe.sh client</SLM:args>
    <SLM:depend state="session">server</SLM:depend>
  </SLM:component>
  <SLM:component name="control">
    <SLM:command>/bin/sh</SLM:command>
    <SLM:args>/qshift/probe.sh control</SLM:args>
    <SLM:depend state="stateless">server</SLM:depend>
  </SLM:component>
</SLM:system>
"""


class ParseTests(unittest.TestCase):
    def test_session_example(self):
        system = parse_text(SESSION)
        self.assertEqual(list(system.components), ["server", "client", "control"])
        dep = system.components["client"].depends[0]
        self.assertEqual((dep.name, dep.state, dep.explicit, dep.line), ("server", "session", True, 10))
        self.assertEqual(system.components["server"].wait.kind, "pathname")

    def test_unknown_element_names_line(self):
        bad = SESSION.replace("<SLM:args>/qshift/probe.sh client</SLM:args>", "<SLM:bogus>x</SLM:bogus>")
        with self.assertRaises(SlmError) as ctx:
            parse_text(bad)
        self.assertIn("line 9", str(ctx.exception))

    def test_cycle_rejected(self):
        cyc = """<SLM:system>
          <SLM:component name="a"><SLM:command>/a</SLM:command><SLM:depend>b</SLM:depend></SLM:component>
          <SLM:component name="b"><SLM:command>/b</SLM:command><SLM:depend>a</SLM:depend></SLM:component>
        </SLM:system>"""
        with self.assertRaises(SlmError):
            parse_text(cyc)

    def test_unknown_dependency(self):
        with self.assertRaises(SlmError):
            parse_text(SESSION.replace(">server</SLM:depend>", ">nobody</SLM:depend>", 1))


class ConvertTests(unittest.TestCase):
    def test_emits_depend_and_wait(self):
        cfg, ledger = emit.convert(parse_text(SESSION, "slm.xml"))
        self.assertIn('depend = ["server:session"]', cfg)
        self.assertIn('depend = ["server:stateless"]', cfg)
        self.assertIn('waitfor_pathname("/tmp/server.ready", 100, 50000)', cfg)
        self.assertTrue(all(row["docs"] for row in ledger))
        # Every emitted row points at a real line of the generated config.
        lines = cfg.splitlines()
        for row in ledger:
            if row["plms_line"]:
                self.assertTrue(1 <= row["plms_line"] <= len(lines))

    def test_syntax_accepted_by_real_plms(self):
        # Pinned to what plms -d accepted on a QNX 8.0 guest on 14 Dec:
        # term_timeout is a bare number and sequence entries are quoted strings.
        text = SESSION.replace('<SLM:command>/bin/sh</SLM:command>',
                               '<SLM:command>/bin/sh</SLM:command>\n    <SLM:stop timeout="3000">SIGTERM</SLM:stop>', 1)
        cfg, _ = emit.convert(parse_text(text, "slm.xml"))
        self.assertRegex(cfg, r"term_timeout = \d+\n")
        self.assertNotIn('term_timeout = "', cfg)
        self.assertIn('start_sequence = ["main"]', cfg)
        self.assertIn('stop_sequence = ["stop"]', cfg)
        self.assertNotIn("[main]", cfg)

    def test_ledger_line_points_at_depend(self):
        cfg, ledger = emit.convert(parse_text(SESSION, "slm.xml"))
        row = next(r for r in ledger if r["rule"] == "depend.explicit" and r["component"] == "client")
        self.assertIn("server:session", cfg.splitlines()[row["plms_line"] - 1])
        self.assertEqual(row["status"], "EXACT")

    def test_unspecified_state_is_flagged(self):
        cfg, ledger = emit.convert(parse_text(SESSION.replace(' state="session"', ""), "slm.xml"))
        row = next(r for r in ledger if r["component"] == "client" and r["rule"].startswith("depend"))
        self.assertEqual((row["rule"], row["status"]), ("depend.unspecified", "CHANGED"))
        self.assertIn('"server:session"', cfg)

    def test_blocks_wait_unsupported(self):
        text = SESSION.replace('wait="pathname">/tmp/server.ready', 'wait="blocks">1')
        _, ledger = emit.convert(parse_text(text, "slm.xml"))
        self.assertIn("UNSUPPORTED", {r["status"] for r in ledger if r["rule"] == "waitfor.blocks"})

    def test_repair_restart_changed(self):
        text = SESSION.replace("</SLM:args>\n    <SLM:waitfor", '</SLM:args>\n    <SLM:repair backoff="2">restart</SLM:repair>\n    <SLM:waitfor', 1)
        cfg, ledger = emit.convert(parse_text(text, "slm.xml"))
        self.assertIn("wait_time = 2000", cfg)
        self.assertEqual(next(r for r in ledger if r["rule"] == "repair.restart" and r["component"] == "server")["status"], "CHANGED")

    def test_lint_prereq_restart(self):
        text = SESSION.replace("</SLM:args>\n    <SLM:waitfor", '</SLM:args>\n    <SLM:repair>none</SLM:repair>\n    <SLM:waitfor', 1)
        self.assertEqual(len(lint.warnings(parse_text(text))), 2)


class ObligationTests(unittest.TestCase):
    def test_session_restart(self):
        obs = obligations.derive(parse_text(SESSION), {"op": "restart", "target": "server"})
        kinds = {(o["kind"], o["subject"]) for o in obs}
        self.assertIn(("relaunched", "server"), kinds)
        self.assertIn(("term_before", "client"), kinds)
        self.assertIn(("relaunched", "client"), kinds)
        self.assertIn(("start_after", "client"), kinds)
        self.assertIn(("untouched", "control"), kinds)
        self.assertNotIn(("relaunched", "control"), kinds)

    def test_session_chain_propagates(self):
        chain = SESSION.replace("</SLM:system>", """  <SLM:component name="display">
    <SLM:command>/bin/sh</SLM:command>
    <SLM:depend state="session">client</SLM:depend>
  </SLM:component>
</SLM:system>""")
        obs = obligations.derive(parse_text(chain), {"op": "restart", "target": "server"})
        self.assertIn(("relaunched", "display"), {(o["kind"], o["subject"]) for o in obs})

    def test_obligations_independent_of_generated_config(self):
        # The mutation lives only in the generated config; obligations still demand relaunch.
        system = parse_text(SESSION)
        before = obligations.derive(system, {"op": "restart", "target": "server"})
        cfg, _ = emit.convert(system)
        cfg.replace("server:session", "server:stateless")
        self.assertEqual(before, obligations.derive(system, {"op": "restart", "target": "server"}))


if __name__ == "__main__":
    unittest.main()
