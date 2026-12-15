"""Deploy the restart fixture to a QNX guest and retrieve its evidence."""

import hashlib
import json
import os
import re
import shutil
import subprocess
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryDirectory, TemporaryFile
from threading import Thread
from time import monotonic
from uuid import uuid4


_FIXTURE = Path(__file__).resolve().parent.parent / "fixture"
_TOOLS = ("slm", "slmctl", "plms", "plmsctrl")
_REQUIRED = ("events.tsv", "liveness.txt", "before.txt", "after.txt", "ctl.log")


def _invoke(args, action, timeout, cwd=None):
    try:
        result = subprocess.run(
            args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(f"{args[0]} is required on the host: try --replay") from exc
    except subprocess.TimeoutExpired as exc:
        message = "guest unreachable: try --replay" if action == "connect" else f"{action} timed out"
        raise RuntimeError(message) from exc
    _check_status(args, action, result.returncode, result.stderr, result.stdout)


def _check_status(args, action, status, stderr, stdout):
    if status:
        output = stderr.strip() or stdout.strip()
        if action == "connect" or (args[0] == "ssh" and status == 255):
            message = "guest unreachable: try --replay"
        else:
            message = f"{action} failed (exit {status})"
        raise RuntimeError(f"{message}: {output}" if output else message)


def _stream_fixture(args, action, timeout, progress):
    # A silent guest still has a deadline. Read stdout on a worker so the
    # caller can enforce it and invoke callbacks on its own thread.
    lines = Queue()
    with TemporaryFile() as stderr:
        try:
            proc = subprocess.Popen(
                args, stdout=subprocess.PIPE, stderr=stderr, text=True,
                encoding="utf-8", errors="replace",
            )
        except FileNotFoundError as exc:
            raise RuntimeError("ssh is required on the host: try --replay") from exc

        def read_lines():
            try:
                for line in proc.stdout:
                    lines.put(line)
            finally:
                lines.put(None)

        reader = Thread(target=read_lines, daemon=True)
        deadline = monotonic() + timeout
        reader.start()
        output = deque(maxlen=50)
        try:
            while True:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise Empty
                line = lines.get(timeout=remaining)
                if line is None:
                    break
                match = re.fullmatch(r"@@QSHIFT stage (\S+)(?: (.*))?", line.rstrip("\r\n"))
                if match:
                    if progress is not None:
                        progress(match[1], match[2] or "")
                else:
                    output.append(line)
            status = proc.wait(timeout=max(0, deadline - monotonic()))
        except (Empty, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f"{action} timed out") from exc
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            reader.join()
            proc.stdout.close()
        stderr.seek(0)
        _check_status(args, action, status, stderr.read().decode("utf-8", "replace"), "".join(output))


def _host_facts(sdp):
    location = sdp or os.environ.get("QNX_SDP")
    if not location and os.environ.get("QNX_TARGET"):
        location = Path(os.environ["QNX_TARGET"]).parent.parent
    root = Path(location).expanduser().resolve() if location else None
    version = None
    packages = {}
    if root is not None:
        metadata = root / ".packages" / "metadata"
        for name, pattern in {
            "sdp": "com.qnx.qnx[0-9][0-9][0-9]",
            "qplms": "com.qnx.qnx*.target.qplms",
            "qplms.utils": "com.qnx.qnx*.target.qplms.utils",
            "slm": "com.qnx.qnx*.target.base.slm",
        }.items():
            versions = []
            for descriptor in metadata.glob(f"{pattern}/*/AssetDescriptor.json"):
                match = re.match(r"\d+(?:\.\d+)+", descriptor.parent.name)
                if match:
                    versions.append(match[0])
            if versions:
                installed = max(versions, key=lambda value: tuple(map(int, value.split("."))))
                if name == "sdp":
                    version = ".".join(installed.split(".")[:3])
                else:
                    packages[name] = installed
    return {"sdp_path": str(root) if root else None, "qconfig": version, "packages": packages}


def _read_guest(path):
    facts = {}
    for row in path.read_text(encoding="utf-8").splitlines():
        name, separator, value = row.partition("=")
        if separator:
            facts[name] = value
    missing = [name for name in ("uname", *_TOOLS) if not facts.get(name)]
    if missing:
        raise RuntimeError(f"guest metadata is missing {', '.join(missing)}")
    return {
        "uname": facts["uname"],
        "sdp": facts.get("sdp") or None,
        "tools": {name: facts[name] for name in _TOOLS},
    }


def run(evidence_dir, slm_xml_text, plms_cfg_text, guest="user@host", port=2222,
        key=None, op="restart", progress=None, sdp=None, target="server"):
    """Run the scenario and return the populated evidence directory as a Path."""
    if op not in {"restart", "kill"}:
        raise ValueError(f"unsupported guest operation {op!r}; expected 'restart' or 'kill'")
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", target):
        raise ValueError("target must be a plain component name")
    if not re.fullmatch(r"(?:[A-Za-z0-9_][A-Za-z0-9_.-]*@)?[A-Za-z0-9_][A-Za-z0-9_.-]*", guest):
        raise ValueError("guest must be an SSH host alias or user@host")
    if not 1 <= int(port) <= 65535:
        raise ValueError("SSH port must be between 1 and 65535")

    evidence_dir = Path(evidence_dir).resolve()
    evidence_dir.mkdir(parents=True, exist_ok=True)
    for name in ("slm", "plms", "run.json"):
        if (evidence_dir / name).exists():
            raise FileExistsError(f"evidence already exists at {evidence_dir / name}")
    created = datetime.now(timezone.utc).isoformat()
    remote = f"/tmp/qshift-{uuid4().hex}"
    options = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
    options += os.environ.get("SSH_EXTRA", "").split()
    if key is not None:
        options += ["-i", str(Path(key).expanduser().resolve())]
    ssh = ["ssh", *options, "-p", str(port), guest]
    scp = ["scp", *options, "-P", str(port)]

    def report(stage, detail):
        if progress is not None:
            progress(stage, detail)

    with TemporaryDirectory(prefix="qshift-") as staging:
        stage = Path(staging)
        for filename in ("guest-run.sh", "probe.sh"):
            # The QNX interpreter requires Unix line endings on Windows checkouts.
            script = (_FIXTURE / filename).read_bytes().replace(b"\r\n", b"\n")
            (stage / filename).write_bytes(script)
        for name, filename, config in (
            ("slm", "config.xml", slm_xml_text), ("plms", "config.cfg", plms_cfg_text),
        ):
            destination = stage / name
            destination.mkdir()
            (destination / filename).write_text(
                config.replace("\r\n", "\n"), encoding="utf-8", newline="\n",
            )

        fixture_files = ["guest-run.sh", "probe.sh"]
        compiler = shutil.which("qcc")
        if compiler:
            shutil.copyfile(_FIXTURE / "qts.c", stage / "qts.c")
            _invoke(
                [compiler, "-Vgcc_ntox86_64", "-o", "qts", "qts.c", "-l", "slog2"],
                "build QNX probe logging helper", 60, cwd=stage,
            )
            fixture_files.append("qts")
        report("connect", f"Connecting to {guest}")
        _invoke([*ssh, "true"], "connect", 20)
        _invoke([*ssh, "mkdir", "-m", "700", remote], "create guest work directory", 20)
        report("upload", "Uploading fixture and configs")
        _invoke(
            [*scp, "-r", *fixture_files, "slm", "plms", f"{guest}:{remote}/"],
            "upload fixture and configs", 60, cwd=stage,
        )
        _stream_fixture([*ssh, "/bin/sh", f"{remote}/guest-run.sh", remote, op, target],
                        f"run QNX fixture in {remote}", 180, progress)

        report("download", "Downloading guest evidence")
        download = stage / "download"
        download.mkdir()
        _invoke([*scp, "-r", f"{guest}:{remote}", "."],
                f"download guest evidence from {remote}", 90, cwd=download)
        results = download / remote.rsplit("/", 1)[1]
        metadata = results / "guest.txt"
        if not metadata.is_file():
            raise RuntimeError(f"guest did not provide guest.txt in {remote}")
        guest_info = _read_guest(metadata)
        for name in ("slm", "plms"):
            for filename in _REQUIRED:
                if not (results / name / filename).is_file():
                    raise RuntimeError(f"guest did not provide {name}/{filename} in {remote}")
        for name in ("slm", "plms"):
            for filename in (*_REQUIRED, "slog2.txt"):
                artifact = results / name / filename
                if artifact.is_file():
                    shutil.copyfile(artifact, stage / name / filename)
        for name in ("slm", "plms"):
            shutil.copytree(stage / name, evidence_dir / name)

    manifest = {
        "run_id": evidence_dir.name,
        "created": created,
        "guest": guest_info,
        "host": _host_facts(sdp),
        "files": {
            artifact.relative_to(evidence_dir).as_posix(): hashlib.sha256(artifact.read_bytes()).hexdigest()
            for name in ("slm", "plms") for artifact in (evidence_dir / name).iterdir()
        },
        "operation": {"op": op, "target": target},
        "slog2_probe_events": True,
        "replay": False,
    }
    (evidence_dir / "run.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n",
    )
    report("done", "Evidence saved")
    return evidence_dir
