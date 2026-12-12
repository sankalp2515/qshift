"""Review a QNX 8.0 SLM pathname readiness contract across two revisions."""

import argparse
from collections import deque
from dataclasses import dataclass, field
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import sys
from xml.parsers import expat


@dataclass
class Component:
    line: int
    waits: list[tuple[str, str, int]] = field(default_factory=list)
    dependencies: dict[str, int] = field(default_factory=dict)


def read_config(path):
    components = {}
    stack = []
    parser = expat.ParserCreate()

    def start(tag, attributes):
        stack.append((tag, attributes, parser.CurrentLineNumber, []))
        if len(stack) == 1 and tag != "SLM:system":
            raise ValueError("expected an SLM:system root")
        if len(stack) == 2 and tag != "SLM:component":
            raise ValueError(f"unsupported top-level element {tag}")
        if len(stack) == 3 and tag not in {"SLM:command", "SLM:args", "SLM:depend", "SLM:waitfor"}:
            raise ValueError(f"unsupported component element {tag}")
        if len(stack) > 3:
            raise ValueError(f"unsupported nested element {tag}")

    def finish(_tag):
        tag, attributes, line, chunks = stack.pop()
        value = "".join(chunks).strip()
        if len(stack) == 1:
            name = attributes.get("name", "").strip()
            if not name or name in components:
                raise ValueError(f"missing or duplicate component name at line {line}")
            if len(commands) != 1 or not commands[0]:
                raise ValueError(f"expected one command for {name} at line {line}")
            components[name] = Component(line, list(waits), dict(dependencies))
            waits.clear()
            dependencies.clear()
            commands.clear()
        if len(stack) == 2:
            if tag == "SLM:command":
                commands.append(value)
            if tag == "SLM:depend":
                if not value or value in dependencies:
                    raise ValueError(f"empty or duplicate dependency at line {line}")
                dependencies[value] = line
            if tag == "SLM:waitfor":
                mode = attributes.get("wait", "none")
                if waits or mode not in {"none", "pathname", "delay", "exits", "blocks"}:
                    raise ValueError(f"unsupported wait at line {line}")
                if mode == "pathname" and not value.startswith("/"):
                    raise ValueError(f"expected an absolute wait pathname at line {line}")
                waits.append((mode, value, line))

    def doctype(*_args):
        raise ValueError("DTDs and external entities are outside the supported SLM subset")

    waits = []
    dependencies = {}
    commands = []
    parser.StartElementHandler = start
    parser.EndElementHandler = finish
    parser.CharacterDataHandler = lambda data: stack[-1][3].append(data) if stack else None
    parser.StartDoctypeDeclHandler = doctype
    try:
        parser.Parse(path.read_bytes(), True)
        for name, component in components.items():
            missing = component.dependencies.keys() - components.keys()
            if missing:
                raise ValueError(f"{name} refers to undefined components {', '.join(sorted(missing))}")
        tuple(TopologicalSorter({name: node.dependencies for name, node in components.items()}).static_order())
    except (expat.ExpatError, ValueError, CycleError) as error:
        raise ValueError(f"{path.name}: {error}") from error
    return components


def dependency_path(graph, consumer, producer):
    pending = deque([(consumer,)])
    visited = {consumer}
    while pending:
        path = pending.popleft()
        for name in graph[path[-1]].dependencies:
            if name == producer:
                return path + (name,)
            if name not in visited:
                visited.add(name)
                pending.append(path + (name,))
    return ()


def evaluate(graph, consumer, producer, pathname):
    if consumer not in graph or producer not in graph:
        return {"passes": False, "reason": "contract component missing", "chain": []}
    chain = dependency_path(graph, consumer, producer)
    edges = [
        {"consumer": child, "requires": parent, "line": graph[child].dependencies[parent]}
        for child, parent in zip(chain, chain[1:])
    ]
    component = graph[producer]
    wait = component.waits[0] if component.waits else ("none", "", component.line)
    mode, value, line = wait
    passes = bool(chain and mode == "pathname" and value == pathname)
    if passes:
        reason = "dependency chain reaches the required pathname wait"
    elif not chain:
        reason = "consumer has no dependency chain to the required producer"
    else:
        found = f"{mode} {value}".strip()
        reason = f"{producer} uses wait {found!r}, expected pathname {pathname}"
    return {"passes": passes, "reason": reason, "chain": edges, "wait_line": line}


def review(baseline_path, candidate_path, contract_path):
    baseline, candidate = map(read_config, (baseline_path, candidate_path))
    policy = json.loads(contract_path.read_text(encoding="utf-8"))
    keys = ("consumer", "producer", "pathname")
    if not isinstance(policy, dict) or any(
        not isinstance(policy.get(key), str) or not policy[key].strip() for key in keys
    ):
        raise ValueError("contract needs nonempty consumer, producer and pathname strings")
    consumer, producer, pathname = (policy[key] for key in keys)
    if consumer == producer or not pathname.startswith("/"):
        raise ValueError("contract needs distinct services and an absolute pathname")
    before = evaluate(baseline, consumer, producer, pathname)
    after = evaluate(candidate, consumer, producer, pathname)
    verdict = "PASS" if after["passes"] else "REGRESSION" if before["passes"] else "VIOLATION"
    return {"verdict": verdict, "contract": policy, "baseline": before, "candidate": after}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "candidate", "contract"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--json", action="store_true", help="emit a machine-readable review")
    args = parser.parse_args()
    try:
        result = review(args.baseline, args.candidate, args.contract)
    except (OSError, ValueError) as error:
        print(f"INDETERMINATE | {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result["verdict"])
        for label, path in (("baseline", args.baseline), ("candidate", args.candidate)):
            status = result[label]
            location = f":{status['wait_line']}" if "wait_line" in status else ""
            print(f"  {label} ({path.name}{location}) — {status['reason']}")
            for edge in status["chain"]:
                print(f"    line {edge['line']}: {edge['consumer']} requires {edge['requires']}")
    return int(not result["candidate"]["passes"])


if __name__ == "__main__":
    sys.exit(main())
