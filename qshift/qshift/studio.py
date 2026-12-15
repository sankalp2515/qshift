"""QShift Studio: a local workbench around the same engine the CLI uses.

Standard library only. Binds to 127.0.0.1 by default and protects every API call:
  * the Host header must name this server (blocks DNS-rebinding pages),
  * every /api request carries a per-launch token (blocks cross-site requests; the
    custom header forces a CORS preflight this server never approves),
  * runs and examples are looked up by id from a list, never by a client path.
"""

from __future__ import annotations

import inspect
import json
import re
import secrets
import threading
import time
import traceback
import webbrowser
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import emit, model as model_mod, obligations as obl, report
from .slm import SlmError, parse, parse_text

PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parent
EXAMPLES_DIR = REPO_ROOT / "examples"
MAX_BODY = 1_000_000
GUEST_RE = re.compile(r"(?:[A-Za-z0-9_][A-Za-z0-9_.-]*@)?[A-Za-z0-9_][A-Za-z0-9_.-]*")


# ---------------------------------------------------------------- examples ---

def _example_text(path: Path, limit=400) -> str:
    if not path.is_file():
        return ""
    for block in path.read_text(encoding="utf-8").split("\n\n"):
        block = block.strip()
        if block and not block.startswith("#"):
            return block[:limit]
    return ""


def list_examples() -> list[dict]:
    out = []
    if not EXAMPLES_DIR.is_dir():
        return out
    # session-client first: it is the example the demo and the codelab start from
    for d in sorted((p for p in EXAMPLES_DIR.iterdir() if (p / "slm.xml").is_file()), key=lambda p: (p.name != "session-client", p.name)):
        out.append({"id": d.name, "name": d.name.replace("-", " "),
                    "description": _example_text(d / "README.md"),
                    "slm": (d / "slm.xml").read_text(encoding="utf-8")})
    return out


# ---------------------------------------------------------------- mistakes ---

_BLOCK = re.compile(r'(?ms)^(component\s+"(?P<name>[^"]+)"\s*\{.*?^\})')


def mistakes(cfg: str) -> list[dict]:
    """Plausible hand-migration mistakes for a QPLMS config: flip a session dependency to stateless."""
    out = []
    for m in _BLOCK.finditer(cfg):
        comp = m.group("name")
        for dep in re.findall(r'"([A-Za-z0-9_.-]+):session"', m.group(1)):
            out.append({"id": f"stateless:{comp}:{dep}",
                        "title": f"Make {comp}'s dependency on {dep} stateless",
                        "why": f"A common slip: with a stateless dependency QPLMS keeps {comp} running when {dep} restarts, "
                               "so it may hold a stale session."})
    return out


def apply_mistake(cfg: str, mistake_id: str) -> str:
    kind, comp, dep = (mistake_id.split(":") + ["", "", ""])[:3]
    if kind != "stateless":
        raise ValueError("unknown mistake")
    for m in _BLOCK.finditer(cfg):
        if m.group("name") == comp:
            block = m.group(1)
            changed = block.replace(f'"{dep}:session"', f'"{dep}:stateless"')
            if changed != block:
                return cfg[:m.start(1)] + changed + cfg[m.end(1):]
    raise ValueError("that dependency is not in the config")


# -------------------------------------------------------------------- runs ---

