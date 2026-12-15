"""Evaluate the SLM obligations independently against both guest traces."""

import hashlib
import json
import re
from dataclasses import dataclass, field
from itertools import zip_longest
from pathlib import Path


@dataclass(frozen=True)
class Event:
    kind: str
    pid: int
    line: int


@dataclass
class Trace:
    initial: dict[str, Event] = field(default_factory=dict)
    after: dict[str, list[Event]] = field(default_factory=dict)
    liveness: dict[tuple[str, int], str] = field(default_factory=dict)
    marker: str | None = None
    probe_events: list[tuple[str, str, int]] = field(default_factory=list)

    def alive(self, component: str, event: Event) -> bool:
        return self.liveness.get((component, event.pid)) == "alive"


def _read_trace(path: Path) -> Trace:
    trace = Trace()
    marker = None
    for line, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fields = row.split("\t")
        if len(fields) == 4 and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", fields[3]):
            fields.pop()
        if fields[0] in {"RESTART", "KILL"} and fields[1:] in ([], ["", ""]):
            if marker is not None:
                raise ValueError(f"{path}:{line}: duplicate operation marker (first at line {marker})")
            marker = line
            trace.marker = fields[0]
            continue
        if (len(fields) != 3 or fields[0] not in {"START", "TERM"}
                or not re.fullmatch(r"\S+", fields[1])
                or not re.fullmatch(r"[1-9][0-9]*", fields[2])):
            raise ValueError(f"{path}:{line}: malformed trace line: {row!r}")
        kind, component, pid = fields
        event = Event(kind, int(pid), line)
        trace.probe_events.append((kind, component, event.pid))
        if marker is not None:
            trace.after.setdefault(component, []).append(event)
        elif kind == "START":
            trace.initial.setdefault(component, event)
        else:
            raise ValueError(f"{path}:{line}: unexpected TERM before operation marker")
    if marker is None:
        raise ValueError(f"{path}: missing RESTART or KILL operation marker")

    liveness = path.with_name("liveness.txt")
    if liveness.is_file():
        for line, row in enumerate(liveness.read_text(encoding="utf-8").splitlines(), 1):
            fields = row.split()
            if (len(fields) != 3 or not re.fullmatch(r"[1-9][0-9]*", fields[1])
                    or fields[2] not in {"alive", "dead"}):
                raise ValueError(f"{liveness}:{line}: malformed liveness line: {row!r}")
            component, pid, state = fields
            key = component, int(pid)
            if key in trace.liveness and trace.liveness[key] != state:
                raise ValueError(f"{liveness}:{line}: conflicting liveness for {component} pid {pid}")
            trace.liveness[key] = state
    return trace


def _check_slog2(path: Path, trace: Trace, required: bool) -> str | None:
    try:
        rows = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        return f"could not read {path.name}: {exc}" if required else None

    events = []
    for line, row in enumerate(rows, 1):
        _, marker, payload = row.partition("QSHIFT_PROBE")
        if not marker:
            continue
        match = re.fullmatch(r"\s+(START|TERM)\s+(\S+)\s+([1-9][0-9]*)\s*", payload)
        if match is None:
            return f"{path.name}:{line}: malformed QSHIFT_PROBE record"
        kind, component, pid = match.groups()
        events.append((kind, component, int(pid)))

    # Legacy bundles captured ambient system logs without probe records.
    if not (required or events):
        return None
    for index, (expected, actual) in enumerate(zip_longest(trace.probe_events, events), 1):
        if expected != actual:
            return (f"{path.name} mismatch at probe event {index}: "
                    f"events.tsv has {expected!r}, slog2 has {actual!r}")
    return None


