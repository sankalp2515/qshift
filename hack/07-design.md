# Stage 7: Experience design and system architecture, QShift (14 Dec 2026)

## In plain words
QShift has three parts:
1. A **translator** that reads the old SLM startup file and writes the new QPLMS one, keeping a ledger of every change and what it means.
2. A **rule-maker** that reads the old file and writes down what "recovering correctly" must look like. The old file is the specification.
3. A **test bench** that boots a real QNX system, runs the same fake services under the old launcher and then the new one, breaks something on purpose, records what happens, and checks it against the rules.

Then it prints one report, with the two timelines side by side.

## 1. System architecture

```
                         ┌──────────────────────────── HOST (Windows 11 / WSL2 Ubuntu) ───────────────────────────┐
  slm.xml ──────────────▶│ [1] SLM front-end (qshift/slm.py)                                                      │
                         │     expat parser → IR (Component, Task, Depend(type, explicit?), Wait, Repair, Stop…)   │
                         │     line numbers kept for every node                                                    │
                         │            │                                                                            │
                         │            ├──────────────▶ [2] Mapping engine (qshift/emit.py + rules.json)            │
                         │            │                    IR → QPLMS AST → plms.cfg text                          │
                         │            │                    every rule: EXACT | CHANGED | UNSUPPORTED + doc URL     │
                         │            │                    → ledger.json  (slm_line ↔ plms_line ↔ rule ↔ note)     │
                         │            │                    [2b] QPLMS trap linter (prereq-restart rule, dup depend)│
                         │            │                                                                            │
                         │            └──────────────▶ [3] Obligation deriver (qshift/obligations.py)              │
                         │                                 IR → obligations.json, e.g.                             │
                         │                                 O1 start-order: server before client, control           │
                         │                                 O2 on restart(server): TERM client < TERM server        │
                         │                                 O3 then START server(new pid) < START client(new pid)   │
                         │                                 O4 control pid unchanged, no TERM                       │
                         │                                 (S2) O5 on kill -9 server: repair policy honoured       │
                         │                                                                                         │
                         │ [4] Target orchestrator (qshift/target.py)  ──ssh/scp──┐                                │
                         │     scenario plan = {supervisor × operation}           │                                │
                         │     collects evidence/<run>/…                          │                                │
                         │                                                        │                                │
                         │ [5] Verdict engine (qshift/verdict.py)  ◀── traces ────┤                                │
                         │     obligations × traces(SLM) × traces(QPLMS)          │                                │
                         │     → PASS / FAIL / EXPECTED-DIFF per supervisor       │                                │
                         │     → EQUIVALENT / NOT EQUIVALENT / UNVERIFIED         │                                │
                         │                                                        │                                │
                         │ [6] Report (qshift/report.py) → report.html, report.json, terminal summary              │
                         │ [7] (Should) Grounded assistant (qshift/assist.py, Claude API, off by default)          │
                         │     input: one CHANGED/UNSUPPORTED ledger row + cited doc text → draft stanza + citation│
                         └────────────────────────────────────────────────────────┼────────────────────────────────┘
                                                                                  │
                         ┌──────────────── QNX 8.0 GUEST (QEMU x86_64, mkqnximage) ┼───────────────────────────────┐
                         │  /qshift/fixture/probe.sh   (server, client, control)   ▼                               │
                         │    writes TSV events: ts  event(START|TERM|READY)  component  pid  → /tmp/qshift/events │
                         │    server attaches readiness file/pathname before READY                                 │
                         │  Run A: slm  -v slm.xml        → slmctl  "restart -s server"  → slmctl listall snapshots│
                         │  Run B: plms plms.cfg          → plmsctrl restart server      → plmsctrl listall         │
                         │  collect: events.tsv, listall before/after, slog2info, uname -a, sdp version, pidin    │
                         └──────────────────────────────────────────────────────────────────────────────────────────┘
```

