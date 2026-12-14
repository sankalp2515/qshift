"""Derive recovery obligations from SLM semantics only.

The oracle must not depend on the translator, so obligations are computed from the SLM IR,
never from the generated QPLMS config. Kinds and their meaning are defined in docs/CONTRACTS.md.

Semantics used (SLM utility reference, <SLM:depend>):
- session: if a component must be stopped or restarted, SLM first stops the component that
  depends on it. Stopping propagates along session edges, so chains restart together.
- stateless: the dependent is unaffected.
- state omitted: undocumented default; QShift assumes session and says so in the obligation text.
"""

from __future__ import annotations

from collections import deque

from .slm import System


def affected_by(system: System, target: str) -> dict[str, tuple[str, int, bool]]:
    """Components stopped (and relaunched) when target restarts.

    Returns {component: (prerequisite_that_stopped_it, slm_line, state_was_explicit)}."""
    hit: dict[str, tuple[str, int, bool]] = {}
    queue = deque([target])
    while queue:
        stopped = queue.popleft()
        for comp in system.components.values():
            for dep in comp.depends:
                if dep.name != stopped or comp.name in hit or comp.name == target:
                    continue
                if dep.state == "session" or not dep.explicit:
                    hit[comp.name] = (stopped, dep.line, dep.explicit)
                    queue.append(comp.name)
    return hit


def derive(system: System, operation: dict) -> list[dict]:
    op, target = operation["op"], operation["target"]
    if target not in system.components:
        raise ValueError(f"unknown component {target!r}")
    if op not in {"restart", "kill"}:
        raise ValueError("operation must be restart or kill")
    result: list[dict] = []

    def add(kind, subject, other=None, phase="after_marker", line=None, text=""):
        result.append({"id": f"O{len(result) + 1}", "kind": kind, "subject": subject, "other": other,
                       "phase": phase, "from_slm_line": line, "text": text})

    for comp in system.components.values():
        for dep in comp.depends:
            add("started_before", dep.name, comp.name, "before_marker", dep.line,
                f"{dep.name} starts before {comp.name}")

    add("relaunched", target, None, "after_marker", system.components[target].line,
        f"{target} comes back with a new process after {op}({target})")
    hit = affected_by(system, target)
    for name, (prereq, line, explicit) in hit.items():
        note = "" if explicit else " (SLM state omitted: assumed session, see ledger)"
        add("term_before", name, prereq, "after_marker", line,
            f"{name} receives TERM before {prereq} (session dependency){note}")
        add("relaunched", name, None, "after_marker", line,
            f"{name} comes back with a new process{note}")
        add("start_after", name, prereq, "after_marker", line,
            f"{name} starts again only after {prereq} is back")
    for comp in system.components.values():
        if comp.name != target and comp.name not in hit:
            reason = next((f"stateless dependency on {d.name}" for d in comp.depends
                           if d.explicit and d.state == "stateless"), f"not affected by {op}({target})")
            add("untouched", comp.name, None, "after_marker", comp.line,
                f"{comp.name} keeps its process: {reason}")
    return result
