"""Deploy the restart fixture to a QNX guest and retrieve its evidence."""

import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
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
    if result.returncode:
        output = result.stderr.strip() or result.stdout.strip()
        if action == "connect" or (args[0] == "ssh" and result.returncode == 255):
            message = "guest unreachable: try --replay"
        else:
            message = f"{action} failed (exit {result.returncode})"
        raise RuntimeError(f"{message}: {output}" if output else message)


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
        key=None, op="restart"):
    """Run the scenario and return the populated evidence directory as a Path."""
    if op != "restart":
        raise ValueError(f"unsupported guest operation {op!r}; expected 'restart'")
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
    if key is not None:
        options += ["-i", str(Path(key).expanduser().resolve())]
    ssh = ["ssh", *options, "-p", str(port), guest]
    scp = ["scp", *options, "-P", str(port)]

    for name, filename, config in (
        ("slm", "config.xml", slm_xml_text), ("plms", "config.cfg", plms_cfg_text),
    ):
        destination = evidence_dir / name
        destination.mkdir()
        (destination / filename).write_text(
            config.replace("\r\n", "\n"), encoding="utf-8", newline="\n",
        )

    with TemporaryDirectory(prefix="qshift-") as staging:
        stage = Path(staging)
        for filename in ("guest-run.sh", "probe.sh"):
            # The QNX interpreter requires Unix line endings on Windows checkouts.
            script = (_FIXTURE / filename).read_bytes().replace(b"\r\n", b"\n")
            (stage / filename).write_bytes(script)
        for name in ("slm", "plms"):
            shutil.copytree(evidence_dir / name, stage / name)

        _invoke([*ssh, "true"], "connect", 20)
        _invoke([*ssh, "mkdir", "-m", "700", remote], "create guest work directory", 20)
        _invoke(
            [*scp, "-r", "guest-run.sh", "probe.sh", "slm", "plms", f"{guest}:{remote}/"],
            "upload fixture and configs", 60, cwd=stage,
        )
        _invoke([*ssh, "/bin/sh", f"{remote}/guest-run.sh", remote, op],
                f"run QNX fixture in {remote}", 180)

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
                    shutil.copyfile(artifact, evidence_dir / name / filename)

    manifest = {
        "run_id": evidence_dir.name,
        "created": created,
        "guest": guest_info,
        "operation": {"op": op, "target": "server"},
        "replay": False,
    }
    (evidence_dir / "run.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n",
    )
    return evidence_dir
