"""qshift command line: convert, obligations, verify, report, studio, mcp."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import emit, lint, model as model_mod, obligations as obl, report
from .slm import SlmError, parse

GREEN, AMBER, RED, DIM, BOLD, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"
STATUS_COLOR = {"EXACT": GREEN, "CHANGED": AMBER, "UNSUPPORTED": RED, "PASS": GREEN, "FAIL": RED, "MISSING": DIM}


def _c(text, color, enabled):
    return f"{color}{text}{RESET}" if enabled else text


def _accepts(func, name):
    import inspect
    try:
        return name in inspect.signature(func).parameters
    except (TypeError, ValueError):
        return False


def _operation(args):
    return {"op": args.op, "target": args.target}


def cmd_convert(args, color):
    system = parse(args.slm)
    cfg, ledger = emit.convert(system)
    out = Path(args.output or Path(args.slm).with_suffix(".plms.cfg"))
    out.write_text(cfg, encoding="utf-8")
    ledger_path = Path(args.ledger or out.with_suffix(".ledger.json"))
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True), encoding="utf-8")
    print(f"{_c('QShift convert', BOLD, color)}  {args.slm} → {out}")
    for row in ledger:
        st = row["status"]
        plms = row["plms"] or "not emitted"
        print(f"  {_c(f'{st:<11}', STATUS_COLOR[st], color)} {row.get('component') or '':<12} "
              f"SLM:{row['slm_line']:<4} → QPLMS:{row['plms_line'] or '-':<4} {plms}")
    counts = emit.summary(ledger)
    print("  " + "  ".join(_c(f"{k} {v}", STATUS_COLOR[k], color) for k, v in counts.items()))
    for w in lint.warnings(system):
        print(_c(f"  note: {w['text']}", AMBER, color))
    print(_c(f"  ledger: {ledger_path}", DIM, color))
    return 0


def cmd_obligations(args, color):
    system = parse(args.slm)
    for ob in obl.derive(system, _operation(args)):
        print(f"  {ob['id']:<4} {ob['kind']:<15} {ob['text']}  {_c('(SLM line ' + str(ob['from_slm_line']) + ')', DIM, color)}")
    return 0


def _print_verdict(obs, verdict, color):
    print(f"  {'':<4} {'obligation':<62} {'SLM':<8} QPLMS")
    for ob in obs:
        a = verdict.get("slm", {}).get(ob["id"], "MISSING")
        b = verdict.get("plms", {}).get(ob["id"], "MISSING")
        print(f"  {ob['id']:<4} {ob['text'][:62]:<62} {_c(f'{a:<8}', STATUS_COLOR[a], color)} {_c(b, STATUS_COLOR[b], color)}")
    eq = verdict.get("equivalent")
    if eq is True:
        print(_c("  EQUIVALENT: the migrated QPLMS config recovers the same way as the SLM original", GREEN + BOLD, color))
    elif eq is False:
        print(_c("  NOT EQUIVALENT", RED + BOLD, color))
        for reason in verdict.get("reasons", []):
            print(_c(f"   ✗ {reason}", RED, color))
    else:
        print(_c("  UNVERIFIED: a supervisor trace is missing", AMBER, color))


def cmd_verify(args, color):
    from . import verdict as verdict_mod
    system = parse(args.slm)
    info = sys.stderr if args.json else sys.stdout
    obs = obl.derive(system, _operation(args))
    if args.plms and not Path(args.plms).is_file():
        print(_c(f"  QPLMS config not found: {args.plms}", RED, color), file=sys.stderr)
        return 1
    # utf-8-sig: a BOM (PowerShell 5 writes one) makes plms reject the config on the target
    cfg_text = Path(args.plms).read_text(encoding="utf-8-sig") if args.plms else emit.convert(system)[0]
    if args.replay:
        evidence = Path(args.replay)
        print(f"{_c('QShift verify', BOLD, color)}  replaying {evidence}", file=info)
    else:
        from . import target
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        evidence = Path(args.evidence) / stamp
        print(f"{_c('QShift verify', BOLD, color)}  {args.slm} on {args.guest} → {evidence}", file=info)
        try:
            extra = {}
            if _accepts(target.run, "progress"):
                extra["progress"] = lambda stage, detail: print(_c(f"  · {stage:<13} {detail}", DIM, color), file=info)
            target.run(evidence, Path(args.slm).read_text(encoding="utf-8"), cfg_text, guest=args.guest,
                       port=args.port, key=args.key, op=args.op, target=args.target, **extra)
        except (RuntimeError, ValueError, OSError) as exc:
            print(_c(f"  could not run on {args.guest}:{args.port}: {exc}", RED, color), file=sys.stderr)
            print(_c("  UNVERIFIED: no trace was collected, so no verdict is given.", AMBER, color), file=sys.stderr)
            print("  To check the tool without a QNX guest, replay recorded evidence:\n"
                  f"    python -m qshift verify {args.slm} --replay <evidence dir>", file=sys.stderr)
            return 3
    run_json = evidence / "run.json"
    if run_json.exists():
        run = json.loads(run_json.read_text(encoding="utf-8"))
        if run.get("synthetic"):
            print(_c("  SYNTHETIC TRACE: test data, not a QNX run", RED + BOLD, color), file=info)
        uname = run.get("guest", {}).get("uname")
        if uname:
            print(_c(f"  target: {uname}", DIM, color), file=info)
    result = verdict_mod.evaluate(obs, evidence)
    if not args.json:
        _print_verdict(obs, result, color)
    (evidence / "verdict.json").write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    m = model_mod.build(system, slm_text=Path(args.slm).read_text(encoding="utf-8"), source_name=Path(args.slm).name,
                        verdict=result, evidence_dir=evidence, operation=_operation(args), plms_text=cfg_text)
    if args.report:
        try:
            report.write(args.report, m)
        except report.UiMissing as exc:
            print(_c(f"  report not written: {exc}", AMBER, color), file=sys.stderr)
        else:
            if not args.json:
                print(_c(f"  report: {args.report}", DIM, color))
    if args.json:
        print(json.dumps(_json_summary(m), indent=2, sort_keys=True))
    return {True: 0, False: 2, None: 3}[result.get("equivalent")]


def _json_summary(m):
    """Stable machine-readable verdict for CI (`verify --json`)."""
    v = m.get("verdict") or {}
    return {"equivalent": v.get("equivalent"), "state": m["headline"]["state"], "sentence": m["headline"]["sentence"],
            "operation": m["operation"], "evidence": m["evidence"], "run_id": (m.get("run") or {}).get("run_id"),
            "obligations": [{"id": o["id"], "kind": o["kind"], "text": o["text"], "slm_line": o["from_slm_line"],
                             "slm": (v.get("slm") or {}).get(o["id"], "MISSING"),
                             "plms": (v.get("plms") or {}).get(o["id"], "MISSING")} for o in m["obligations"]],
            "reasons": v.get("reasons", []), "integrity": m.get("integrity"), "ledger_counts": m["counts"]}


def cmd_report(args, color):
    """Rebuild the HTML report from a recorded evidence directory."""
    from . import verdict as verdict_mod
    from .slm import parse as parse_slm
    evidence = Path(args.evidence)
    run = json.loads((evidence / "run.json").read_text(encoding="utf-8")) if (evidence / "run.json").is_file() else {}
    slm_path = Path(args.slm) if args.slm else evidence / "slm" / "config.xml"
    if not slm_path.is_file():
        print(_c(f"  SLM config not found: {slm_path}", RED, color), file=sys.stderr)
        return 1
    system = parse_slm(slm_path)
    operation = run.get("operation") or {"op": "restart", "target": "server"}
    obs = obl.derive(system, operation)
    result = verdict_mod.evaluate(obs, evidence)
    m = model_mod.build(system, slm_text=slm_path.read_text(encoding="utf-8"), source_name=args.name or slm_path.name,
                        verdict=result, evidence_dir=evidence, operation=operation)
    out = Path(args.output or evidence / "report.html")
    report.write(out, m)
    print(f"{_c('QShift report', BOLD, color)}  {evidence} → {out}  ({m['headline']['title']})")
    return 0


def cmd_studio(args, color):
    from . import studio
    return studio.serve(host=args.host, port=args.port, evidence_root=Path(args.evidence), guest=args.guest,
                        key=args.key, ssh_port=args.ssh_port, open_browser=not args.no_browser)


def cmd_mcp(args, color):
    from . import mcp
    return mcp.serve(Path(args.evidence), guest=args.guest, key=args.key, ssh_port=args.ssh_port)


def main(argv=None):
    p = argparse.ArgumentParser(prog="qshift", description="Migrate QNX SLM configs to QPLMS and prove recovery is unchanged.")
    p.add_argument("--no-color", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", help="SLM XML → QPLMS config + mapping ledger")
    c.add_argument("slm"); c.add_argument("-o", "--output"); c.add_argument("--ledger")

    for name in ("obligations", "verify"):
        s = sub.add_parser(name)
        s.add_argument("slm")
        s.add_argument("--op", default="restart", choices=["restart", "kill"])
        s.add_argument("--target", default="server", help="component the operation acts on")
        if name == "verify":
            s.add_argument("--plms", help="QPLMS config to verify (default: freshly converted)")
            s.add_argument("--guest", help="user@host of the QNX 8.0 guest")
            s.add_argument("--port", type=int, default=2222)
            s.add_argument("--key")
            s.add_argument("--evidence", default="evidence")
            s.add_argument("--replay", help="re-evaluate a recorded evidence directory (no guest needed)")
            s.add_argument("--report", help="write the HTML report here")
            s.add_argument("--json", action="store_true", help="print a machine-readable verdict on stdout")

    r = sub.add_parser("report", help="rebuild the HTML report from an evidence directory")
    r.add_argument("evidence"); r.add_argument("-o", "--output"); r.add_argument("--slm", help="SLM config (default: evidence/slm/config.xml)")
    r.add_argument("--name", help="source name shown in the report")

    st = sub.add_parser("studio", help="open the local QShift Studio workbench in a browser")
    st.add_argument("--host", default="127.0.0.1"); st.add_argument("--port", type=int, default=8765)
    st.add_argument("--evidence", default="evidence"); st.add_argument("--guest", default=None)
    st.add_argument("--key"); st.add_argument("--ssh-port", type=int, default=2222)
    st.add_argument("--no-browser", action="store_true")

    mc = sub.add_parser("mcp", help="serve QShift to AI agents over MCP (stdio); only a QNX run can accept a fix")
    mc.add_argument("--evidence", default="evidence"); mc.add_argument("--guest", default=None)
    mc.add_argument("--key"); mc.add_argument("--ssh-port", type=int, default=2222)

    args = p.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
        except (AttributeError, ValueError):
            pass
    color = sys.stdout.isatty() and not args.no_color
    try:
        if args.cmd == "verify" and not args.replay and not args.guest:
            p.error("verify needs --guest user@host, or --replay <evidence dir>")
        return {"convert": cmd_convert, "obligations": cmd_obligations, "verify": cmd_verify,
                "report": cmd_report, "studio": cmd_studio, "mcp": cmd_mcp}[args.cmd](args, color)
    except SlmError as exc:
        print(f"qshift: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
