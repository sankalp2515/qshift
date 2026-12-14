"""Warnings about QPLMS behaviour an SLM user would not expect (computed from the SLM IR)."""

from __future__ import annotations

from .emit import RULES
from .slm import System


def warnings(system: System) -> list[dict]:
    out = []
    meta = RULES["rules"]["depend.prereq_restart"]
    for comp in system.components.values():
        for dep in comp.depends:
            prereq = system.components[dep.name]
            action = prereq.repair.action if prereq.repair else "default"
            if action in {"none", "stop"}:
                out.append({
                    "rule": "depend.prereq_restart", "component": comp.name, "slm_line": dep.line,
                    "text": (f"{dep.name} has repair={action}, but under QPLMS starting {comp.name} will start "
                             f"{dep.name} again after a failure."),
                    "why": meta["why"], "docs": [RULES["docs"][d] for d in meta["docs"]],
                })
    return out