class Runs:
    """Evidence bundles under the evidence root, with cached verdicts."""

    def __init__(self, root: Path):
        self.root = root
        self._cache: dict[str, tuple[float, dict]] = {}
        self._lock = threading.Lock()

    def _dirs(self) -> list[Path]:
        roots = [self.root]
        bundled = REPO_ROOT / "evidence"
        if bundled.resolve() != self.root.resolve():
            roots.append(bundled)
        seen, out = set(), []
        for root in roots:
            if not root.is_dir():
                continue
            for run_json in root.rglob("run.json"):
                d = run_json.parent.resolve()
                if d not in seen and len(d.relative_to(root.resolve()).parts) <= 3:
                    seen.add(d)
                    out.append(d)
        return out

    @staticmethod
    def run_id(d: Path) -> str:
        return re.sub(r"[^A-Za-z0-9_.-]+", "~", f"{d.parent.name}~{d.name}")

    # Friendly names for the recorded bundles that ship in evidence/, so the run list reads as a story.
    _NAMES = {
        "real-mutated": "Session client, migration mistake",
        "real-baseline": "Session client, as generated",
        "real-kill-baseline": "Session client, crash (kill -9)",
        "real-pathname-chain-mutated": "Pathname chain, migration mistake",
        "real-pathname-chain-baseline": "Pathname chain, as generated",
        "real-repair-backoff-mutated": "Repair backoff, repair set to NONE",
        "real-repair-backoff-baseline": "Repair backoff, as generated",
    }

    @classmethod
    def _friendly(cls, d: Path) -> str:
        if d.name in cls._NAMES:
            return cls._NAMES[d.name]
        m = re.fullmatch(r"timed-(baseline|mutated)-(\d+)", d.name)
        if m:
            return f"Session client, {'as generated' if m.group(1) == 'baseline' else 'migration mistake'} (repeat {m.group(2)})"
        return d.name

    @classmethod
    def _group(cls, d: Path) -> int:
        """Your own Studio and agent runs first, then the recorded bundles, then the repeat runs."""
        if d.name in cls._NAMES:
            return 1
        return 2 if d.name.startswith("timed-") else 0

    def _summary(self, d: Path) -> dict:
        run = json.loads((d / "run.json").read_text(encoding="utf-8"))
        label = {}
        if (d / "studio.json").is_file():
            label = json.loads((d / "studio.json").read_text(encoding="utf-8"))
        m = self.model(d)
        v = m.get("verdict") or {}
        return {"id": self.run_id(d), "path": str(d), "created": run.get("created"),
                "source": label.get("source") or m["source"]["name"], "label": label.get("label") or self._friendly(d), "group": self._group(d),
                "equivalent": v.get("equivalent"), "synthetic": bool(run.get("synthetic")),
                "failing": [f["id"] for f in m["headline"]["failing"]],
                "target": (run.get("guest") or {}).get("uname")}

    def list(self) -> list[dict]:
        out = []
        for d in self._dirs():
            try:
                out.append(self._summary(d))
            except (OSError, ValueError, KeyError, SlmError):
                continue
        order = list(self._NAMES)
        out.sort(key=lambda r: r.get("created") or "", reverse=True)
        out.sort(key=lambda r: (r.get("group", 0), order.index(Path(r["path"]).name) if Path(r["path"]).name in order else 0))
        return out

    def find(self, run_id: str) -> Path:
        for d in self._dirs():
            if self.run_id(d) == run_id:
                return d
        raise KeyError(run_id)

    def model(self, d: Path) -> dict:
        from . import verdict as verdict_mod
        stamp = max((p.stat().st_mtime for p in d.rglob("*") if p.is_file()), default=0.0)
        key = str(d)
        with self._lock:
            hit = self._cache.get(key)
            if hit and hit[0] == stamp:
                return hit[1]
        slm_path = d / "slm" / "config.xml"
        run = json.loads((d / "run.json").read_text(encoding="utf-8"))
        label = json.loads((d / "studio.json").read_text(encoding="utf-8")) if (d / "studio.json").is_file() else {}
        system = parse(slm_path)
        operation = run.get("operation") or {"op": "restart", "target": "server"}
        verdict = verdict_mod.evaluate(obl.derive(system, operation), d)
        m = model_mod.build(system, slm_text=slm_path.read_text(encoding="utf-8"),
                            source_name=label.get("source") or "slm.xml", verdict=verdict, evidence_dir=d,
                            operation=operation, mode="studio")
        with self._lock:
            self._cache[key] = (stamp, m)
        return m


# -------------------------------------------------------------------- jobs ---

STAGES = ["connect", "upload", "slm.start", "slm.ready", "slm.op", "slm.collect", "slm.stop",
          "plms.start", "plms.ready", "plms.op", "plms.collect", "plms.stop", "download", "done"]


class Job:
    def __init__(self):
        self.id = secrets.token_hex(6)
        self.events: list[dict] = []
        self.cond = threading.Condition()
        self.finished = False

    def emit(self, kind: str, **data):
        with self.cond:
            self.events.append({"seq": len(self.events), "kind": kind, "at": time.time(), **data})
            if kind in {"result", "error"}:
                self.finished = True
            self.cond.notify_all()


class State:
    def __init__(self, evidence_root: Path, guest: str | None, key: str | None, ssh_port: int):
        self.token = secrets.token_urlsafe(24)
        self.runs = Runs(evidence_root)
        self.evidence_root = evidence_root
        self.guest, self.key, self.ssh_port = guest, key, ssh_port
        self.jobs: dict[str, Job] = {}
        self.busy = threading.Lock()


