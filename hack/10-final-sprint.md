# Final sprint: audit and plan (14 Dec 2026, evening)

Goal: compete for the Grand Prize / Developer Tooling win, not just submit. 30 working hours, two builders: Claude (UI, host tool, docs) and Codex (target side, verdict, examples, CI).

## 1. Audit: what a first-prize judge would mark down today

Scored against the four equal criteria (Tech, Design, Impact, Innovation) and the pass/fail QNX screen.

| # | Gap | Criterion hit | Fix | Owner |
|---|---|---|---|---|
| A1 | The verdict is a table of IDs ("O4 FAIL"). A judge can't *see* the divergence in 5 seconds of video | Design, Impact | Report v2: a dual-lane "recovery scope" replaying both traces event by event, with the divergence highlighted, plus a plain-English verdict sentence | Claude |
| A2 | No product surface: everything is terminal commands | Design ("feels complete") | `qshift studio`: local workbench (convert → edit → verify on guest or replay → report), standard library only, localhost only | Claude |
| A3 | Traces have event order but no time. "How long was the client down?" has no answer | Tech, Impact | Monotonic timestamps per event from a tiny C helper built with `qcc` (also closes B04's "qcc hello") | Codex |
| A4 | `run.json` has `guest.sdp: null` | Tech (QNX viability proof) | Host-side SDP facts: `QNX_SDP` path, `qconfig` version, qplms package version | Codex |
| A5 | Only `restart` is exercised. A crash (`kill -9`) is what recovery is really for | Tech, Innovation | B16: `kill` operation end to end (fixture, guest experiment, verdict kinds) | Codex (obligation rules with Claude) |
| A6 | One example only | Impact (generality) | B19: two more examples (a chain with a pathname wait, a repair/backoff case), each verified on the guest | Codex |
| A7 | No progress during a 60–90 s guest run: the CLI and Studio look frozen | Design | Stage markers from `guest-run.sh`, streamed by `target.run(progress=...)` | Codex (contract below) |
| A8 | README is out of date (says "pending", points at synthetic replay) | Viability screen, Design | Rewrite README with real environment, quick start, screenshots; add `pyproject.toml` so `pip install -e .` gives a `qshift` command | Claude |
| A9 | Evidence has no integrity data: a sceptic can say "you edited the trace" | Tech, trust | `run.json.files`: sha256 of every captured file, written at capture time; report shows and re-checks them | Codex writes, Claude displays |
| A10 | No CI: "does it work on a clean machine?" | Tech | GitHub Actions: tests + both `--replay` verdicts on Ubuntu and Windows | Codex |
| A11 | No machine-readable verdict on stdout for CI users | Impact | `qshift verify --json` | Claude |
| A12 | No page a judge can open without installing anything | Design, Impact | GitHub Pages site: landing page + the real reports (they are self-contained HTML) as the Devpost "Try it out" link | Claude |

Not doing (and why): a 3D or WebGL scene (QNX engineers would read it as decoration; it adds no proof), a VS Code extension (the QNX Toolkit integration is real value but a second UI surface splits our 30 hours; noted as roadmap), a hosted backend (needs a QNX target per user; the tool is local by design).

## 2. Contracts the UI needs from the backend (all backwards compatible)

1. **Timestamps.** `events.tsv` lines may carry a 4th column: monotonic milliseconds as a decimal (`START\tserver\t31035467\t1234567.125`). The marker line may carry it too (`RESTART\t\t\t1234890.500`). Readers accept 3 or 4 columns. `verdict.py` ignores time.
2. **Progress.** `target.run(..., progress=None)`; when given, it is called as `progress(stage: str, detail: str)` for each stage. `guest-run.sh` prints lines `@@QSHIFT stage <name> <detail>` to stdout; `target.py` streams ssh stdout and forwards them. Stage names, in order: `connect`, `upload`, `slm.start`, `slm.ready`, `slm.op`, `slm.collect`, `slm.stop`, `plms.start`, `plms.ready`, `plms.op`, `plms.collect`, `plms.stop`, `download`, `done`.
3. **Host SDP facts.** `run.json.host = {"sdp_path": ..., "qconfig": "8.0.0", "packages": {"qplms": "2.0.1.00009", ...}}`. `guest.sdp` may stay null; the report shows `host`.
4. **File digests.** `run.json.files = {"slm/events.tsv": "<sha256 hex>", ...}` for every file in `slm/` and `plms/`.

## 3. Order of work

1. Claude: `model.py` (one view model for report and Studio), report v2, `--json`, Studio, pyproject, README, Pages site.
2. Codex in parallel: brief in `hack/research/codex-brief-final.md`.
3. Both: end-to-end on the guest (fresh evidence with timestamps and digests), then browser QA, then video.
