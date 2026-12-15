"""QShift as an MCP server: AI agents may propose, only a run on QNX may accept.

Speaks the Model Context Protocol over stdio (newline-delimited JSON-RPC 2.0), standard
library only. An agent (Claude Code, Codex, any MCP client) can convert an SLM config,
read the recovery checks, ask why a run failed, and submit a repaired QPLMS config for
verification on the QNX 8.0 guest.

Guardrails, enforced here rather than promised in a prompt:
  * No tool lets the agent state or override a verdict. "Equivalent" comes only from
    verdict.evaluate() over traces collected on the guest (or a recorded bundle).
  * The guest, key and evidence folder are fixed when the server starts. The agent can't
    point the harness at another host or write outside the evidence folder.
  * Every verify call must carry a rationale. It is stored next to the evidence in
    agent.json, so the report shows who proposed the config and why.
  * Diagnoses cite the SLM line and the QNX documentation rule they rest on (rules.json).
"""

from __future__ import annotations

import contextlib
import json
import re
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

from . import __version__, emit, lint, model as model_mod, obligations as obl, report
from .slm import SlmError, System, parse_text

PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
MAX_TEXT = 200_000
RUN_ID_RE = re.compile(r"^[A-Za-z0-9_.~-]{1,120}$")

_COMPONENT = re.compile(r'(?ms)^component\s+"(?P<name>[^"]+)"\s*\{(?P<body>.*?)^\}')
_DEPEND = re.compile(r'depend\s*=\s*\[(?P<items>[^\]]*)\]')
_RECOVERY = re.compile(r'(?s)task\s+"recovery"\s*\{(?P<body>.*?)\}')
_KV = re.compile(r'(?m)^\s*(?P<key>[a-z_]+)\s*=\s*(?P<value>.+?)\s*$')

INSTRUCTIONS = (
    "QShift migrates QNX SLM startup configs to QPLMS (the QNX process launcher) and proves on a "
    "real QNX 8.0 target that recovery behaves the same. Workflow: qshift_convert the SLM XML; "
    "if a QPLMS config fails, call qshift_diagnose to see which checks fail and which config line "
    "disagrees with the SLM original; edit only what the diagnosis points to; then call "
    "qshift_verify with a one-sentence rationale. Only qshift_verify's verdict, computed from "
    "traces captured on QNX, decides equivalence: never claim a fix works before it returns "
    "equivalent=true."
)


class ToolError(Exception):
    """A tool failed in a way the agent should read and act on (isError result)."""


# ------------------------------------------------------------------ analysis ---

def parse_config(cfg: str) -> dict[str, dict]:
    """Small reader for the QPLMS subset QShift emits: depends and recovery per component."""
    out: dict[str, dict] = {}
    for m in _COMPONENT.finditer(cfg):
        body, start_line = m.group("body"), cfg[:m.start()].count("\n") + 1
        depends = {}
        dm = _DEPEND.search(body)
        if dm:
            for item in re.findall(r'"([^"]+)"', dm.group("items")):
                name, _, state = item.partition(":")
                depends[name] = state or "unspecified"
        recovery = {}
        rm = _RECOVERY.search(body)
        if rm:
            recovery = {k.group("key"): k.group("value").strip('"') for k in _KV.finditer(rm.group("body"))}
        dep_line = None
        if dm:
            dep_line = start_line + body[:dm.start()].count("\n")
        out[m.group("name")] = {"line": start_line, "depend_line": dep_line, "depends": depends, "recovery": recovery}
    return out


