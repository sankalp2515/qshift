"""Parse a QNX SLM XML configuration into QShift's intermediate representation.

Element reference: https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from xml.parsers import expat

SLM_DOC = "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html"

# slm command-line defaults, from the slm utility reference (-t, -T, -r, -R, -b).
DEFAULT_POLL_MS = 100
DEFAULT_TOTAL_WAIT_MS = 50000
DEFAULT_RECOVERY = "restart"
DEFAULT_RECOVERY_RATE = "2/min"
DEFAULT_BACKOFF_S = 0

KNOWN_CHILDREN = {
    "SLM:ability", "SLM:args", "SLM:cd", "SLM:command", "SLM:debug", "SLM:depend",
    "SLM:envvar", "SLM:groups", "SLM:priority", "SLM:repair", "SLM:rlimit", "SLM:runmask",
    "SLM:stderr", "SLM:stdin", "SLM:stdout", "SLM:stop", "SLM:tty", "SLM:type", "SLM:user",
    "SLM:waitfor",
}


class SlmError(ValueError):
    """A configuration QShift can't read, with the offending line."""


@dataclass
class Depend:
    name: str
    state: str            # "session" | "stateless" | "unspecified"
    explicit: bool
    line: int


@dataclass
class Wait:
    kind: str             # none | delay | pathname | exits | blocks
    data: str
    poll_ms: int | None
    timeout_ms: int | None
    line: int


@dataclass
class Repair:
    action: str           # default | none | stop | restart
    backoff_s: int | None
    line: int


@dataclass
class Stop:
    mode: str             # signal | none
    signal: str | None
    child: bool
    timeout_ms: int | None
    line: int


@dataclass
class Component:
    name: str
    line: int
    command: str = ""
    command_line: int = 0
    launch: list[str] = field(default_factory=list)
    args: str | None = None
    args_line: int = 0
    depends: list[Depend] = field(default_factory=list)
    wait: Wait | None = None
    repair: Repair | None = None
    stop: Stop | None = None
    env: list[str] = field(default_factory=list)
    env_clear: str | None = None
    env_line: int = 0
    user: str | None = None
    priority: str | None = None
    extra: dict[str, tuple[str, int]] = field(default_factory=dict)


@dataclass
class System:
    components: dict[str, Component]
    source: str
    modules: dict[str, tuple[list[str], int]] = field(default_factory=dict)


def _int(value: str, what: str, line: int) -> int:
    try:
        number = int(value)
    except ValueError:
        raise SlmError(f"line {line}: {what} must be an integer, got {value!r}") from None
    if number < 0:
        raise SlmError(f"line {line}: {what} must not be negative")
    return number


def parse_text(text: str, source: str = "<string>") -> System:
    components: dict[str, Component] = {}
    modules: dict[str, tuple[list[str], int]] = {}
    stack: list[tuple[str, dict, int, list[str]]] = []
    current: dict[str, Component | None] = {"c": None}
    parser = expat.ParserCreate()

    def start(tag, attrs):
        line = parser.CurrentLineNumber
        depth = len(stack)
        if depth == 0 and tag != "SLM:system":
            raise SlmError(f"line {line}: expected <SLM:system> as the root, got <{tag}>")
        if depth == 1:
            if tag == "SLM:component":
                name = attrs.get("name", "").strip()
                if not name:
                    raise SlmError(f"line {line}: <SLM:component> needs a name")
                if name in components:
                    raise SlmError(f"line {line}: duplicate component {name!r}")
                current["c"] = Component(name=name, line=line)
            elif tag != "SLM:module":
                raise SlmError(f"line {line}: unsupported top-level element <{tag}>")
        if depth == 2:
            parent = stack[-1][0]
            if parent == "SLM:component" and tag not in KNOWN_CHILDREN:
                raise SlmError(f"line {line}: unsupported element <{tag}> in a component (see {SLM_DOC})")
            if parent == "SLM:module" and tag not in {"SLM:member", "SLM:component"}:
                raise SlmError(f"line {line}: unsupported element <{tag}> in a module")
        if depth > 2:
            raise SlmError(f"line {line}: unexpected nested element <{tag}>")
        stack.append((tag, dict(attrs), line, []))

    def chars(data):
        if stack:
            stack[-1][3].append(data)

    def end(_tag):
        tag, attrs, line, chunks = stack.pop()
        value = "".join(chunks).strip()
        depth = len(stack)
        if depth == 1 and tag == "SLM:component":
            comp = current["c"]
            assert comp is not None
            if not comp.command:
                raise SlmError(f"line {comp.line}: component {comp.name!r} has no <SLM:command>")
            components[comp.name] = comp
            current["c"] = None
        elif depth == 1 and tag == "SLM:module":
            name = attrs.get("name", "").strip()
            if not name:
                raise SlmError(f"line {line}: <SLM:module> needs a name")
            modules[name] = ([], line)
            modules[name][0].extend(m for m in attrs.get("_members", []))
        elif depth == 2 and stack[-1][0] == "SLM:module":
            stack[-1][1].setdefault("_members", []).append(value)
        elif depth == 2 and stack[-1][0] == "SLM:component":
            _component_child(current["c"], tag, attrs, value, line)

    parser.StartElementHandler = start
    parser.CharacterDataHandler = chars
    parser.EndElementHandler = end
    try:
        parser.Parse(text, True)
    except expat.ExpatError as exc:
        raise SlmError(f"{source}: XML error: {exc}") from None
    # Note: a module's members are captured on its attrs dict before it is popped.
    _check_references(components)
    return System(components=components, source=source, modules=modules)


