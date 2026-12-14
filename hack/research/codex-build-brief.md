# Build brief for Codex: QShift target harness and verdict engine (14 Dec 2026, ~05:00 IST)

Consensus is C, "QShift" (see `hack/COLLAB.md`, `hack/06-scope.md`, `hack/07-design.md`). The user is asleep, so build the host-side pieces you own now. No QNX guest exists yet. The user installs the SDP in the morning.

Project root: `qshift/` (inside this repo). Interfaces: **`qshift/docs/CONTRACTS.md` is binding.** Claude is building `slm.py`, `emit.py`, `rules.json`, `obligations.py`, `report.py` and `cli.py` in parallel. Don't touch those files.

## You own
1. `qshift/fixture/probe.sh`: copy from `experiments/qplms-restart/probe.sh` (keep the format).
2. `qshift/fixture/guest-run.sh`: a POSIX sh script that runs **on the QNX guest**. Given a run directory containing `slm/config.xml` and `plms/config.cfg` (configs reference the probe via a `@FIXTURE@` placeholder that the script substitutes with its real path), it:
   - runs SLM first: start `slm` on the XML (check the flags in the slm docs: `https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html`, and slmctl: `.../topic/s/slmctl.html`; save the raw text to `hack/research/` if useful), waits for 3 STARTs, snapshots `slmctl` status to before.txt, appends `RESTART`, runs the restart (`restart -s server` per Codex r3, or the documented equivalent), waits, snapshots after.txt, writes liveness.txt, collects `slog2info` if present, then stops SLM cleanly;
   - then does the same with `plms`/`plmsctrl` (reuse `experiments/qplms-restart/run.sh` logic: named instance, `-D term_timeout`, `wait_for_starts`, shutdown and unmount wait);
   - writes `uname -a`, `command -v slm slmctl plms plmsctrl` and the SDP version if discoverable to `guest.txt`;
   - fails loudly, without writing fake evidence, when not on QNX or when a tool is missing.
   Mark every step whose flag you could not verify in the docs with a `# VERIFY-ON-GUEST:` comment.
3. `qshift/qshift/target.py`: host orchestrator. `run(evidence_dir, slm_xml_text, plms_cfg_text, guest="user@host", port=2222, key=None, op="restart")`. It creates the evidence layout from CONTRACTS.md, uploads the fixture and configs via `scp`, runs `guest-run.sh` via `ssh`, downloads the results and writes `run.json`. Use `subprocess` with list args (no shell strings), timeouts and clear errors ("guest unreachable: try --replay").
4. `qshift/qshift/verdict.py`: `evaluate(obligations, evidence_dir)` per CONTRACTS.md, implementing all five obligation kinds. This is a careful port of `check.awk`, with the relaunch made mandatory.
5. `qshift/tests/test_verdict.py` (pytest): synthetic traces, **flagged `"synthetic": true`**, for:
   (a) session baseline: both supervisors PASS → equivalent true;
   (b) QPLMS mutated to stateless: client untouched → O-relaunched FAIL under plms → equivalent false, with a reason naming the kept pid;
   (c) a missing plms trace → equivalent null;
   (d) a malformed trace line → a clear error.
   Put fixtures under `qshift/tests/data/`.
6. `qshift/examples/session-client/slm.xml`: the three-component example from Codex r3. `server` has a pathname wait on `@FIXTURE_DIR@/server.ready`; `client` is `<SLM:depend state="session">server</SLM:depend>`; `control` is `state="stateless"`; each command is `/bin/sh` with args `@FIXTURE@ <name> @TRACE@ @READY@`. Also write `mutate.sh`, which changes only the client edge in a generated `plms.cfg` from `server:session` to `server:stateless` (sed, POSIX).

## Rules
- Run `python -m pytest qshift/tests -q` and make it pass before you finish (pytest is available? If not, use `unittest` and say so).
- No network calls except web docs. No commits. No accounts. Don't edit Claude's files or anything under `hack/` except appending to `hack/COLLAB.md`.
- Finish by appending a "Codex build report" entry to `hack/COLLAB.md`: what is done, what is unverified until the guest exists (the VERIFY-ON-GUEST list), and the test result.