def verify_digests(evidence_dir) -> list[str]:
    """Return descriptions of missing or changed evidence."""
    root = Path(evidence_dir).resolve()
    try:
        manifest = json.loads((root / "run.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"could not read run.json: {exc}"]
    files = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(files, dict) or not files:
        return ["run.json has no evidence digests"]

    problems = []
    for name, expected in sorted(files.items()):
        try:
            relative = Path(name)
            path = (root / relative).resolve()
            if relative.is_absolute() or not path.is_relative_to(root):
                problems.append(f"invalid evidence path: {name}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
        except (OSError, RuntimeError, ValueError):
            problems.append(f"missing or unreadable evidence: {name}")
            continue
        if actual != expected:
            problems.append(f"sha256 mismatch: {name}")
    return problems


def _order(trace, kind, subject, other):
    if kind == "started_before":
        first, second = trace.initial.get(subject), trace.initial.get(other)
        event_name, relation = "initial START", "before"
    else:
        event_kind = "TERM" if kind == "term_before" else "START"
        same_pid = kind == "term_before"
        matches = []
        for component in (subject, other):
            initial = trace.initial.get(component)
            matches.append(next(
                (event for event in trace.after.get(component, [])
                 if initial is not None and event.kind == event_kind
                 and (event.pid == initial.pid) == same_pid),
                None,
            ))
        first, second = matches
        event_name = f"{'old' if same_pid else 'new'} PID {event_kind}"
        relation = "before" if same_pid else "after"

    wanted = f"{event_name}({subject}) {relation} {event_name}({other})"
    if first is None or second is None:
        absent = [name for name, event in ((subject, first), (other, second)) if event is None]
        return False, f"missing {event_name} for {', '.join(absent)}", [first, second]
    passed = first.line < second.line if relation == "before" else first.line > second.line
    return passed, f"expected {wanted}; observed {subject} at line {first.line}, {other} at line {second.line}", [first, second]


def _check(trace, obligation, crash_target):
    kind, subject = obligation["kind"], obligation["subject"]
    # Earlier derivations used term_before for every session edge, including
    # direct dependents of the process killed by the fixture.
    legacy_crash_order = (kind == "term_before" and crash_target is not None
                          and obligation["other"] == crash_target)
    if kind == "term_after_kill" or legacy_crash_order:
        other = obligation["other"]
        if trace.marker != "KILL" or other != crash_target:
            return False, f"missing KILL marker for {other}", []
        initial = trace.initial.get(subject)
        crashed = trace.initial.get(other)
        term = next((event for event in trace.after.get(subject, [])
                     if initial and event.kind == "TERM" and event.pid == initial.pid), None)
        start = next((event for event in trace.after.get(other, [])
                      if crashed and event.kind == "START" and event.pid != crashed.pid), None)
        if term is None or start is None:
            return False, f"expected old PID TERM({subject}) and new PID START({other}) after KILL", [term, start]
        observed = f"after KILL, TERM({subject}) at line {term.line}, START({other}) at line {start.line}"
        return term.line < start.line, observed, [term, start]
    if kind in {"started_before", "term_before", "start_after"}:
        return _order(trace, kind, subject, obligation["other"])
    if kind not in {"untouched", "relaunched"}:
        raise ValueError(f"{obligation['id']}: unknown obligation kind {kind!r}")

    initial = trace.initial.get(subject)
    events = trace.after.get(subject, [])
    if initial is None:
        return False, f"missing initial START for {subject}", events
    cited = [initial, *events]
    if kind == "untouched":
        if events:
            return False, "observed TERM or START after the operation", cited
        if trace.alive(subject, initial):
            return True, f"kept pid {initial.pid}", cited
        return False, f"original pid {initial.pid} was not recorded alive", cited

    if not events and trace.alive(subject, initial):
        return False, f"kept pid {initial.pid}", cited
    if trace.marker == "KILL" and subject == crash_target:
        if trace.liveness.get((subject, initial.pid)) != "dead":
            return False, f"crashed pid {initial.pid} was not recorded dead", cited
        if len(events) != 1 or events[0].kind != "START" or events[0].pid == initial.pid:
            return False, "expected one START with a new pid after KILL", cited
        if not trace.alive(subject, events[0]):
            return False, f"replacement pid {events[0].pid} was not recorded alive", cited
        return True, f"replaced killed pid {initial.pid} with live pid {events[0].pid}", cited
    repeated_terms = 0
    while (repeated_terms < len(events) and events[repeated_terms].kind == "TERM"
           and events[repeated_terms].pid == initial.pid):
        repeated_terms += 1
    if (not repeated_terms or len(events) != repeated_terms + 1
            or events[-1].kind != "START" or events[-1].pid == initial.pid):
        observed = ", ".join(f"{event.kind} {event.pid}" for event in events) or "no events"
        return False, f"expected one TERM of pid {initial.pid} then one START with a new pid; observed {observed}", cited
    new = events[-1]
    if not trace.alive(subject, new):
        return False, f"replacement pid {new.pid} was not recorded alive", cited
    observed = f"replaced pid {initial.pid} with live pid {new.pid}"
    if repeated_terms > 1:
        observed += f" (recorded {repeated_terms} TERM events for pid {initial.pid})"
    return True, observed, cited


def evaluate(obligations, evidence_dir):
    """Return statuses, equivalence, reasons and trace-line details."""
    obligations = list(obligations)
    reasons = []
    details = {}
    verdict = {"slm": {}, "plms": {}, "equivalent": None, "reasons": reasons, "details": details}
    root = Path(evidence_dir)
    manifest = root / "run.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    unverified = False
    passed = True
    for supervisor in ("slm", "plms"):
        path = root / supervisor / "events.tsv"
        details[supervisor] = {}
        if not path.is_file():
            unverified = True
            reasons.append(f"missing {supervisor} trace: {path.name}")
            verdict[supervisor] = {obligation["id"]: "MISSING" for obligation in obligations}
            continue
        trace = _read_trace(path)
        slog2_problem = _check_slog2(
            path.with_name("slog2.txt"), trace, metadata.get("slog2_probe_events", False),
        )
        if slog2_problem:
            unverified = True
            reasons.append(f"{supervisor}: {slog2_problem}")
            verdict[supervisor] = {obligation["id"]: "MISSING" for obligation in obligations}
            continue
        crash_target = None
        if trace.marker == "KILL":
            crash_target = metadata.get("operation", {}).get("target", "server")
        for obligation in obligations:
            identifier = obligation["id"]
            satisfied, observed, events = _check(trace, obligation, crash_target)
            status = "PASS" if satisfied else "FAIL"
            verdict[supervisor][identifier] = status
            details[supervisor][identifier] = {
                "observed": observed,
                "events": sorted({event.line for event in events if event is not None}),
            }
            if not satisfied:
                passed = False
                kind, subject = obligation["kind"], obligation["subject"]
                reasons.append(f"{identifier} {kind}({subject}): FAIL under {supervisor}: {observed}")
    if not unverified:
        verdict["equivalent"] = passed
    return verdict
