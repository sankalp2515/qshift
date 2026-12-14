# Stage 6: MVP scope lock, QShift (14 Dec 2026, autopilot)

## In plain words
This is the build contract. **Must** means the demo can't work without it. Everything else waits until the Musts pass. The demo takes a judge from an old SLM file, to the new QPLMS file, to a run on real QNX showing both recover the same way, then to a one-word mistake QShift catches.

## Need → feature
| Need | Feature | Pain relieved | Kano |
|---|---|---|---|
| Translate SLM XML to QPLMS | `qshift convert` | hand translation | basic |
| Know what changed in meaning | Mapping ledger (EXACT / CHANGED / UNSUPPORTED + doc link) | semantic traps | performance |
| Prove recovery is the same | `qshift verify` on a QNX 8.0 guest under **both** supervisors | no recovery proof | **delighter (the wow)** |
| Evidence for review | HTML/JSON report with side-by-side timelines | sign-off | performance |

## MoSCoW
**Must**
- M1 A QNX 8.0 x86_64 guest (QEMU or VMware) with `slm`, `slmctl`, `plms`, `plmsctrl` present, and `qcc` cross-compiling. *(User does the licence and installs. Claude/Codex script the rest.)*
- M2 SLM parser → intermediate representation (IR). This extends `qnx-hackathon/prototype/review.py`. Elements covered: component, command, args, depend (+state), waitfor (pathname, delay, exits, blocks, polltime), repair (+backoff), stop (signal, child, timeout), envvar, user, priority.
- M3 QPLMS emitter plus mapping ledger. Rules are data (`rules.json`), each with: SLM construct → QPLMS construct, status, and a citation URL from `research/qplms-reference.md` / `slm-reference-raw.md`.
- M4 Obligation deriver: from the SLM IR, produce testable obligations, e.g. "after `restart server`: client receives TERM before server, then both start with new PIDs; control keeps its PID".
- M5 Target harness: deploy the fixture (`experiments/qplms-restart/probe.sh` and friends) to the guest, start the SLM config, perform operations (`slmctl restart`), capture events, snapshots and `uname`. Then repeat under `plms` (`plmsctrl restart`).
- M6 Verdict engine: obligations × traces → PASS / FAIL / EXPECTED-DIFFERENCE per supervisor and an equivalence verdict. Ports `check.awk` to Python and requires the client's relaunch explicitly (Codex r3).
- M7 Report: terminal summary plus a single-file HTML (side-by-side timelines, ledger, obligations, raw logs) plus JSON.
- M8 Demo set: `examples/session-client/` (Codex r3 protocol), plus the mutation (`client` edge changed to `stateless` in the generated config only).