def _verify_job(state: State, job: Job, slm_text: str, plms_text: str, source: str, guest: str, op: str, target_name: str,
                label: str):
    from . import target, verdict as verdict_mod
    if not state.busy.acquire(blocking=False):
        job.emit("error", message="Another verify run is in progress on the guest. Wait for it to finish.")
        return
    try:
        system = parse_text(slm_text, Path(source).name)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        evidence = state.evidence_root / "studio" / stamp
        job.emit("stage", stage="start", detail=f"{source} on {guest}", evidence=str(evidence))
        kwargs = {}
        if "progress" in inspect.signature(target.run).parameters:
            kwargs["progress"] = lambda stage, detail: job.emit("stage", stage=stage, detail=detail)
        t0 = time.time()
        target.run(evidence, slm_text, plms_text, guest=guest, port=state.ssh_port, key=state.key, op=op, **kwargs)
        (evidence / "studio.json").write_text(json.dumps({"source": source, "label": label}, indent=2), encoding="utf-8")
        operation = {"op": op, "target": target_name}
        result = verdict_mod.evaluate(obl.derive(system, operation), evidence)
        (evidence / "verdict.json").write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
        m = state.runs.model(evidence.resolve())
        report.write(evidence / "report.html", m)
        job.emit("result", run=Runs.run_id(evidence.resolve()), seconds=round(time.time() - t0, 1),
                 equivalent=result.get("equivalent"))
    except Exception as exc:  # reported to the UI; the server keeps running
        if "evidence" in locals() and evidence.is_dir() and not (evidence / "run.json").exists():
            import shutil
            shutil.rmtree(evidence, ignore_errors=True)  # no trace, no bundle
        job.emit("error", message=str(exc) or exc.__class__.__name__, trace=traceback.format_exc(limit=3))
    finally:
        state.busy.release()


# ----------------------------------------------------------------- handler ---

