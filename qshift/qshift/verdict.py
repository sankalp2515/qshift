"""Evaluate the SLM obligations independently against both guest traces."""

import re
from dataclasses import dataclass, field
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

    def alive(self, component: str, event: Event) -> bool:
        return self.liveness.get((component, event.pid)) == "alive"


def _read_trace(path: Path) -> Trace:
    trace = Trace()
    marker = None
    for line, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if row in {"RESTART", "KILL"}:
            if marker is not None:
                raise ValueError(f"{path}:{line}: duplicate operation marker (first at line {marker})")
            marker = line
            continue
        fields = row.split("\t")
        if (len(fields) != 3 or fields[0] not in {"START", "TERM"}
                or not re.fullmatch(r"\S+", fields[1])
                or not re.fullmatch(r"[1-9][0-9]*", fields[2])):
            raise ValueError(f"{path}:{line}: malformed trace line: {row!r}")
        kind, component, pid = fields
        event = Event(kind, int(pid), line)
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


def _check(trace, obligation):
    kind, subject = obligation["kind"], obligation["subject"]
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
    if (len(events) != 2 or events[0].kind != "TERM" or events[0].pid != initial.pid
            or events[1].kind != "START" or events[1].pid == initial.pid):
        observed = ", ".join(f"{event.kind} {event.pid}" for event in events) or "no events"
        return False, f"expected one TERM of pid {initial.pid} then one START with a new pid; observed {observed}", cited
    new = events[1]
    if not trace.alive(subject, new):
        return False, f"replacement pid {new.pid} was not recorded alive", cited
    return True, f"replaced pid {initial.pid} with live pid {new.pid}", cited


def evaluate(obligations, evidence_dir):
    """Return statuses, equivalence, reasons and trace-line details."""
    obligations = list(obligations)
    reasons = []
    details = {}
    verdict = {"slm": {}, "plms": {}, "equivalent": None, "reasons": reasons, "details": details}
    missing_trace = False
    passed = True
    for supervisor in ("slm", "plms"):
        path = Path(evidence_dir) / supervisor / "events.tsv"
        details[supervisor] = {}
        if not path.is_file():
            missing_trace = True
            reasons.append(f"missing {supervisor} trace: {path.name}")
            verdict[supervisor] = {obligation["id"]: "MISSING" for obligation in obligations}
            continue
        trace = _read_trace(path)
        for obligation in obligations:
            identifier = obligation["id"]
            satisfied, observed, events = _check(trace, obligation)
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
    if not missing_trace:
        verdict["equivalent"] = passed
    return verdict