**Should** (after all Musts pass, in this order)
- S1 Grounded AI assistant for CHANGED/UNSUPPORTED items (Claude API). It drafts a QPLMS stanza and cites a doc URL, and `verify` decides. An offline mode is the default.
- S2 Crash obligation (`kill -9 server` instead of an operator restart): this exercises `repair` vs `recovery`.
- S3 Codelab: "Migrate an SLM startup config to QPLMS on QNX 8.0 and prove recovery on QEMU" (bonus track, published on GitHub Pages).
- S4 Two more example configs (networking chain modelled on QNX's documented SLM sample; a repair/backoff case).

**Could:** HAF scenario-5 input (`ham_*` calls → QPLMS), `qshift lint` for QPLMS traps alone, a GitHub Action template.

**Won't (this hackathon):** GUI editor, aarch64 or real hardware, hypervisor guests, `include`/multi-file configs, SLM `launch=session`/tty, secpol/`stype` mapping beyond pass-through, timing or latency claims (QEMU without KVM is not real-time), any "safety-certified" claim about our own output.

Dependency check: no Must depends on a Should. S1 depends on M3; S2 depends on M5 and M6.

## Demo path (what judges see, about 90 s of the video)
1. Show an SLM config with a `session` client, a stateless control and a server with a pathname wait. Run `qshift convert slm.xml`: the QPLMS config appears, and the ledger shows 9 EXACT, 1 CHANGED (repair backoff), 0 UNSUPPORTED (the numbers will be whatever the tool really prints).
2. Run `qshift verify --guest qnx8`. The terminal streams "SLM ✓ obligations 4/4 · QPLMS ✓ 4/4 · EQUIVALENT". **This runs on QNX 8.0** (show `uname -a` from the guest).
3. **Wow:** edit one word in the generated config (`server:session` → `server:stateless`), as a hand-migration slip would. The config still parses, and the system still boots. Run `qshift verify`: **QPLMS ✗ client kept PID 4123 after server restart (stale session). SLM relaunched it.** NOT EQUIVALENT, pointing at line 7.
4. Open the HTML report: two timelines side by side, with the divergence highlighted.
5. Revert, rerun, back to green. Close on the evidence bundle.

## Real vs fake
| Part | Real / Faked | How | Say so on stage? |
|---|---|---|---|
| slm, plms, slmctl, plmsctrl | Real, on a QNX 8.0 guest | — | Show `uname` and the SDP version |
| Services | Fixture processes (`probe.sh`) standing in for a server, client and control | Shell probes recording TERM/START with PIDs | Yes: "fixture services" |
| Conversion and ledger | Real | — | — |
| Timing | Not measured | QEMU emulation | Yes: "we check order and liveness, not latency" |
| AI (if S1 lands) | Real API call, labelled a hypothesis | — | Yes |

## Traceability (status ✓ only after the check has actually run)
| ID | Requirement | Acceptance check | Built in | Status |
|---|---|---|---|---|
| M1 | Guest with both supervisors | On the guest, `uname -a`, `command -v slm slmctl plms plmsctrl` all print paths; a `qcc` hello runs | `target/` scripts | ☐ |
| M2 | SLM → IR | `pytest tests/test_parse.py`: the 3 example configs parse; an unsupported element gives an error with its line number | `qshift/slm.py` | ☐ |
| M3 | Emitter + ledger | The generated config for the session-client example is accepted by `plms` on the guest (it starts and `listall` shows 3 components); the ledger has a citation for every row | `qshift/emit.py`, `rules.json` | ☐ |
| M4 | Obligations | Session-client yields ≥ 4 obligations (start order, TERM order, relaunch with new PIDs, control untouched) | `qshift/obligations.py` | ☐ |
| M5 | Harness | One `qshift verify` collects traces for both supervisors from the guest into `evidence/<run>/` | `qshift/target.py` + fixture | ☐ |
| M6 | Verdicts | Baseline gives EQUIVALENT; the mutation gives NOT EQUIVALENT naming the client obligation; 3 of 3 repeated runs agree | `qshift/verdict.py` | ☐ |
| M7 | Report | `report.html` opens offline and shows the ledger, the obligations, both timelines and raw logs | `qshift/report.py` | ☐ |
| M8 | Demo set | `examples/session-client/` plus `mutate.sh` reproduce steps 1–5 in under 2 minutes | `examples/` | ☐ |

Host-only tests (Windows/WSL) can cover M2–M4, M6 (on recorded traces) and M7 before the guest exists. M1, M5 and the real M6 run need the guest.

## Time plan (`calc.py pert`, hours left about 33 of build/pitch work)
```
C (Claude) 13.1 h · X (Codex) 12.7 h · U (user) 9.1 h. Busiest chain: C 13.1 h, slack +17.9 h at 95%.
```
Critical path: **M1 (the user's licence and SDP install) → M5 → real M6 → video.** Everything host-side starts now.

Checkpoints (IST):
- 14 Dec 09:30: user begins M1 (licence first, since it takes up to 1 h to deploy)
- 14 Dec 13:00: **hard gate**: guest boots with `slm` and `plms`. If `plms` is missing → fall back to H (QParity, needs only `qcc` plus the guest). If no guest at all → A (host-only).
- 14 Dec 20:00: demo path works end to end on the guest, ugly is fine (50%)
- 15 Dec 12:00: feature freeze; codelab published (75%)
- 15 Dec 18:00: video uploaded; submission drafted
- 15 Dec 22:30: submitted

## Gate 6: GO (auto, autopilot. **The user can overturn the Must and Won't lists.**)
