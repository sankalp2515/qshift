import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from qshift import cli, target

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "session-client" / "slm.xml"


class UnreachableGuestTest(unittest.TestCase):
    def test_unreachable_guest_is_unverified_with_replay_hint(self):
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(target, "run", side_effect=RuntimeError("guest unreachable: try --replay")), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = cli.main(["--no-color", "verify", str(EXAMPLE), "--guest", "root@qnx-test",
                             "--evidence", tmp])
        self.assertEqual(code, 3)
        text = err.getvalue()
        self.assertIn("guest unreachable", text)
        self.assertIn("UNVERIFIED", text)
        self.assertIn("--replay", text)
        self.assertNotIn("Traceback", text)


class LiveTargetTest(unittest.TestCase):
    def test_verify_forwards_non_default_target_to_guest_runner(self):
        chain = EXAMPLE.parent.parent / "pathname-chain" / "slm.xml"
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(target, "run", side_effect=RuntimeError("stop before capture")) as run, \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            code = cli.main(["--no-color", "verify", str(chain), "--guest", "root@qnx-test",
                             "--target", "driver", "--evidence", tmp])

        self.assertEqual(code, 3)
        run.assert_called_once()
        self.assertEqual(run.call_args.kwargs.get("target"), "driver")


if __name__ == "__main__":
    unittest.main()


class MissingPlmsConfigTest(unittest.TestCase):
    def test_missing_plms_file_is_a_clear_error(self):
        import contextlib
        import io
        from qshift import cli
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = cli.main(["--no-color", "verify", str(EXAMPLE), "--plms", "no-such-file.cfg",
                           "--replay", "unused"])
        self.assertEqual(rc, 1)
        self.assertIn("QPLMS config not found", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())


class PlmsBomTest(unittest.TestCase):
    def test_bom_is_stripped_from_plms_config(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "x.cfg"
            cfg.write_bytes(b"\xef\xbb\xbfcomponent \"server\" {\n}\n")
            seen = {}

            def fake_run(evidence, slm, plms, **kw):
                seen["plms"] = plms
                raise RuntimeError("stop here")

            with mock.patch("qshift.target.run", fake_run), contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                cli.main(["--no-color", "verify", str(EXAMPLE), "--plms", str(cfg), "--guest", "h", "--evidence", tmp])
        self.assertTrue(seen["plms"].startswith("component"))
