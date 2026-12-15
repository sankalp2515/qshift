"""One view model for the HTML report and Studio.

Everything the UI shows is computed here from the same inputs the CLI uses, so the
report, Studio and `verify --json` can never disagree.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from . import __version__, emit, lint, obligations as obl
from .slm import System

SCHEMA = 1
SIDES = ("slm", "plms")
SIDE_NAMES = {"slm": "SLM", "plms": "QPLMS"}
TEXT_FILES = ("events.tsv", "liveness.txt", "before.txt", "after.txt", "ctl.log", "slog2.txt")
CONFIG_FILES = {"slm": "config.xml", "plms": "config.cfg"}
MAX_FILE_CHARS = 60_000  # slog2 can be large; the report keeps the tail


def read_events(path: Path) -> list[dict]:
    """Parse events.tsv. Accepts 3 columns, or 4 with monotonic milliseconds."""
    events: list[dict] = []
    if not path.is_file():
        return events
    for number, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        parts = raw.rstrip("\r\n").split("\t")
        kind = parts[0].strip()
        if not kind:
            continue
        t = None
        if len(parts) >= 4 and parts[3].strip():
            try:
                t = float(parts[3])
            except ValueError:
                t = None
        if kind in {"RESTART", "KILL"}:
            events.append({"line": number, "kind": "MARKER", "op": kind.lower(), "component": None, "pid": None, "t": t})
        elif kind in {"START", "TERM"} and len(parts) >= 3:
            events.append({"line": number, "kind": kind, "op": None, "component": parts[1], "pid": parts[2], "t": t})
    return events


def read_liveness(path: Path) -> dict:
    out = {}
    if not path.is_file():
        return out
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = raw.split()
        if len(parts) == 3:
            out[parts[0]] = {"pid": parts[1], "alive": parts[2] == "alive"}
    return out


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def integrity(evidence_dir: Path, run: dict) -> dict:
    """Re-hash the captured files and compare with run.json's digests, when present."""
    recorded = run.get("files") or {}
    if not recorded:
        return {"recorded": False, "ok": None, "checked": 0, "mismatched": [], "missing": []}
    mismatched, missing = [], []
    for rel, digest in sorted(recorded.items()):
        path = evidence_dir / rel
        if not path.is_file():
            missing.append(rel)
        elif _sha256(path) != str(digest).lower():
            mismatched.append(rel)
    return {"recorded": True, "ok": not mismatched and not missing, "checked": len(recorded),
            "mismatched": mismatched, "missing": missing}


def recovery_ms(events: list[dict]) -> float | None:
    """Milliseconds from the operation marker to the last START after it (information only)."""
    marker = next((e for e in events if e["kind"] == "MARKER"), None)
    if marker is None or marker["t"] is None:
        return None
    after = [e["t"] for e in events[events.index(marker) + 1:] if e["kind"] == "START" and e["t"] is not None]
    return round(max(after) - marker["t"], 1) if after else None


def _trace(evidence_dir: Path, side: str) -> dict | None:
    base = evidence_dir / side
    if not base.is_dir():
        return None
    files, truncated = {}, []
    for name in (CONFIG_FILES[side], *TEXT_FILES):
        path = base / name
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            if len(text) > MAX_FILE_CHARS:
                text = text[-MAX_FILE_CHARS:]
                truncated.append(name)
            files[name] = text
    events = read_events(base / "events.tsv")
    return {"side": side, "name": SIDE_NAMES[side], "events": events,
            "timed": bool(events) and all(e["t"] is not None for e in events),
            "recovery_ms": recovery_ms(events),
            "liveness": read_liveness(base / "liveness.txt"), "files": files, "truncated": truncated}


_FAIL_PHRASE = {
    "started_before": "{subject} did not start before {other}",
    "term_before": "{subject} was not stopped before {other}",
    "relaunched": "{subject} did not come back with a new process",
    "start_after": "{subject} did not start again after {other} was back",
    "untouched": "{subject} was disturbed although it should keep its process",
}


