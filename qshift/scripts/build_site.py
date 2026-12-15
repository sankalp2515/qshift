"""Build the static site (GitHub Pages) from the bundled real evidence.

    python scripts/build_site.py

site/index.html is the hand-built landing page and is never written here. This script writes one
self-contained QShift report per recorded run into site/reports/, and site/reports/runs.json with
each run's verdict, for the landing page's runs table. The reports link to each other in the rail.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from qshift import model, obligations, report, verdict  # noqa: E402
from qshift.slm import parse  # noqa: E402

# (page, evidence bundle, example config, rail label)
PAGES = [
    ("mutated.html", "real-mutated", "session-client", "Session client, migration mistake"),
    ("baseline.html", "real-baseline", "session-client", "Session client, as generated"),
    ("kill-baseline.html", "real-kill-baseline", "session-client", "Session client, crash"),
    ("pathname-chain-mutated.html", "real-pathname-chain-mutated", "pathname-chain", "Pathname chain, migration mistake"),
    ("pathname-chain-baseline.html", "real-pathname-chain-baseline", "pathname-chain", "Pathname chain, as generated"),
    ("repair-backoff-mutated.html", "real-repair-backoff-mutated", "repair-backoff", "Repair backoff, migration mistake"),
    ("repair-backoff-baseline.html", "real-repair-backoff-baseline", "repair-backoff", "Repair backoff, as generated"),
]


def main() -> int:
    out = ROOT / "site" / "reports"
    out.mkdir(parents=True, exist_ok=True)
    built, summary = [], []
    for name, bundle, example, label in PAGES:
        ev = ROOT / "evidence" / bundle
        run = json.loads((ev / "run.json").read_text(encoding="utf-8"))
        op = run.get("operation") or {"op": "restart", "target": "server"}
        slm_path = ROOT / "examples" / example / "slm.xml"
        system = parse(slm_path)
        obl = obligations.derive(system, op)
        v = verdict.evaluate(obl, ev)
        m = model.build(system, slm_text=slm_path.read_text(encoding="utf-8"), source_name=f"{example}/slm.xml",
                        verdict=v, evidence_dir=ev, operation=op)
        m["evidence"] = f"evidence/{bundle}"  # repo-relative on the public site
        built.append((name, m, label))
        failing = sorted({r.split()[0] for r in v.get("reasons", []) if r[:1] == "O"}, key=lambda x: int(x[1:]))
        summary.append({"page": f"reports/{name}", "bundle": bundle, "example": example,
                        "operation": f"{op.get('op')}({op.get('target')})", "verdict": m["headline"]["title"],
                        "equivalent": v.get("equivalent"), "checks": len(obl), "files": len(run.get("files") or {}),
                        "failing": failing})
    for name, m, _ in built:
        links = [{"label": l, "href": n, "note": mm["headline"]["title"], "current": n == name} for n, mm, l in built]
        report.write(out / name, m, links)
        print(f"site/reports/{name}: {m['headline']['title']}")
    (out / "runs.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (ROOT / "site" / ".nojekyll").write_text("", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