def make_handler(state: State, port: int):
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}

    class Handler(BaseHTTPRequestHandler):
        server_version = "QShiftStudio"
        sys_version = ""

        def log_message(self, fmt, *args):  # quiet by default
            pass

        # -- plumbing
        def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, data, status=200):
            self._send(status, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _error(self, status: int, message: str):
            self._json({"error": message}, status)

        def _host_ok(self) -> bool:
            return self.headers.get("Host", "") in allowed_hosts

        def _token_ok(self, query) -> bool:
            given = self.headers.get("X-QShift-Token") or (query.get("token") or [""])[0]
            return secrets.compare_digest(given, state.token)

        def _body(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                raise ValueError("request too large")
            if "application/json" not in (self.headers.get("Content-Type") or ""):
                raise ValueError("expected application/json")
            data = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("expected a JSON object")
            return data

        # -- routing
        def do_GET(self):
            self._route("GET")

        def do_POST(self):
            self._route("POST")

        def _route(self, method: str):
            if not self._host_ok():
                return self._error(HTTPStatus.MISDIRECTED_REQUEST, "unexpected Host header")
            url = urlparse(self.path)
            query = parse_qs(url.query)
            path = url.path
            if method == "GET" and path in {"/", "/index.html"}:
                boot = {"mode": "studio", "token": state.token, "guest": state.guest or ""}
                body = report.page(boot, "QShift Studio").encode("utf-8")
                csp = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                       "img-src data:; font-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
                return self._send(200, body, "text/html; charset=utf-8", {"Content-Security-Policy": csp})
            if not path.startswith("/api/"):
                return self._error(404, "not found")
            if not self._token_ok(query):
                return self._error(403, "missing or wrong token")
            try:
                handler = ROUTES.get((method, re.sub(r"/[A-Za-z0-9_.~-]+$", "/:id", path))) or ROUTES.get((method, path))
                if handler is None:
                    return self._error(404, "unknown endpoint")
                return handler(self, path.rsplit("/", 1)[-1], query)
            except (ValueError, SlmError) as exc:
                return self._error(400, str(exc))
            except KeyError:
                return self._error(404, "not found")

        # -- endpoints
        def api_info(self, _id, _q):
            self._json({"guest": state.guest or "", "evidence_root": str(state.evidence_root),
                        "stages": STAGES, "version": model_mod.__version__})

        def api_examples(self, _id, _q):
            self._json(list_examples())

        def api_runs(self, _id, _q):
            self._json(state.runs.list())

        def api_run(self, run_id, _q):
            self._json(state.runs.model(state.runs.find(run_id)))

        def api_report(self, run_id, _q):
            d = state.runs.find(run_id)
            body = report.build(state.runs.model(d)).encode("utf-8")
            name = f"qshift-report-{run_id}.html"
            self._send(200, body, "text/html; charset=utf-8", {"Content-Disposition": f'attachment; filename="{name}"'})

        def api_convert(self, _id, _q):
            data = self._body()
            slm_text = str(data.get("slm", ""))
            system = parse_text(slm_text, Path(str(data.get("name") or "slm.xml")).name)
            plms = data.get("plms")
            m = model_mod.build(system, slm_text=slm_text, source_name=str(data.get("name") or "slm.xml"),
                                plms_text=str(plms) if plms else None, mode="studio",
                                operation={"op": data.get("op", "restart"), "target": data.get("target", "server")})
            m["mistakes"] = mistakes(m["source"]["plms"])
            self._json(m)

        def api_mistake(self, _id, _q):
            data = self._body()
            self._json({"plms": apply_mistake(str(data.get("plms", "")), str(data.get("id", "")))})

        def api_replay(self, _id, _q):
            data = self._body()
            self._json(state.runs.model(state.runs.find(str(data.get("run", "")))))

        def api_verify(self, _id, _q):
            data = self._body()
            guest = str(data.get("guest") or state.guest or "")
            if not GUEST_RE.fullmatch(guest):
                raise ValueError("guest must be an SSH host alias or user@host")
            op = str(data.get("op", "restart"))
            if op not in {"restart", "kill"}:
                raise ValueError("op must be restart or kill")
            slm_text = str(data.get("slm", ""))
            system = parse_text(slm_text)
            target_name = str(data.get("target", "server"))
            if target_name not in system.components:
                raise ValueError(f"no component named {target_name}")
            plms_text = str(data.get("plms") or emit.convert(system)[0]).lstrip("\ufeff")
            job = Job()
            state.jobs[job.id] = job
            threading.Thread(target=_verify_job, daemon=True, args=(
                state, job, slm_text, plms_text, str(data.get("name") or "slm.xml"), guest, op, target_name,
                str(data.get("label") or ""))).start()
            self._json({"job": job.id}, 202)

        def api_job_events(self, job_id, query):
            job = state.jobs.get(job_id)
            if job is None:
                raise KeyError(job_id)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            sent = int((query.get("from") or ["0"])[0] or 0)
            try:
                while True:
                    with job.cond:
                        while sent >= len(job.events) and not job.finished:
                            job.cond.wait(timeout=15)
                            if sent >= len(job.events) and not job.finished:
                                self.wfile.write(b": keepalive\n\n")
                                self.wfile.flush()
                        pending = job.events[sent:]
                        done = job.finished
                    for ev in pending:
                        self.wfile.write(f"id: {ev['seq']}\ndata: {json.dumps(ev)}\n\n".encode("utf-8"))
                        sent += 1
                    self.wfile.flush()
                    if done and sent >= len(job.events):
                        return
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return

    ROUTES = {
        ("GET", "/api/info"): Handler.api_info,
        ("GET", "/api/examples"): Handler.api_examples,
        ("GET", "/api/runs"): Handler.api_runs,
        ("GET", "/api/runs/:id"): Handler.api_run,
        ("GET", "/api/report/:id"): Handler.api_report,
        ("GET", "/api/jobs/:id"): Handler.api_job_events,
        ("POST", "/api/convert"): Handler.api_convert,
        ("POST", "/api/mistake"): Handler.api_mistake,
        ("POST", "/api/replay"): Handler.api_replay,
        ("POST", "/api/verify"): Handler.api_verify,
    }
    return Handler


def serve(host="127.0.0.1", port=8765, evidence_root=Path("evidence"), guest=None, key=None, ssh_port=2222,
          open_browser=True) -> int:
    report.ui_template()  # fail early with the build hint if the UI bundle is missing
    if host not in {"127.0.0.1", "localhost", "::1"}:
        print("qshift studio: refusing to listen beyond this machine; Studio runs commands on your QNX guest.")
        return 1
    state = State(Path(evidence_root).resolve(), guest, key, ssh_port)
    state.evidence_root.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((host, port), make_handler(state, port))
    server.daemon_threads = True
    url = f"http://127.0.0.1:{port}/"
    print(f"QShift Studio  {url}\n  evidence: {state.evidence_root}\n  guest: {guest or '(set one in Studio)'}\n  Ctrl+C to stop")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
