# QShift

**Move from SLM to QNX's safety-certified launcher, and prove your system still heals the same way.**

QShift converts a QNX **SLM** (System Launch and Monitor) startup configuration to **QPLMS** (`plms`, the Process Launch and Monitor Service in QNX SDP 8.0). Every generated line is tied back to its SLM source as EXACT, CHANGED or UNSUPPORTED, with a link to the QNX docs. Then QShift **runs both configs on a real QNX 8.0 target**: the same probe processes under `slm` and under `plms`, the same operation (restart a component, or crash it with `kill -9`), and a comparison of what each supervisor actually did against obligations derived only from the SLM config.

| Verdict | Meaning | Exit code |
|---|---|---|
| EQUIVALENT | Every recovery obligation passes under both supervisors | 0 |
| NOT EQUIVALENT | QShift names the obligations that differ and the trace lines that show it | 2 |
| UNVERIFIED | No trace was captured, so QShift gives no verdict | 3 |

## Try it without QNX

Real traces captured on a QNX 8.0 guest ship in `evidence/`. Replaying them needs only Python 3.10+:

```sh
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated --report report.html
# NOT EQUIVALENT: after restart(server), QPLMS kept client's old process (O4, O5, O6 fail). Exit code 2.
python -m qshift studio            # the local workbench, opens in your browser
```

## QNX environment (as used for the evidence in this repo)

| Item | Value |
|---|---|
| QNX version | QNX SDP 8.0 (qconfig 8.0.0) |
| QNX packages | `qplms` and `qplms.utils` 2.0.1.00009; `base.slm` 0.0.1.00135 |
| Target | QNX 8.0.0 x86_64 guest built with `mkqnximage --type=vbox`, run in VirtualBox 7.2.22 (QEMU and VMware routes in `guest/README.md`) |
| Toolchain | Python 3.10+ standard library on the host; POSIX `sh` fixture on the target |
| QNX services exercised | `slm`, `slmctl`, `plms`, `plmsctrl`, `slog2info` |
| Evidence | Seven bundles in `evidence/` (see `evidence/README.md`): restart and crash cases on three example systems. plus the accepted agent repair pair in `evidence/agent/` |

## Why QNX, and why recovery order matters

On QNX, the order in which components stop and restart, and which processes keep running, is part of the system's real-time contract. QShift checks that order, process identity and liveness on the real QNX kernel, under both supervisors. A client that keeps a stale session after its server restarts is a silent fault: nothing crashes, and it surfaces on the bench or in the vehicle. QShift finds it before the change is merged.

The probe timestamps come from the QNX monotonic clock, so each report also shows the time from the operation to the last restart under each supervisor. In the crash case (`evidence/real-kill-baseline`), the client was back 1386.3 ms after `kill -9` under SLM and 1306.6 ms under QPLMS. With a two-second repair backoff (`evidence/real-repair-backoff-baseline`), the server came back after 2218.7 ms and 2078.3 ms, so both supervisors honoured the backoff. These times come from a VirtualBox guest: they are information, not a performance claim, and QShift does not pass or fail on them.

## Where QNX is used

QShift's verdict comes from QNX itself: both supervisors run on a QNX 8.0 target and QShift reads what they did. This table lists every place the code touches QNX, so a reviewer can check each one.