def config_differences(system: System, cfg: str) -> list[dict]:
    """Where a QPLMS config departs from what the SLM config means (dependencies and recovery)."""
    generated = parse_config(emit.convert(system)[0])
    given = parse_config(cfg)
    rules = emit.RULES
    diffs = []
    for name, comp in system.components.items():
        if name not in given:
            diffs.append({"component": name, "field": "component", "slm_line": comp.line, "expected": "present",
                          "found": "missing", "why": "The SLM config defines this component; the QPLMS config doesn't."})
            continue
        for dep in comp.depends:
            want = generated[name]["depends"].get(dep.name)
            got = given[name]["depends"].get(dep.name)
            if got != want:
                meta = rules["rules"]["depend.explicit"]
                diffs.append({"component": name, "field": f"depend {dep.name}", "slm_line": dep.line,
                              "plms_line": given[name]["depend_line"] or given[name]["line"],
                              "expected": f'"{dep.name}:{want}"', "found": f'"{dep.name}:{got}"' if got else "absent",
                              "why": (f"SLM line {dep.line} declares a {dep.state} dependency of {name} on {dep.name}. "
                                      + ("A session dependency makes the supervisor stop and restart the dependent "
                                         "when its prerequisite restarts; a stateless one leaves it running."
                                         if "session" in (want or "") else "")),
                              "docs": [rules["docs"][d] for d in meta.get("docs", [])]})
        for extra in sorted(set(given[name]["depends"]) - {d.name for d in comp.depends}):
            diffs.append({"component": name, "field": f"depend {extra}", "slm_line": comp.line,
                          "expected": "absent", "found": f'"{extra}:{given[name]["depends"][extra]}"',
                          "why": "The SLM config has no such dependency."})
        for key, want in generated[name]["recovery"].items():
            got = given[name]["recovery"].get(key)
            if got != want:
                diffs.append({"component": name, "field": f"recovery {key}", "slm_line": comp.line,
                              "expected": want, "found": got if got is not None else "absent",
                              "why": "Recovery settings were generated from the SLM restart options; a change "
                                     "alters what QPLMS does after a failure."})
    for extra in sorted(set(given) - set(system.components)):
        diffs.append({"component": extra, "field": "component", "expected": "absent", "found": "present",
                      "why": "The QPLMS config has a component the SLM config doesn't."})
    return diffs


def _failing(m: dict) -> list[dict]:
    v = m.get("verdict") or {}
    details = v.get("details") or {}
    by_id = {o["id"]: o for o in m["obligations"]}
    out = []
    for side in ("slm", "plms"):
        for oid, status in sorted((v.get(side) or {}).items()):
            if status != "PASS" and oid in by_id:
                o = by_id[oid]
                out.append({"id": oid, "supervisor": "SLM" if side == "slm" else "QPLMS", "check": o["text"],
                            "kind": o["kind"], "subject": o["subject"], "other": o.get("other"),
                            "slm_line": o["from_slm_line"],
                            "observed": (details.get(side) or {}).get(oid, {}).get("observed", status),
                            "trace_lines": (details.get(side) or {}).get(oid, {}).get("events", [])})
    return out


def diagnose(m: dict, system: System, cfg: str) -> dict:
    failing = _failing(m)
    diffs = config_differences(system, cfg)
    subjects = {f["subject"] for f in failing} | {f["other"] for f in failing if f.get("other")}
    linked = [d for d in diffs if d["component"] in subjects]
    return {
        "verdict": m["headline"]["title"].lower(),
        "equivalent": (m.get("verdict") or {}).get("equivalent"),
        "sentence": m["headline"]["sentence"],
        "failing_checks": failing,
        "config_differences": linked or diffs,
        "hint": ("Each failing check names a component; the config_differences entry for that component shows "
                 "the line that disagrees with the SLM original. Fix that line, keep everything else, and verify.")
        if failing else "All checks pass; nothing to repair.",
    }


# --------------------------------------------------------------------- server ---