def _component_child(comp: Component, tag: str, attrs: dict, value: str, line: int) -> None:
    if tag == "SLM:command":
        if comp.command:
            raise SlmError(f"line {line}: component {comp.name!r} has more than one <SLM:command>")
        if not value:
            raise SlmError(f"line {line}: empty <SLM:command>")
        comp.command, comp.command_line = value, line
        comp.launch = [p.strip() for p in attrs.get("launch", "").replace(",", " ").split() if p.strip()]
    elif tag == "SLM:args":
        comp.args, comp.args_line = value, line
    elif tag == "SLM:depend":
        if not value:
            raise SlmError(f"line {line}: empty <SLM:depend>")
        if any(d.name == value for d in comp.depends):
            raise SlmError(f"line {line}: {comp.name!r} depends on {value!r} twice")
        state = attrs.get("state")
        if state is not None and state not in {"session", "stateless"}:
            raise SlmError(f"line {line}: depend state must be session or stateless, got {state!r}")
        comp.depends.append(Depend(value, state or "unspecified", state is not None, line))
    elif tag == "SLM:waitfor":
        if comp.wait is not None:
            raise SlmError(f"line {line}: component {comp.name!r} has more than one <SLM:waitfor>")
        kind = attrs.get("wait", "none")
        if kind not in {"none", "delay", "pathname", "exits", "blocks"}:
            raise SlmError(f"line {line}: unsupported wait={kind!r}")
        poll = timeout = None
        if "polltime" in attrs:
            parts = attrs["polltime"].split(":")
            if len(parts) != 2:
                raise SlmError(f"line {line}: polltime must be poll_ms:timeout_ms")
            poll, timeout = _int(parts[0], "poll time", line), _int(parts[1], "timeout", line)
        # "@NAME@" placeholders are substituted on the guest by fixture/guest-run.sh.
        if kind == "pathname" and not value.startswith(("/", "@")):
            raise SlmError(f"line {line}: a pathname wait needs an absolute path")
        if kind == "delay":
            _int(value, "delay", line)
        comp.wait = Wait(kind, value, poll, timeout, line)
    elif tag == "SLM:repair":
        if value not in {"default", "none", "stop", "restart"}:
            raise SlmError(f"line {line}: repair must be default, none, stop or restart, got {value!r}")
        backoff = _int(attrs["backoff"], "backoff", line) if "backoff" in attrs else None
        comp.repair = Repair(value, backoff, line)
    elif tag == "SLM:stop":
        mode = attrs.get("stop", "signal")
        if mode not in {"signal", "none"}:
            raise SlmError(f"line {line}: stop must be signal or none")
        child = attrs.get("child", "false").lower() == "true"
        timeout = _int(attrs["timeout"], "stop timeout", line) if "timeout" in attrs else None
        comp.stop = Stop(mode, value or None, child, timeout, line)
    elif tag == "SLM:envvar":
        comp.env.extend(v.strip() for v in value.replace("\n", " ").split() if v.strip())
        comp.env_clear = attrs.get("clear", comp.env_clear)
        comp.env_line = comp.env_line or line
    elif tag == "SLM:user":
        comp.user = value
        comp.extra["SLM:user"] = (value, line)
    elif tag == "SLM:priority":
        comp.priority = value
        comp.extra["SLM:priority"] = (value, line)
    else:
        comp.extra[tag] = (value, line)


def _check_references(components: dict[str, Component]) -> None:
    for comp in components.values():
        for dep in comp.depends:
            if dep.name not in components:
                raise SlmError(f"line {dep.line}: {comp.name!r} depends on unknown component {dep.name!r}")
    # Cycle check (SLM builds a DAG and refuses cycles).
    seen: dict[str, int] = {}

    def visit(name: str, trail: list[str]) -> None:
        state = seen.get(name, 0)
        if state == 1:
            raise SlmError("dependency cycle: " + " -> ".join(trail + [name]))
        if state == 2:
            return
        seen[name] = 1
        for dep in components[name].depends:
            visit(dep.name, trail + [name])
        seen[name] = 2

    for name in components:
        visit(name, [])


def parse(path: str | Path) -> System:
    path = Path(path)
    return parse_text(path.read_text(encoding="utf-8"), str(path))