def headline(obligations: list[dict], verdict: dict | None, operation: dict) -> dict:
    """The verdict in one plain sentence, built only from obligation results."""
    op = f"{operation.get('op', 'restart')}({operation.get('target', 'server')})"
    eq = None if verdict is None else verdict.get("equivalent")
    if eq is None:
        missing = [SIDE_NAMES[s] for s in SIDES if not (verdict or {}).get(s)] if verdict else ["SLM", "QPLMS"]
        return {"state": "unverified", "title": "Unverified",
                "sentence": "No trace was captured on a QNX target"
                            + (f" for {' and '.join(missing)}" if missing else "")
                            + ", so QShift gives no verdict. Conversion alone proves nothing about recovery.",
                "failing": []}
    if eq:
        return {"state": "equivalent", "title": "Equivalent",
                "sentence": f"After {op}, QPLMS recovered exactly as SLM did: all {len(obligations)} checks "
                            "derived from the SLM config pass under both supervisors.",
                "failing": []}
    by_id = {o["id"]: o for o in obligations}
    failing = []
    for side in SIDES:
        for oid, status in sorted((verdict.get(side) or {}).items()):
            if status != "PASS" and oid in by_id:
                failing.append({"id": oid, "side": side})
    plms_fail = [f for f in failing if f["side"] == "plms"]
    slm_fail = [f for f in failing if f["side"] == "slm"]
    phrases = []
    for f in plms_fail or failing:
        o = by_id[f["id"]]
        phrase = _FAIL_PHRASE.get(o["kind"], "{subject} failed " + o["kind"]).format(
            subject=o.get("subject"), other=o.get("other"))
        if phrase not in phrases:
            phrases.append(phrase)
    who = "QPLMS" if plms_fail and not slm_fail else ("SLM" if slm_fail and not plms_fail else "both supervisors")
    body = "; ".join(phrases)
    sentence = f"After {op}, under {who}: {body}."
    if who == "QPLMS":
        sentence += " SLM met every check, so the migration changed recovery behaviour."
    elif who == "SLM":
        sentence += " The SLM baseline itself fails, so check the fixture before trusting the comparison."
    return {"state": "not_equivalent", "title": "Not equivalent", "sentence": sentence, "failing": failing}


def _body(cfg: str | None) -> str:
    """Config text without comment lines or blank lines, for edit detection."""
    return "\n".join(l.rstrip() for l in (cfg or "").replace("\r\n", "\n").split("\n")
                     if l.strip() and not l.lstrip().startswith("//"))


def build(system: System, *, slm_text: str, source_name: str, verdict: dict | None = None,
          evidence_dir: Path | None = None, operation: dict | None = None, plms_text: str | None = None,
          mode: str = "report") -> dict:
    operation = operation or {"op": "restart", "target": "server"}
    generated_cfg, ledger = emit.convert(system)
    obligations = obl.derive(system, operation)
    run, traces, check, provenance = {}, {}, None, None
    if evidence_dir is not None:
        evidence_dir = Path(evidence_dir)
        run_path = evidence_dir / "run.json"
        if run_path.is_file():
            run = json.loads(run_path.read_text(encoding="utf-8"))
            operation = run.get("operation") or operation
        for side in SIDES:
            traces[side] = _trace(evidence_dir, side)
        check = integrity(evidence_dir, run)
        agent_path = evidence_dir / "agent.json"
        if agent_path.is_file():  # config proposed by an AI agent through `qshift mcp`
            provenance = json.loads(agent_path.read_text(encoding="utf-8"))
        if plms_text is None and traces.get("plms") and CONFIG_FILES["plms"] in traces["plms"]["files"]:
            plms_text = traces["plms"]["files"][CONFIG_FILES["plms"]]
    counts = emit.summary(ledger)
    return {
        "schema": SCHEMA,
        "mode": mode,
        "version": __version__,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {"name": source_name, "slm": slm_text, "plms": plms_text if plms_text is not None else generated_cfg,
                   "plms_generated": generated_cfg,
                   "plms_edited": plms_text is not None and _body(plms_text) != _body(generated_cfg)},
        "components": list(system.components),
        "ledger": ledger,
        "counts": counts,
        "lint": lint.warnings(system),
        "operation": operation,
        "obligations": obligations,
        "verdict": verdict,
        "headline": headline(obligations, verdict, operation),
        "run": run or None,
        "traces": traces or None,
        "integrity": check,
        "evidence": str(evidence_dir) if evidence_dir is not None else None,
        "provenance": provenance,
    }


def to_json(model: dict) -> str:
    """JSON safe to embed inside <script type="application/json">."""
    text = json.dumps(model, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026") \
               .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
