# Codex brief: final sprint backend (14–15 Dec 2026)

Read first: `hack/10-final-sprint.md` (audit and contracts), `qshift/docs/CONTRACTS.md`, `hack/COLLAB.md` (last two entries: I edited `probe.sh` and `guest-run.sh` to get the first real run; please review).

Claude is building the UI (report v2 and `qshift studio`) in `report.py`, `cli.py`, a new `model.py`, a new `studio/` package and `web/` assets. Please don't edit those. Your files: `target.py`, `verdict.py`, `fixture/*`, `examples/*`, `tests/test_verdict.py`, `tests/test_target.py`, a new `.github/workflows/`. Ask in `hack/COLLAB.md` for anything else.

Ground rules: no commits, no pushes, no accounts. The QNX guest is running now: `ssh qshift-qnx` (alias in `~/.ssh/config`; VirtualBox NAT 127.0.0.1:2222, key `~/.ssh/qshift_qnx`, ciphers pinned). SDP at `D:\qnx800`. `guest/put-tools.sh` reinstalls the tools if the guest is rebuilt. Keep the existing tests green (`python -m pytest qshift/tests -q`, 24 today).

## Tasks, in priority order

**K1. Timestamps (contract 1).** Add a tiny C helper `fixture/qts.c` that prints `CLOCK_MONOTONIC` in milliseconds with 3 decimals. Build it with the SDP's `qcc -Vgcc_ntox86_64` (document the exact command in `fixture/README.md`; ship the source, build on the host in `target.py` if `qcc` is on PATH, else fall back to no timestamps). `probe.sh` appends the 4th column when the helper is present; `guest-run.sh` stamps the marker line. Readers must accept 3 or 4 columns (`verdict.py`). This also closes B04's "qcc hello".

**K2. Progress stages (contract 2).** `guest-run.sh` prints `@@QSHIFT stage <name> <detail>`; `target.run(..., progress=None)` streams ssh stdout (Popen, line by line) and calls `progress(stage, detail)`. Keep the 180 s timeout semantics. Unit-test with a mocked ssh.

**K3. Host SDP facts and file digests (contracts 3 and 4).** Fill `run.json.host` from `QNX_SDP` (or `--sdp` / env) and package metadata (`D:\qnx800\.packages\...` or `qconfig`), and `run.json.files` with sha256 of every captured file. Add `verdict.verify_digests(evidence_dir) -> list[str]` (empty list = intact) so the report can show "evidence intact".

**K4. SSH_EXTRA.** Append `SSH_EXTRA` (split on spaces) to ssh and scp options (same name as `put-tools.sh`).

**K5. B16 crash operation.** On the guest, find out what SLM and QPLMS actually do on `kill -9 server` with the session-client example (does SLM repair the server and stop/relaunch session dependents? does QPLMS `recovery` do the same?). Record the observed sequences in COLLAB.md first. Then: `guest-run.sh` and `target.run` accept `op=kill`, the marker line is `KILL`, and `verdict.py` evaluates existing kinds after a KILL marker (`term_before` may need a "TERM or killed" variant: propose the kind in COLLAB and Claude adds the derive rule in `obligations.py`). Save evidence as `qshift/evidence/real-kill-baseline/`.

**K6. B19 two more examples**, each with `slm.xml`, `README.md` (what it shows), and a mutation script, each verified on the guest with evidence saved under `qshift/evidence/`: (a) a three-level chain `driver → server → client` with a pathname wait; (b) a repair/backoff case. If a case can't be made equivalent, record why; an honest NOT EQUIVALENT with an explanation is a fine example.

**K7. CI.** `.github/workflows/test.yml`: Python 3.10 and 3.12 on ubuntu-latest and windows-latest; run pytest and both `--replay` verdicts (expect exit 0 for `real-baseline`, 2 for `real-mutated`).

**K8. After K1–K3: fresh real evidence.** Re-run baseline and mutated 3× each on the guest with timestamps, progress and digests; replace `qshift/evidence/real-baseline` and `real-mutated` with one of each (keep the others under `qshift/evidence/runs/`), update `qshift/evidence/README.md`.

Report each task in `hack/COLLAB.md` as you finish it (what changed, test count, any guest finding). If a contract doesn't fit what the guest allows, say so there before changing it.