### Components and contracts
| # | Module | Input → output | Key design choices |
|---|---|---|---|
| 1 | `slm.py` | `slm.xml` → `IR` | Reuse the expat approach from `prototype/review.py`. Record whether `state` was **explicit or defaulted**, because defaults are where silent changes hide. Unknown elements raise errors with line numbers. |
| 2 | `emit.py` + `rules.json` | `IR` → `plms.cfg` + `ledger.json` | Rules are data, not code, so a reviewer can audit them. Each rule has `id`, `slm`, `qplms`, `status`, `why`, `slm_doc`, `qplms_doc`. Output is deterministic (stable ordering) so diffs are reviewable. |
| 2b | `lint.py` | `plms.cfg` → warnings | QPLMS-only traps: a failed prerequisite restarted by a dependent start; duplicate depend rejects the file; `plmsctrl` is debug-only. |
| 3 | `obligations.py` | `IR` → `obligations.json` | Obligations are written from **SLM semantics only**, never from the generated config, so the oracle is independent of the translator. Each obligation names the SLM line it comes from. |
| 4 | `target.py` | plan → `evidence/<run>/` | SSH to the guest (key auth). Each run gets fresh trace directories. Supervisors run **one at a time** on the same guest. Records guest `uname -a`, SDP version and binary hashes. A `--replay evidence/...` mode re-evaluates recorded traces without a guest (also used for the judges' "try it without a licence" path). |
| 5 | `verdict.py` | obligations + traces → verdicts | Port of `experiments/qplms-restart/check.awk`, with the client relaunch made mandatory. Observes order (TERM/START sequence), PID change and liveness. Verdict states: PASS, FAIL, EXPECTED-DIFF (the ledger says CHANGED), UNVERIFIED (no trace). |
| 6 | `report.py` | everything → HTML/JSON | A single self-contained HTML file (inline CSS/SVG, no network). Swimlane timeline per supervisor, aligned on the `RESTART` marker. |
| 7 | `assist.py` (Should) | ledger row → suggestion | Claude API. The prompt includes only the row and the cited doc excerpt. The output must cite a URL from an allowlist, or it is discarded. Labelled "hypothesis — run verify". |

### CLI
```
qshift convert slm.xml [-o plms.cfg] [--ledger ledger.json]
qshift obligations slm.xml
qshift verify slm.xml [--plms plms.cfg] --guest user@host[:port] [--op restart|kill]
qshift verify --replay evidence/<run>
qshift report evidence/<run> -o report.html
```

### Repository layout (submission repo)
```
qshift/            python package (stdlib only; optional anthropic SDK for S1)
  slm.py emit.py rules.json lint.py obligations.py target.py verdict.py report.py assist.py cli.py
fixture/           probe.sh, run-on-guest.sh (from experiments/qplms-restart)
examples/session-client/  slm.xml, expected plms.cfg, mutate.sh
evidence/          committed raw traces from real QNX 8.0 runs (this is the QNX proof for judges)
tests/             pytest on host: parse, emit golden files, obligations, verdict on recorded traces
docs/              codelab, architecture, QNX evidence index
README.md          QNX version, target, toolchain block (required by rules); 60-second quickstart
LICENSE            Apache-2.0 (visible in the GitHub About section)
```

### Why this design wins on the rubric
- **Technological Implementation:** two native QNX supervisors, driven on a real QNX 8.0 guest, with traces captured from QNX's own tools (`slmctl`, `plmsctrl`, `slog2info`, `pidin`).
- **Design:** one command per step, one report, and a replay mode so judges can try it without a licence.
- **Impact:** it de-risks moving to QNX's safety-certified launcher, which is QNX's own strategic direction.
- **Innovation & AI:** the old config acts as an executable specification, a differential check across two supervisors, and a grounded AI that can only propose, never approve.

## 2. Experience flow (the video's screens)
| # | Screen | User goal | First thing seen | Action | Empty/error state |
|---|---|---|---|---|---|
| 1 | Terminal: `qshift convert` | Get a QPLMS config | Ledger table with coloured status | — | An unknown element names its line and the doc |
| 2 | Terminal: `qshift verify` | Prove recovery | Streaming steps "SLM run… QPLMS run…" then an obligations table | — | Guest unreachable gives a clear message and suggests `--replay` |
| 3 | Editor: one-word edit | Simulate a slip | The edited line highlighted | Save | — |
| 4 | Terminal: verify again | See it caught | Red NOT EQUIVALENT naming the client PID and the line | — | — |
| 5 | Browser: `report.html` | Evidence | Two swimlane timelines, divergence in amber | Scroll to the raw logs | Missing evidence is labelled UNVERIFIED |

**Wow moment (within 30 s of the demo segment):** two timelines side by side. Under SLM the client gets TERM and comes back with a new PID. Under the mutated QPLMS config the same client sits there with its old PID after the server restarted. The text reads: "booted fine · recovered wrong".

### Visual direction
- Tone: an engineering instrument (calm, precise, trustworthy). No marketing gradients.
- Colours: ink `#0F172A` on paper `#F8FAFC`; QNX-adjacent accent teal `#0E7C86`; status colours pass `#15803D`, fail `#B42318`, changed `#B54708`.
- Type: IBM Plex Sans + IBM Plex Mono.
- Terminal output uses the same three status colours.
- Reference feel: the clarity of a Git diff and a CI run summary.

## Gate 7: GO (auto). The flow covers the demo path, and the wow lands in step 4.