class QShiftTools:
    def __init__(self, evidence_root: Path, guest: str | None, key: str | None, ssh_port: int = 2222,
                 client: str = "MCP client"):
        self.evidence_root = Path(evidence_root)
        self.guest, self.key, self.ssh_port = guest, key, ssh_port
        self.client = client
        self.busy = threading.Lock()

    # -- helpers
    @staticmethod
    def _text(args: dict, key: str, required=True) -> str | None:
        value = args.get(key)
        if value is None and not required:
            return None
        if not isinstance(value, str) or not value.strip():
            raise ToolError(f"'{key}' must be a non-empty string")
        if len(value) > MAX_TEXT:
            raise ToolError(f"'{key}' is too large")
        return value.lstrip("﻿")

    @staticmethod
    def _system(slm: str, name: str = "slm.xml") -> System:
        try:
            return parse_text(slm, name)
        except SlmError as exc:
            raise ToolError(f"SLM config rejected: {exc}") from exc

    @staticmethod
    def _operation(args: dict, system: System) -> dict:
        op = args.get("operation") or "restart"
        target = args.get("target") or ("server" if "server" in system.components else next(iter(system.components)))
        if op not in {"restart", "kill"}:
            raise ToolError("operation must be 'restart' or 'kill'")
        if target not in system.components:
            raise ToolError(f"unknown component {target!r}; components: {', '.join(system.components)}")
        return {"op": op, "target": target}

    def _bundle(self, run_id: str) -> Path:
        if not RUN_ID_RE.match(run_id or ""):
            raise ToolError("run_id is malformed")
        from .studio import Runs
        try:
            return Runs(self.evidence_root).find(run_id)
        except KeyError as exc:
            raise ToolError(f"no run {run_id!r}; call qshift_runs to list them") from exc

    # -- tools
    def convert(self, args: dict) -> dict:
        name = args.get("name") or "slm.xml"
        system = self._system(self._text(args, "slm"), str(name)[:80])
        cfg, ledger = emit.convert(system)
        return {"plms_config": cfg, "counts": emit.summary(ledger),
                "ledger": [{k: row[k] for k in ("status", "component", "slm_line", "plms_line", "slm", "plms", "why", "docs")}
                           for row in ledger],
                "notes": [w["text"] for w in lint.warnings(system)]}

    def obligations(self, args: dict) -> dict:
        system = self._system(self._text(args, "slm"))
        operation = self._operation(args, system)
        return {"operation": operation,
                "checks": [{"id": o["id"], "check": o["text"], "kind": o["kind"], "subject": o["subject"],
                            "other": o.get("other"), "slm_line": o["from_slm_line"]}
                           for o in obl.derive(system, operation)]}

    def diagnose(self, args: dict) -> dict:
        from . import verdict as verdict_mod
        if args.get("run_id"):
            d = self._bundle(args["run_id"])
            slm = (d / "slm" / "config.xml").read_text(encoding="utf-8")
            cfg = (d / "plms" / "config.cfg").read_text(encoding="utf-8")
            system = self._system(slm)
            run = json.loads((d / "run.json").read_text(encoding="utf-8"))
            operation = run.get("operation") or {"op": "restart", "target": "server"}
            result = verdict_mod.evaluate(obl.derive(system, operation), d)
            m = model_mod.build(system, slm_text=slm, source_name="slm.xml", verdict=result, evidence_dir=d,
                                operation=operation, plms_text=cfg)
            out = diagnose(m, system, cfg)
            out["run_id"] = args["run_id"]
            return out
        system = self._system(self._text(args, "slm"))
        cfg = self._text(args, "plms_config")
        diffs = config_differences(system, cfg)
        return {"verdict": "not run", "equivalent": None,
                "sentence": "Static comparison only. Nothing has run on QNX, so this is not a verdict.",
                "config_differences": diffs,
                "hint": "Fix the listed differences you did not intend, then call qshift_verify."}

    def runs(self, args: dict) -> dict:
        from .studio import Runs
        limit = max(1, min(int(args.get("limit") or 10), 50))
        rows = Runs(self.evidence_root).list()[:limit]
        return {"runs": [{k: r.get(k) for k in ("id", "created", "label", "equivalent", "failing", "target", "synthetic")}
                         for r in rows]}

    def verify(self, args: dict, progress=None) -> dict:
        from . import target, verdict as verdict_mod
        slm = self._text(args, "slm")
        cfg = self._text(args, "plms_config")
        rationale = self._text(args, "rationale")[:500]
        system = self._system(slm)
        operation = self._operation(args, system)
        if not self.guest:
            raise ToolError("This server was started without --guest, so it can't run on QNX. "
                            "Use qshift_diagnose for a static comparison.")
        if not self.busy.acquire(blocking=False):
            raise ToolError("Another verify run is using the guest. Try again when it finishes.")
        try:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            evidence = self.evidence_root / "agent" / stamp
            n = 1
            while evidence.exists():  # two calls in one second must not share a bundle
                n += 1
                evidence = self.evidence_root / "agent" / f"{stamp}-{n}"
            kwargs = {}
            import inspect
            if progress and "progress" in inspect.signature(target.run).parameters:
                kwargs["progress"] = progress
            try:
                with contextlib.redirect_stdout(sys.stderr):  # stdout carries JSON-RPC only
                    target.run(evidence, slm, cfg, guest=self.guest, port=self.ssh_port, key=self.key,
                               op=operation["op"], **kwargs)
            except (RuntimeError, ValueError, OSError) as exc:
                if evidence.is_dir() and not (evidence / "run.json").exists():
                    import shutil
                    shutil.rmtree(evidence, ignore_errors=True)
                raise ToolError(f"The run on QNX did not complete, so there is no verdict: {exc}") from exc
            provenance = {"author": "agent", "via": "MCP", "client": self.client, "rationale": rationale,
                          "submitted": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            (evidence / "agent.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
            (evidence / "studio.json").write_text(json.dumps({"source": args.get("name") or "slm.xml",
                                                              "label": f"Agent: {rationale[:80]}"}, indent=2),
                                                  encoding="utf-8")
            result = verdict_mod.evaluate(obl.derive(system, operation), evidence)
            (evidence / "verdict.json").write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
            m = model_mod.build(system, slm_text=slm, source_name=args.get("name") or "slm.xml", verdict=result,
                                evidence_dir=evidence, operation=operation, plms_text=cfg)
            with contextlib.suppress(report.UiMissing):
                report.write(evidence / "report.html", m)
            from .studio import Runs
            out = diagnose(m, system, cfg)
            out.update({"run_id": Runs.run_id(evidence.resolve()), "evidence": str(evidence),
                        "report": str(evidence / "report.html"),
                        "target": ((m.get("run") or {}).get("guest") or {}).get("uname")})
            return out
        finally:
            self.busy.release()


def _schema(props: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": props, "required": required, "additionalProperties": False}


_SLM = {"type": "string", "description": "SLM configuration XML (the original, which is the spec)."}
_CFG = {"type": "string", "description": "QPLMS configuration text to check."}
_OP = {"type": "string", "enum": ["restart", "kill"], "description": "Operation applied to the target (default restart)."}
_TARGET = {"type": "string", "description": "Component the operation acts on (default server)."}

TOOLS = [
    {"name": "qshift_convert", "title": "Convert SLM to QPLMS",
     "description": "Convert a QNX SLM XML config to a QPLMS config. Returns the config and a ledger that maps every "
                    "SLM line to its QPLMS line with status EXACT, CHANGED or UNSUPPORTED and the QNX docs behind it.",
     "inputSchema": _schema({"slm": _SLM, "name": {"type": "string"}}, ["slm"]),
     "annotations": {"readOnlyHint": True, "openWorldHint": False}, "method": "convert"},
    {"name": "qshift_obligations", "title": "List recovery checks",
     "description": "List the recovery checks QShift derives from the SLM config for an operation: who starts first, "
                    "who is stopped and restarted, who keeps running. Each check cites its SLM line.",
     "inputSchema": _schema({"slm": _SLM, "operation": _OP, "target": _TARGET}, ["slm"]),
     "annotations": {"readOnlyHint": True, "openWorldHint": False}, "method": "obligations"},
    {"name": "qshift_diagnose", "title": "Explain a failure",
     "description": "Explain why a QPLMS config is not equivalent. With run_id: the failing checks of that recorded run "
                    "on QNX, what the trace showed, and the config lines that disagree with the SLM original. With slm "
                    "and plms_config: a static comparison only (not a verdict).",
     "inputSchema": _schema({"run_id": {"type": "string"}, "slm": _SLM, "plms_config": _CFG}, []),
     "annotations": {"readOnlyHint": True, "openWorldHint": False}, "method": "diagnose"},
    {"name": "qshift_runs", "title": "List runs",
     "description": "List recorded runs (newest first) with their verdict and failing checks.",
     "inputSchema": _schema({"limit": {"type": "integer", "minimum": 1, "maximum": 50}}, []),
     "annotations": {"readOnlyHint": True, "openWorldHint": False}, "method": "runs"},
    {"name": "qshift_verify", "title": "Verify on QNX",
     "description": "Run the SLM original and the QPLMS config on the QNX 8.0 target, apply the operation, collect both "
                    "supervisors' traces and judge every check. Takes about 20 seconds. This is the only way to get "
                    "equivalent=true. Requires a one-sentence rationale for the config you submit; it is recorded "
                    "with the evidence.",
     "inputSchema": _schema({"slm": _SLM, "plms_config": _CFG, "rationale": {"type": "string", "maxLength": 500},
                             "operation": _OP, "target": _TARGET, "name": {"type": "string"}},
                            ["slm", "plms_config", "rationale"]),
     "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
     "method": "verify"},
]


class Server:
    def __init__(self, tools: QShiftTools, out=None):
        self.tools = tools
        self.out = out or sys.stdout
        self.lock = threading.Lock()

    def send(self, message: dict):
        with self.lock:
            self.out.write(json.dumps(message, ensure_ascii=False) + "\n")
            self.out.flush()

    def _result(self, mid, result):
        self.send({"jsonrpc": "2.0", "id": mid, "result": result})

    def _error(self, mid, code, message):
        self.send({"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}})

    def handle(self, line: str):
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            return self._error(None, -32700, "parse error")
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            if isinstance(msg, dict) and ("result" in msg or "error" in msg):
                return None  # a response to a request we never send; ignore
            return self._error(msg.get("id") if isinstance(msg, dict) else None, -32600, "invalid request")
        mid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
        if mid is None:
            return None  # notification (initialized, cancelled, ...)
        if method == "initialize":
            asked = params.get("protocolVersion")
            info = params.get("clientInfo") or {}
            if info.get("name"):
                self.tools.client = f"{info['name']} {info.get('version', '')}".strip()[:80]
            return self._result(mid, {
                "protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "qshift", "title": "QShift", "version": __version__},
                "instructions": INSTRUCTIONS})
        if method == "ping":
            return self._result(mid, {})
        if method == "tools/list":
            return self._result(mid, {"tools": [{k: v for k, v in t.items() if k != "method"} for t in TOOLS]})
        if method == "tools/call":
            return self._call(mid, params)
        return self._error(mid, -32601, f"method not found: {method}")

    def _call(self, mid, params):
        name, args = params.get("name"), params.get("arguments") or {}
        tool = next((t for t in TOOLS if t["name"] == name), None)
        if tool is None:
            return self._error(mid, -32602, f"unknown tool: {name}")
        if not isinstance(args, dict):
            return self._error(mid, -32602, "arguments must be an object")
        allowed = set(tool["inputSchema"]["properties"])
        unknown = set(args) - allowed
        token = (params.get("_meta") or {}).get("progressToken")
        try:
            if unknown:
                raise ToolError(f"unknown argument(s): {', '.join(sorted(unknown))}")
            func = getattr(self.tools, tool["method"])
            if tool["method"] == "verify":
                step = [0]

                def progress(stage, detail):
                    if token is None:
                        return
                    step[0] += 1
                    self.send({"jsonrpc": "2.0", "method": "notifications/progress",
                               "params": {"progressToken": token, "progress": step[0], "total": 14,
                                          "message": f"{stage}: {detail}"[:200]}})
                data = func(args, progress=progress)
            else:
                data = func(args)
        except ToolError as exc:
            return self._result(mid, {"content": [{"type": "text", "text": str(exc)}], "isError": True})
        except Exception as exc:  # keep the server alive; report the failure to the agent
            return self._result(mid, {"content": [{"type": "text", "text": f"internal error: {exc.__class__.__name__}: {exc}"}],
                                      "isError": True})
        return self._result(mid, {"content": [{"type": "text", "text": json.dumps(data, indent=1, ensure_ascii=False)}],
                                  "structuredContent": data, "isError": False})


def serve(evidence_root: Path, guest: str | None, key: str | None, ssh_port: int = 2222) -> int:
    for stream in (sys.stdin, sys.stdout):
        with contextlib.suppress(AttributeError, ValueError):
            stream.reconfigure(encoding="utf-8", newline="\n")
    server = Server(QShiftTools(evidence_root, guest, key, ssh_port))
    print(f"qshift mcp {__version__}: guest={guest or 'none (static tools only)'} evidence={evidence_root}",
          file=sys.stderr)
    for line in sys.stdin:
        if line.strip():
            server.handle(line)
    return 0
