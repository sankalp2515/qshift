# QShift: submission checklist and Devpost description

- **Category:** Developer Tooling & Host Tools
- **Deadline:** 16 December 2026, 12:30 a.m. IST (15 December, 2:00 p.m. EST)
- **Internal target:** 15 December, 10:30 p.m. IST
- **Rules:** [official rules](https://qnx.devpost.com/rules) · [organizer resources](https://qnx.devpost.com/resources)

## Prepared in the repository

- [x] Working tool: `qshift/` (CLI, report, Studio, MCP server), with run instructions in [qshift/README.md](qshift/README.md).
- [x] Replay mode, so judges can run it without a QNX licence: seven recorded QNX 8.0 runs in [qshift/evidence/](qshift/evidence/README.md).
- [x] QNX evidence named by file and function: [Where QNX is used](qshift/README.md#where-qnx-is-used).
- [x] Tests: `cd qshift && python -m pytest -q`.
- [x] Codelab draft in the QNX codelabs format: [qshift/docs/codelab/qshift-slm-to-qplms.md](qshift/docs/codelab/qshift-slm-to-qplms.md).
- [x] Video script: [hack/video-script.md](hack/video-script.md).
- [x] Licence: MIT (root `LICENSE`, copyright "Sankalp Wanjari").

## Entrant and publishing steps (you)

- [ ] Join the hackathon on Devpost, signed in. For a team, attach every teammate.
- [ ] Publish a public GitHub repository with the source, run instructions and the licence. Check that GitHub detects the licence and that the CI workflow runs green.
- [ ] Publish `qshift/site/` and the codelab on GitHub Pages, then fill the repository URL in the codelab (Step 2).
- [ ] Run the replay commands below from a fresh clone.
- [ ] Record the video (under 3 minutes, English), upload it to public YouTube, and check playback while signed out.
- [ ] On Devpost: choose **Developer Tooling & Host Tools**, paste the description below, link the repository, video and Pages report, and submit. Keep the confirmation.
- [ ] Keep the repository public and free to access until judging ends (30 January 2027, 3:30 a.m. IST).

## Devpost description

### What it does

QNX has deprecated HAF and HAM in favour of QPLMS, its safety-certified process launcher, and its [migration guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) moves process launch from SLM and boot scripts to `plms`. Teams will rewrite their SLM startup configs by hand. The dangerous mistakes don't break startup. They break recovery. If one dependency says `stateless` where SLM meant `session`, the system boots cleanly, but after the server restarts, the client keeps its old process and its stale session. Nothing crashes, and the fault shows up on the bench or in the vehicle.

QShift converts an SLM config to QPLMS and then proves on a real QNX 8.0 target that recovery behaves the same:

1. **Convert.** Every QPLMS line is tied to the SLM line it came from and marked EXACT, CHANGED or UNSUPPORTED, with the QNX doc page for that rule.
2. **Derive obligations** from the SLM config alone: who is stopped, who is relaunched after whom, whose PID must survive. The converter never grades its own output.
3. **Run both supervisors on QNX 8.0.** The same probe processes run under `slm` and under `plms`. QShift restarts a component, or crashes it with `kill -9`, and checks every obligation against what each supervisor actually did. The verdict is EQUIVALENT (exit 0), NOT EQUIVALENT (exit 2, with the failing checks and trace lines) or UNVERIFIED (exit 3).

The result is a self-contained HTML report, a local workbench (`qshift studio`), a CI-ready exit code, and an MCP server that lets an AI agent repair a failing migration.

### Technological Implementation

- QShift drives QNX's own tools on a QNX 8.0.0 x86_64 guest: `slm` and `slmctl`, `plms -d` (dry run) and `plms -i`, `plmsctrl`, `pidin`, `slog2info`, and `kill -9` on the component's QNX PID. The guest runner refuses to run unless `uname -s` is QNX.
- The probe timestamps come from `clock_gettime(CLOCK_MONOTONIC)` in `fixture/qts.c`, built with `qcc -Vgcc_ntox86_64`.
- Seven recorded runs ship in the repository: restart and crash cases on three systems (session-client, a pathname-wait chain, a repair-backoff policy), each with a correct and a broken migration. Each `run.json` records the guest's `uname`, tool paths, SDP package versions (`qplms` 2.0.1.00009, `base.slm` 0.0.1.00135) and a SHA-256 for every captured file. Replays check those digests.
- Files to read: `qshift/fixture/guest-run.sh` (`run_case()`, `slm_control()`, `plms_control()`), `qshift/fixture/probe.sh`, `qshift/fixture/qts.c`, `qshift/qshift/target.py`, `qshift/qshift/rules.json`, `qshift/qshift/obligations.py`, `qshift/qshift/verdict.py`. The full list is in [Where QNX is used](qshift/README.md#where-qnx-is-used).
- We learned two things only by running on QNX 8.0: `plmsctrl` takes `-i <instance>`, and QNX `sh` aliases `stop` to `kill -STOP`. Both are handled in the code.

### Design

- One verdict sentence, then the evidence: both supervisors' traces on the same time axis with a step-by-step replay, every obligation linked to the trace lines behind it, and the SLM and QPLMS configs side by side, linked row by row through the ledger.
- The report is a single HTML file with no network access, so it can be attached to a code review or published on Pages. Studio adds a workbench: load or paste SLM, edit the QPLMS output, apply a typical migration mistake, verify on the guest with live progress, or replay a saved run.
- Replay mode means anyone can try it without a QNX licence. The codelab walks a new user from replay to a live run on their own guest.

### Potential Impact

- **Who:** QNX platform and integration engineers moving systems from SLM to QPLMS, a move QNX itself is driving. Today the migration has no SLM mapping and no way to test recovery.
- **Why a real-time foundation matters here:** on QNX, the order in which components stop and restart, and which processes keep running, is part of the system's real-time contract. A client that keeps a stale session after its server restarts is a silent fault. QShift checks that order, process identity and liveness on the real QNX kernel, with both supervisors, before the change is merged.
- **Measured on QNX:** the probe timestamps come from the QNX monotonic clock. In the crash case, the client was back 1386.3 ms after `kill -9` under SLM and 1306.6 ms under QPLMS. With a two-second repair backoff, the server came back after 2218.7 ms and 2078.3 ms, so both supervisors honoured the backoff. These were measured on a VirtualBox guest. They are shown as information, not as a performance claim. Latency bounds need target hardware.

### Innovation & AI Creativity

- **The old config is the specification.** QShift doesn't trust its own translation. It derives what recovery must look like from SLM semantics, then runs the old and the new supervisor on the same QNX kernel and compares what they did. It is differential testing of two process supervisors.
- **The agent proposes, QNX decides.** `qshift mcp` gives any MCP client (Claude Code, Codex) tools to convert, list obligations, diagnose a failure and verify on the guest. No tool lets an agent state a verdict. Only a run on QNX can say EQUIVALENT, and each config an agent submits is stored with its rationale and shown in the report as the config author. In our recorded run, a headless Claude Code agent found the two swapped dependency lines, cited SLM lines 10 and 16, fixed only those, and re-verified on the guest. When the baseline trace showed a duplicate TERM from our fixture, the agent refused to claim success.

### Try it

```sh
git clone https://github.com/sankalp2515/qshift.git
cd qshift/qshift
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated --report report.html
# NOT EQUIVALENT, exit 2
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-baseline
# EQUIVALENT, exit 0
python -m qshift studio
```

### Limits

- Probe processes stand in for real services. The supervisors and QNX are real.
- Timings come from a virtual machine and are information only.
- QShift output is migration regression evidence, not a safety-certification artefact.
- SLM's default dependency state is undocumented. QShift assumes `session`, flags it in the ledger, and the target run shows the truth.

## Video

Script and shot list: [hack/video-script.md](hack/video-script.md).
