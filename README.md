<div align="center">

# QShift

**Move a QNX 8.0 system from SLM to QPLMS, and prove on real QNX that it still recovers the same way.**

[![Tests](https://github.com/sankalp2515/qshift/actions/workflows/test.yml/badge.svg)](https://github.com/sankalp2515/qshift/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-18191b.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-18191b.svg)
![QNX SDP 8.0](https://img.shields.io/badge/QNX%20SDP-8.0-ff4a1f.svg)

[**Live site**](https://sankalp2515.github.io/qshift/) ·
[**Open a real report**](https://sankalp2515.github.io/qshift/reports/mutated.html) ·
[**Codelab**](qshift/docs/codelab/qshift-slm-to-qplms.md) ·
[**Where QNX is used**](qshift/README.md#where-qnx-is-used)

<img src="qshift/docs/img/landing-hero.jpg" alt="QShift: the recovery trace of a real QNX 8.0 run, where QPLMS never stops or relaunches the client after the server restarts" width="900">

</div>

## The problem

QNX has deprecated HAF and HAM in favour of **QPLMS**, its safety-certified process launcher, and its [migration guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) moves process launch from SLM to `plms`. Teams will rewrite their startup configs by hand.

The dangerous mistakes don't break startup. They break **recovery**. Write `stateless` where SLM meant `session`, and the system boots cleanly. After the server restarts, the client keeps its old process and its dead session. Nothing crashes, and the fault turns up on the bench or in the vehicle.

## What QShift does

- **Converts** an SLM config to QPLMS. Every generated line is tied to its SLM source and marked EXACT, CHANGED or UNSUPPORTED, with the QNX doc page for that rule.
- **Derives recovery checks from SLM alone.** It works out who must be stopped and who must be relaunched after whom, and whose PID must survive. The converter never grades its own output.
- **Runs both supervisors on a real QNX 8.0 target.** The same probe processes run under `slm` and then under `plms`. QShift restarts a component or crashes it with `kill -9`, and checks every obligation against what QNX recorded.
- **Gives a verdict you can gate on.** EQUIVALENT exits 0, NOT EQUIVALENT exits 2, UNVERIFIED exits 3.
- **Writes a report you can attach to a review.** It is one self-contained HTML file: both traces on one axis, every check linked to its trace line, the SLM and QPLMS configs side by side, and SHA-256 digests for the evidence.
- **Lets AI agents repair a migration safely.** `qshift mcp` gives Claude Code or Codex tools to convert, diagnose and verify. Only a run on QNX can say EQUIVALENT.

<div align="center">
<img src="qshift/docs/img/report-window.jpg" alt="The QShift report: seven recorded runs, and the open run failing checks O4, O5 and O6 under QPLMS" width="900">
</div>

## Try it in one minute, without QNX

Seven runs recorded on a QNX 8.0 guest ship with the repository. Replaying them needs only Python 3.10 or newer:

```sh
git clone https://github.com/sankalp2515/qshift.git
cd qshift/qshift
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated --report report.html
# NOT EQUIVALENT: after restart(server), QPLMS kept client's old process (O4, O5, O6 fail). Exit code 2.
python -m qshift studio
# the local workbench, in your browser
```

With your own QNX 8.0 guest (setup in [`qshift/guest/README.md`](qshift/guest/README.md)):

```sh
python -m qshift verify examples/session-client/slm.xml --guest qshift-qnx --report report.html
python -m qshift verify examples/session-client/slm.xml --guest qshift-qnx --op kill
```

## How it works

```mermaid
flowchart LR
  A[SLM config] --> B[convert<br/>rules.json + QNX docs]
  A --> C[obligations<br/>from SLM semantics only]
  B --> D[QPLMS config]
  A --> E[(QNX 8.0 target)]
  D --> E
  E -->|slm trace| F[verdict]
  E -->|plms trace| F
  C --> F
  F --> G[report.html · exit 0 / 2 / 3]
```

The oracle is independent of the translator. If the converter is wrong, the checks still come from the original SLM config, and the target run shows the difference.

## Proven on QNX 8.0

| Run | Operation | Result |
|---|---|---|
| [Session client, as generated](https://sankalp2515.github.io/qshift/reports/baseline.html) | `restart(server)` | EQUIVALENT, 7 of 7 |
| [Session client, one-word mistake](https://sankalp2515.github.io/qshift/reports/mutated.html) | `restart(server)` | NOT EQUIVALENT, O4 O5 O6 |
| [Session client, crash](https://sankalp2515.github.io/qshift/reports/kill-baseline.html) | `kill -9` server | EQUIVALENT, 7 of 7 |
| [Pathname chain, as generated](https://sankalp2515.github.io/qshift/reports/pathname-chain-baseline.html) | `restart(driver)` | EQUIVALENT, 9 of 9 |
| [Pathname chain, one-word mistake](https://sankalp2515.github.io/qshift/reports/pathname-chain-mutated.html) | `restart(driver)` | NOT EQUIVALENT, O4 to O9 |
| [Repair backoff, as generated](https://sankalp2515.github.io/qshift/reports/repair-backoff-baseline.html) | `kill -9` server | EQUIVALENT, 7 of 7 |
| [Repair backoff, repair set to NONE](https://sankalp2515.github.io/qshift/reports/repair-backoff-mutated.html) | `kill -9` server | NOT EQUIVALENT, O3 to O6 |

Each run records the guest's `uname` (`QNX qshift 8.0.0 x86pc x86_64`), the SDP package versions (`qplms` 2.0.1.00009, `base.slm` 0.0.1.00135) and a SHA-256 for every captured file. A replay re-checks every digest.

**QNX tools driven:** `slm`, `slmctl`, `plms` (dry run and launch), `plmsctrl`, `pidin`, `slog2info`, `kill -9`. The probe's timestamps come from `clock_gettime(CLOCK_MONOTONIC)` in [`qshift/fixture/qts.c`](qshift/fixture/qts.c), built with `qcc`. The full list, with every file and function, is in [Where QNX is used](qshift/README.md#where-qnx-is-used).

## AI agents: the agent proposes, QNX decides

```sh
cd qshift && python -m qshift mcp --guest qshift-qnx   # MCP over stdio; .mcp.json registers it for Claude Code
```

The tools are `qshift_convert`, `qshift_obligations`, `qshift_diagnose`, `qshift_runs` and `qshift_verify`. No tool lets an agent state a verdict. Each config an agent submits is stored with its rationale, and the report names the agent as the author. [`qshift/scripts/agent-demo/`](qshift/scripts/agent-demo) holds two real headless Claude Code runs. In the accepted run (`transcript-accepted.jsonl`), the agent verified the hand-migrated config on the guest (NOT EQUIVALENT: O4 to O7), changed exactly the two swapped dependency lines, citing SLM lines 10 and 16, and re-verified: EQUIVALENT, 7 of 7 under both supervisors. In an earlier run, the guest's baseline trace had a fixture glitch, and the agent refused to claim success.

## Repository

| Path | What it is |
|---|---|
| [`qshift/`](qshift/README.md) | The tool: CLI, report, Studio, MCP server, QNX fixture, tests |
| [`qshift/evidence/`](qshift/evidence/README.md) | The seven recorded QNX 8.0 runs |
| [`qshift/site/`](qshift/site) | The landing page and one report per run (GitHub Pages) |
| [`qshift/docs/codelab/`](qshift/docs/codelab/qshift-slm-to-qplms.md) | A step-by-step codelab |
| `hack/` | Our hackathon working notes: research, decisions, pitch |
| `docs/`, `experiments/`, `qnx-hackathon/` | Earlier exploration before QShift; not part of the submission |

## Limits, said plainly

- Probe processes stand in for real services. The supervisors, the kernel and the PIDs are real QNX.
- Recovery times come from the QNX monotonic clock and are shown for information. The verdict rests on order, PIDs and liveness. A virtual machine isn't a latency bound.
- The report is migration regression evidence, not a safety-certification artefact.
- SLM's default dependency state is undocumented. QShift assumes `session`, flags it in the ledger, and the target run shows the truth.

## License

[MIT](LICENSE) © 2026 Sankalp Wanjari. Built for the QNX Global Hackathon 2026, Developer Tooling & Host Tools. QNX, QPLMS and SLM are names of their owner.
