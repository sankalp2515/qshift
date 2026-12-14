# QShift

**Move from SLM to QNX's safety-certified launcher, and prove your system still heals the same way.**

QShift converts a QNX **SLM** (System Launch and Monitor) startup configuration to **QPLMS** (`plms`, the Process Launch and Monitor Service in QNX SDP 8.0). Every generated line is tied back to its SLM source as EXACT, CHANGED or UNSUPPORTED, with a link to the QNX docs. Then QShift **runs both configs on a real QNX 8.0 target**: the same probe processes under `slm` and under `plms`, the same operation (restart a component), and a comparison of what each supervisor actually did against obligations derived only from the SLM config.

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
| Evidence | `evidence/real-baseline/` (EQUIVALENT, 3 of 3 runs), `evidence/real-mutated/` (NOT EQUIVALENT, 3 of 3 runs) |

## Commands

```sh
pip install -e .                                   # optional: gives you a `qshift` command
qshift convert examples/session-client/slm.xml      # QPLMS config + ledger
qshift obligations examples/session-client/slm.xml  # recovery obligations, from SLM semantics only
qshift verify examples/session-client/slm.xml --guest qshift-qnx --report report.html   # run on a QNX guest
qshift verify examples/session-client/slm.xml --replay evidence/real-baseline --json    # verdict for CI
qshift report evidence/real-mutated -o report.html  # rebuild a report from any evidence bundle
qshift studio --guest qshift-qnx                    # local workbench
```

The whole demo (convert, obligations, a typical migration mistake, both verifies on the guest) runs in about 40 seconds:

```powershell
powershell -File scripts/demo.ps1            # live on the guest; add -Replay to use the bundled evidence
python scripts/build_site.py                 # site/: both real reports for GitHub Pages
```

`--guest` takes `user@host` or an `~/.ssh/config` alias. Setting up a guest: `guest/README.md`.

## The report and Studio

- **Report** (`--report`): one self-contained HTML file. No network, no server: attach it to a review or publish it. It shows the verdict in one sentence, both supervisors' traces on the same scale with a step-by-step replay, every obligation with the trace lines behind it, the SLM-to-QPLMS mapping line by line, and the raw evidence.
- **Studio** (`qshift studio`): the same views plus a workbench. Load an example or paste your SLM config, read the converted QPLMS config, edit it or apply a typical migration mistake, then verify on your guest with live progress, or replay a saved run. Studio listens on 127.0.0.1 only and requires a per-launch token on every API call.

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
- QShift checks order, PIDs and liveness. It does not judge timing: a virtual machine is not a real-time measurement environment.
- QShift output is migration regression evidence, **not** a safety-certification artefact.
- SLM's default dependency state (when `state` is omitted) isn't documented. QShift assumes `session`, flags it in the ledger, and the target run shows the truth.

Built for the QNX Global Hackathon 2026 (Developer Tooling & Host Tools).
