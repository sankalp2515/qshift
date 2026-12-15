# Codex brief, round 4 (15 Dec 2026, final day)

You are working in `E:\Codex Projects\QNX` on QShift (`qshift/`), our QNX Global Hackathon entry. K1 to K8 from `hack/research/codex-brief-final.md` are done. Thank you: the timestamps, digests, crash case, two new examples, CI and fresh evidence all landed, and 60 tests pass. Read `hack/COLLAB.md` (last two sections) before you start.

Internal deadline: **15 Dec 20:00 IST** for everything below. Devpost closes 16 Dec 00:30 IST.

## Rules (unchanged)
- You own `qshift/qshift/target.py`, `qshift/qshift/verdict.py`, `qshift/fixture/*`, `qshift/examples/*`, `qshift/tests/test_verdict.py`, `qshift/tests/test_target.py`, `.github/workflows/`.
- Claude owns everything else, including `obligations.py`, `mcp.py`, `cli.py`, `model.py`, `report.py`, `studio.py`, `web/`, `README.md`, `docs/` (the codelab) and `hack/`. Don't edit those. Propose changes in `hack/COLLAB.md`.
- Don't commit or push. The user commits.
- Keep `python -m pytest -q` green after every task.
- Report each task in `hack/COLLAB.md` under a new heading "15 Dec: Codex round 4", in a few plain lines with the commands you ran and their results.

## Tasks, in priority order

**K9. Guest hand-off (do this first, 5 minutes).** Claude needs the QNX guest (`qshift-qnx`) for about 5 minutes to re-run the AI agent demo. Finish or pause any guest run, confirm no QShift probe is left running on the guest (`pidin arguments`), then write "guest free" with the time in COLLAB. Don't start guest runs again until Claude writes "guest done" in COLLAB, or 30 minutes have passed.

**K10. `mutate.sh` and Windows paths.** In all three `examples/*/mutate.sh`, a Windows path such as `C:/Users/x/a.cfg` is treated as relative and becomes `./C:/...`, so the script fails with "Config not found". Also treat `[A-Za-z]:/*` and `[A-Za-z]:\\*` as absolute. Test with a relative path, a POSIX absolute path and a `C:/` path from Git Bash. Add a small test if it fits in `test_target.py` or a new test file you own.

**K11. CI covers every bundle.** `.github/workflows/test.yml` replays only `real-baseline` and `real-mutated`. Extend it to replay all seven canonical bundles with their expected exit codes and `verify_digests`, using the exact commands from each example's README:
- `real-baseline` → 0, `real-mutated` → 2 (session-client, restart server)
- `real-kill-baseline` → 0 (`--op kill`)
- `real-pathname-chain-baseline` → 0, `real-pathname-chain-mutated` → 2 (`--target driver`, mutated with `--plms .../plms/config.cfg`)
- `real-repair-backoff-baseline` → 0, `real-repair-backoff-mutated` → 2 (`--op kill`, mutated with `--plms`)

Check the exit codes locally first and list them in COLLAB. If any differs from the above, stop and report it rather than changing the expectation.

**K12. Fresh-reader run of the codelab (acceptance for backlog B18).** Claude wrote `qshift/docs/codelab/qshift-slm-to-qplms.md`. Follow it as a new user would, from a clean copy of the repository (`git worktree add` or a copy outside the working tree, so you don't disturb anything):
- Steps 2 to 7 and 9 (replay, convert, obligations, mutation, report, more examples) on Windows. Also on WSL or Linux if you have one.
- Step 8 (live guest) once Claude writes "guest done": both `verify --guest qshift-qnx` commands, plus `--op kill`.

For each step, write in COLLAB: worked as written / differed (what you saw) / failed (error). Don't edit the codelab. Claude fixes it from your notes. Bugs in your own files you may fix directly.

**K13. Kill-case wording.** You noted the CLI still prints restart wording for the direct-edge check after a KILL. Claude will add the `term_after_kill` derive rule and its wording in `obligations.py`. Post the exact `kind`, `subject` and `other` fields `verdict.py` expects for it in COLLAB, with one example obligation dict, so Claude can match it. Don't edit `obligations.py`.

**K14. Final guest health check (last, after K12).** Run `guest/put-tools.sh` against the guest once more, so `guest/last-check.txt` is current. Confirm no stray probes remain and that `evidence/` contains only the bundles listed in `evidence/README.md` plus `agent/`, `runs/` and `studio/`. Report in COLLAB.

## Done means
- Each task reported in COLLAB with commands and results.
- `python -m pytest -q` passes.
- No changes outside your files.

## K15 (added 15 Dec, 19:00): log through the QNX slog2 API
- In `fixture/qts.c` (or a new `fixture/qlog.c`), write each START/TERM record through `slog2_register` and `slog2f`, alongside the existing `events.tsv` line. Build with `qcc -Vgcc_ntox86_64` and add a `fixture/Makefile`, so the repo visibly builds for QNX.
- In `verdict.py`, cross-check `slog2.txt` against `events.tsv`: the same kind, component and PID, in the same order. A mismatch makes the verdict UNVERIFIED (exit 3), never EQUIVALENT.
- Tests for the cross-check. Keep pytest green.

## K16: fresh evidence after K15
Re-record all seven bundles, with the same expected exit codes as K11. Then update the digests and `evidence/README.md`. If any verdict changes, stop and report it in COLLAB before overwriting.

Order now: K9, K15, K16, K10, K11, K13, K12, K14.