| What happens on QNX | Where in the code |
|---|---|
| The runner refuses to produce evidence on anything but QNX, and checks that `slm`, `slmctl`, `plms`, `plmsctrl` and `pidin` exist | `fixture/guest-run.sh`, top of the script (`uname -s` must be `QNX`) |
| SLM starts the system: `slm -n <path> -s all -x all -v -V <config.xml>` | `fixture/guest-run.sh`, `run_case()` |
| QPLMS checks the generated config first (`plms -d <config.cfg>`, a dry run), then starts it: `plms -i <instance> -D term_timeout=3000 -v -s all <config.cfg>` | `fixture/guest-run.sh`, `run_case()` |
| The operation and the snapshots go through each supervisor's own control tool: `slmctl -n <path> "restart server"` / `listall`, `plmsctrl -i <instance> restart server` / `listall`. The crash case sends `kill -9` to the component's QNX PID instead, and `kill -0` checks afterwards which PIDs are still alive | `fixture/guest-run.sh`, `slm_control()`, `plms_control()`, `run_case()` |
| Orderly shutdown and clean-up between cases: `slmctl "stop <comp>"` in reverse order, `plmsctrl -i <instance> shutdown`, `pidin arguments` to find any probe left behind | `fixture/guest-run.sh`, `stop_supervisor()`, `cleanup()` |
| System log captured after each case: `slog2info` | `fixture/guest-run.sh`, end of `run_case()` → `slm/slog2.txt`, `plms/slog2.txt` |
| Probe processes record `START` and `TERM` with their QNX PIDs, handling the supervisor's SIGTERM | `fixture/probe.sh`, `record()`, `on_term()` |
| Native QNX logging and timestamps: the probe helper writes each START/TERM to the QNX system log with `slog2_register`/`slog2f` and stamps it with `clock_gettime(CLOCK_MONOTONIC)`; built with `qcc -Vgcc_ntox86_64 … -l slog2` | `fixture/qts.c`, `fixture/Makefile` |
| The verdict cross-checks the QNX log: `slog2` records must match the probe trace (kind, component, PID, order), else UNVERIFIED | `qshift/verdict.py` `_check_slog2()` |
| Host side: copy the fixture over ssh/scp, stream its progress, fetch the evidence back, and record the guest's `uname -a`, tool paths and the SDP package versions (`qplms`, `qplms.utils`, `base.slm`) | `qshift/target.py`, `run()`, `_read_guest()`, `_host_facts()` |
| QPLMS config syntax and semantics, one rule per SLM element, each citing the QNX docs page it follows | `qshift/rules.json`, `qshift/emit.py` `convert()` |
| SLM recovery semantics (session dependents are stopped and relaunched, stateless ones keep their process) | `qshift/obligations.py` `derive()` |
| Building a QNX 8.0 guest and installing QPLMS on it (the `mkqnximage` image has no `plms`, so `plms`, `plmsctrl` and `libplms.so.1` are copied from the SDP) | `guest/build-qemu.sh`, `guest/put-tools.sh`, `guest/README.md` |
| Proof of where each run happened: guest `uname`, tool paths, SDP package versions and a SHA-256 for every captured file | `evidence/*/run.json` (for example `evidence/real-baseline/run.json`: `QNX qshift 8.0.0 2026/10/30-09:10:05EDT x86pc x86_64`) |

Two things we learned only by running on QNX 8.0, both now in the code:
- This `plmsctrl` takes `-i <instance>` to address a named QPLMS instance (comment in `stop_supervisor()`).
- QNX's `sh` aliases `stop` to `kill -STOP`, so the probe's handler is called `on_term` (comment in `fixture/probe.sh`).

## Commands

```sh
pip install -e .                                   # optional: gives you a `qshift` command
qshift convert examples/session-client/slm.xml      # QPLMS config + ledger
qshift obligations examples/session-client/slm.xml  # recovery obligations, from SLM semantics only
qshift verify examples/session-client/slm.xml --guest qshift-qnx --report report.html   # run on a QNX guest
qshift verify examples/session-client/slm.xml --replay evidence/real-baseline --json    # verdict for CI
qshift report evidence/real-mutated -o report.html  # rebuild a report from any evidence bundle
qshift studio --guest qshift-qnx                    # local workbench
qshift mcp --guest qshift-qnx                       # tools for AI agents (MCP over stdio)
```

The whole demo (convert, obligations, a typical migration mistake, both verifies on the guest) runs in about 40 seconds:

```powershell
powershell -File scripts/demo.ps1            # live on the guest; add -Replay to use the bundled evidence
python scripts/build_site.py                 # site/reports/: a report for each of the 7 recorded runs (site/index.html is the landing page)
```

