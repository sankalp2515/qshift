import json
import subprocess
import sys
from pathlib import Path

import pytest

from qshift import emit, slm, target, verdict


@pytest.mark.parametrize(("example", "changed"), [
    ("session-client", '"server:stateless"'),
    ("pathname-chain", '"driver:stateless"'),
    ("repair-backoff", 'repair = "NONE"'),
])
def test_example_mutation_accepts_absolute_and_relative_paths(tmp_path, example, changed):
    shell = "sh"
    if sys.platform == "win32":
        git_exec = subprocess.check_output(["git", "--exec-path"], text=True).strip()
        shell = str(Path(git_exec).parents[2] / "bin" / "bash.exe")

    source = Path(__file__).resolve().parents[1] / "examples" / example
    config, _ = emit.convert(slm.parse(source / "slm.xml"))
    path = tmp_path / "test config.cfg"
    posix_dir = subprocess.check_output([shell, "-c", "pwd -P"], text=True, cwd=tmp_path).strip()
    arguments = [path.name, f"{posix_dir}/{path.name}"]
    if sys.platform == "win32":
        arguments.extend((path.as_posix(), str(path)))

    for argument in arguments:
        path.write_text(config, encoding="utf-8", newline="\n")
        subprocess.run([shell, (source / "mutate.sh").as_posix(), argument], cwd=tmp_path, check=True)
        mutated = path.read_text(encoding="utf-8")
        assert mutated != config
        assert changed in mutated


def test_run_streams_mocked_ssh_and_writes_manifest(monkeypatch, tmp_path):
    monkeypatch.setenv("SSH_EXTRA", "-o Ciphers=aes128-ctr")
    monkeypatch.setattr(target.shutil, "which", lambda _: None)
    sdp = tmp_path / "sdp"
    for package, version in (
        ("com.qnx.qnx800", "8.0.0.00141T202311271501L"),
        ("com.qnx.qnx800.target.qplms", "2.0.1.00009T202602121736L"),
    ):
        descriptor = sdp / ".packages" / "metadata" / package / version / "AssetDescriptor.json"
        descriptor.parent.mkdir(parents=True)
        descriptor.write_text("{}")
    monkeypatch.setenv("QNX_SDP", str(sdp))

    guest_stages = [
        f"{side}.{stage}"
        for side in ("slm", "plms")
        for stage in ("start", "ready", "op", "collect", "stop")
    ]
    seen = []
    transports = []
    ack = tmp_path / "ack"
    popen = subprocess.Popen

    def ssh(args, **kwargs):
        transports.append(args)
        assert args[-2:] == ["restart", "server"]
        code = (
            "from pathlib import Path\n"
            "from time import sleep\n"
            f"ack = Path({str(ack)!r})\n"
            'print("@@QSHIFT stage slm.start detail slm.start", flush=True)\n'
            "for _ in range(300):\n"
            "    if ack.exists(): break\n"
            "    sleep(0.01)\n"
            "else: raise SystemExit('callback was not called while SSH was active')\n"
            f"for stage in {guest_stages[1:]!r}:\n"
            '    print(f"@@QSHIFT stage {stage} detail {stage}", flush=True)\n'
        )
        return popen([sys.executable, "-c", code], **kwargs)

    def invoke(args, action, timeout, cwd=None):
        transports.append(args)
        if action.startswith("download"):
            remote = args[-2].rsplit("/", 1)[-1]
            captured = cwd / remote
            captured.mkdir()
            (captured / "guest.txt").write_text(
                "uname=QNX 8.0\n" + "".join(f"{tool}=/system/bin/{tool}\n" for tool in target._TOOLS)
            )
            for side in ("slm", "plms"):
                directory = captured / side
                directory.mkdir()
                for filename in target._REQUIRED:
                    (directory / filename).write_text("captured")
        elif action.startswith("upload"):
            assert "qts" not in args
            assert (cwd / "slm" / "config.xml").read_bytes() == b"<test/>\n"

    def progress(stage, detail):
        seen.append(stage)
        if stage in guest_stages:
            assert detail == f"detail {stage}"
        if stage == "slm.start":
            ack.touch()

    monkeypatch.setattr(target, "_invoke", invoke)
    monkeypatch.setattr(target.subprocess, "Popen", ssh)
    result = target.run(tmp_path / "capture", "<test/>\r\n", "cfg", guest="test", progress=progress)
    assert seen == ["connect", "upload", *guest_stages, "download", "done"]
    assert all(args[1:7] == ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "Ciphers=aes128-ctr"]
               for args in transports)
    manifest = json.loads((result / "run.json").read_text(encoding="utf-8"))
    assert manifest["host"] == {
        "sdp_path": str(sdp), "qconfig": "8.0.0", "packages": {"qplms": "2.0.1.00009"},
    }
    assert len(manifest["files"]) == 12
    assert manifest["slog2_probe_events"] is True
    assert verdict.verify_digests(result) == []


def test_silent_ssh_is_killed_at_deadline(monkeypatch):
    popen = subprocess.Popen
    children = []

    def ssh(args, **kwargs):
        process = popen([sys.executable, "-c", "from time import sleep; sleep(30)"], **kwargs)
        children.append(process)
        return process

    monkeypatch.setattr(target.subprocess, "Popen", ssh)
    with pytest.raises(RuntimeError, match="test fixture timed out"):
        target._stream_fixture(["ssh"], "test fixture", 0.1, None)
    assert children[0].poll() is not None