`--guest` takes `user@host` or an `~/.ssh/config` alias. Setting up a guest: `guest/README.md`.

## The report and Studio

- **Report** (`--report`): one self-contained HTML file. No network, no server: attach it to a review or publish it. It shows the verdict in one sentence, both supervisors' traces on the same scale with a step-by-step replay, every obligation with the trace lines behind it, the SLM-to-QPLMS mapping line by line, and the raw evidence.
- **Studio** (`qshift studio`): the same views plus a workbench. Load an example or paste your SLM config, read the converted QPLMS config, edit it or apply a typical migration mistake, then verify on your guest with live progress, or replay a saved run. Studio listens on 127.0.0.1 only and requires a per-launch token on every API call.

## AI agents: the agent proposes, QNX decides

`qshift mcp` serves QShift to any MCP client (Claude Code, Codex, ...) over stdio. `.mcp.json` in this folder registers it for Claude Code. Tools:

| Tool | What it does |
|---|---|
| `qshift_convert` | SLM XML → QPLMS config + ledger, each row citing the QNX docs |
| `qshift_obligations` | The recovery checks derived from the SLM config, with their SLM lines |
| `qshift_diagnose` | Why a run failed: failing checks, what the trace showed, and the config line that disagrees with the SLM original |
| `qshift_runs` | Recorded runs and their verdicts |
| `qshift_verify` | Runs both supervisors on the QNX 8.0 guest and judges every check. Needs a rationale |

The guardrails are in code, not in a prompt:
- No tool lets an agent state or override a verdict. "Equivalent" comes only from the traces captured on QNX.
- The guest and evidence folder are fixed when the server starts, so an agent can't aim the harness at another host.
- Each submitted config is stored with the agent's name and rationale (`agent.json`), and the report shows it under "Config author".

Try it: `scripts/agent-demo/` holds a hand-migrated config with two swapped dependency states and the task given to the agent (`task.md`). `transcript-accepted.jsonl` is a real headless Claude Code run against the guest: NOT EQUIVALENT, the two lines fixed with SLM lines 10 and 16 cited, then EQUIVALENT, 7 of 7 (`evidence/agent/20261215T151611Z`).

Live runs build the QNX probe helper with `qcc`, so start Studio, `verify --guest` and `qshift mcp` from a shell with the QNX SDP environment set (`qnxsdp-env.bat` or `source qnxsdp-env.sh`).

## How it works

1. `slm.py` parses the SLM XML into an IR, keeping line numbers and whether each dependency's `state` was written or left out.
2. `emit.py` and `rules.json` emit the QPLMS config and the ledger.
3. `obligations.py` derives recovery obligations **from SLM semantics only** (session dependents are stopped first and relaunched after their prerequisite; stateless dependents keep their process), so the oracle is independent of the translator.
4. `target.py` and `fixture/guest-run.sh` run both supervisors on the guest and collect events, `listall` snapshots and logs.
5. `verdict.py` checks every obligation on each trace.
6. `model.py` builds one view model; `report.py` and `studio.py` render it with the UI in `qshift/ui/app.html` (source in `web/`, Svelte 5; `cd web && npm ci && npm run build` rebuilds it).

Tests: `python -m pytest -q`.

## Limits (said plainly)

- Probe processes stand in for real services. The supervisors and QNX are real.
- The verdict rests on order, PIDs and liveness. Recovery times are measured with the QNX clock but only reported: on a virtual machine they are not a latency bound, and latency bounds need target hardware.
- QShift output is migration regression evidence, **not** a safety-certification artefact.
- SLM's default dependency state (when `state` is omitted) isn't documented. QShift assumes `session`, flags it in the ledger, and the target run shows the truth.

Built for the QNX Global Hackathon 2026 (Developer Tooling & Host Tools). MIT licence: see [`../LICENSE`](../LICENSE).
