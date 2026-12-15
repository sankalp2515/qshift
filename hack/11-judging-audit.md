# 11: Judging audit and last-day plan (15 Dec 2026, 03:10 IST)

Time left: Devpost closes 16 Dec 00:30 IST (about 21 h). Internal deadline 15 Dec 22:30 IST (about 19 h).
Gallery check: `qnx.devpost.com/project-gallery` is not published yet, so rival comparison still rests on `03-competition.md`. There are still 0 SLM→QPLMS migration tools among the entries we found.

## 1. Honest scores today (four criteria, 25 points each; tie-break order Tech → Design → Impact → Innovation)

| Criterion | Today (/10) | Why | Biggest single fix |
|---|---|---|---|
| Technological Implementation | **7** | Real QNX 8.0 guest. Drives `slm`/`slmctl` and `plms`/`plmsctrl`. Real evidence bundles, 3/3 repeat verdicts, 41 tests, replay mode. **But no code is compiled for QNX**: the guest side is `probe.sh` + `guest-run.sh` (220 lines of shell). A judge who asks "does it genuinely *build for* QNX?" finds no `qcc` and no QNX API call. Only one operation (`restart`); the real-world case (a crash) is untested. | A `qcc`-built C probe that uses QNX APIs (`slog2` logging, `CLOCK_MONOTONIC` timestamps), plus a `kill -9` crash scenario |
| Design | **8.5** | Complete product: CLI, report, Studio, offline site, demo script, design review "ship". Gaps are around the product, not in it: no codelab or tutorial, the deck still shows an illustrative timeline, no video yet, no QNX-evidence section in the README. | Codelab + README "QNX evidence" section + video |
| Potential Impact | **6** | Why-now is strong and sourced (QNX deprecates HAF/HAM; QPLMS is "a safety-certified process launcher", QNX docs). Weak spots: demand is inferred (no community reply yet), one toy example (session-client), and the "why a real-time foundation" half is not stated in the product or the pitch. | Crash scenario on a realistic chain + one sentence on why recovery ordering is a real-time property + a second example |
| Innovation & AI Creativity | **5.5** | The idea is non-obvious: the SLM config is used as the *spec*, and both supervisors are differentially tested on the real target. But the criterion's name says **AI**, and the product has **no AI at all**. The pitch (09-pitch.md, 2:20) promises "the AI assistant drafts the hard mappings": that is currently an unkept promise. | AI that proposes fixes and QNX that disposes: an MCP server so an agent can repair a failing migration, with only a real guest run able to accept the fix |

**Verdict:** competitive for the Developer Tooling category. Not yet a likely Grand Prize: two criteria (Impact and Innovation & AI) are in the 5–6 range, and the tie-breaker (Tech) has a visible hole ("no `qcc`"). All three are fixable today.

## 2. Backlog still open (from PRD.md)

| Item | Owner | Status | Keep? |
|---|---|---|---|
| B30 Codex K1–K8 (timestamps via `qcc` helper, progress, SDP facts + digests, SSH_EXTRA, kill -9, examples, CI, fresh evidence) | Codex | Not started | **Yes. K1 and K5 are the Tech fix.** Start Codex now. |
| B16 crash obligation (`kill -9`, repair vs recovery) | Codex (K5) | ⬜ | Yes (Tech + Impact) |
| B17 grounded AI assistant | Claude | ⬜ | **Yes, reshaped as §3.1** |
| B18 codelab | Claude | 🟡 drafted | Yes (bonus prize, Design) |
| B19 two more examples | Codex (K6) | ⬜ | One is enough: a realistic chain |
| B05 `wait_time` units | Codex | 🟡 | Fold into K5 (needed for the repair policy) |
| B20 deck with the real trace, numbers ledger | Claude | ⬜ | Yes |
| B21 video script | Claude | ✅ draft in `video-script.md` (needs AI + crash shots added) | Update |
| B22 record and upload video | You | ⬜ | Must |
| B23 repo prep (README, licence, quickstart) | Claude | ⬜ | Must. Licence: root says MIT, PRD says Apache-2.0. **Your decision** |
| B24 public GitHub repo + Pages | You | ⬜ | Must |
| B25 Devpost submission | You | ⬜ | Must |
| B26 mock judge Q&A | Claude | ⬜ | Yes (30 min) |
| New: submission description with the four criteria as headings and the QNX evidence list (file, function, output) | Claude | ⬜ | **Must.** The rules require naming the files that show QNX use, and judging may be AI-assisted |

## 3. Improvements, ranked by points per hour

### 3.1 Innovation & AI: "AI proposes, QNX disposes" (Claude, about 3 h)
- `qshift mcp`: a stdio MCP server (stdlib JSON-RPC) with tools `convert`, `obligations`, `verify`, `explain_failure`. Any agent (Claude Code, Codex) can call it.
- Demo: give the agent the broken config. The agent reads the failing obligations (O4–O6), edits the QPLMS config, and calls `verify` on the guest. The fix counts only when the real run says EQUIVALENT. The report records "fix proposed by an agent, accepted by run <id>".
- Guardrails (state them on stage): the agent can't mark anything equivalent; only the guest run can. Every suggested change cites the ledger row and QNX doc rule it touches (from `rules.json`).
- Why this beats a chat assistant: it needs no API key in the product, it is testable, and it shows a creative and safe use of AI on a safety-adjacent task.

### 3.2 Tech: real QNX code (Codex K1 + K5, about 4 h on the guest)
- `fixture/qts.c`, built with `qcc -Vgcc_ntox86_64`: the probe process. It logs START/TERM with `CLOCK_MONOTONIC` ms timestamps and writes them to `slog2` through the QNX `slog2` API (`slog2_register`, `slog2f`). Ship the binary build line and a `Makefile` so a judge sees `qcc` in the repo.
- `kill -9 server` scenario. This exercises QPLMS `recovery { repair = … }` against SLM's restart rules. It also covers the documented trap: in QPLMS, starting a dependent **restarts a failed component even if its recovery says not to** (qplms-reference.md, line 42). That is a migration difference users would hit in the field, so it's a perfect second finding.
- With timestamps, the report can show "time from crash to dependents ready" per supervisor, labelled *measured on a VirtualBox guest, not a performance claim*.

### 3.3 Impact: make the "why QNX, why real time" case explicit (Claude, about 1 h)
- One line in the README, the pitch and the report: on QNX, startup and recovery ordering is part of the system's real-time contract. A dependent that keeps a stale session after its server restarts is a silent fault, not a crash, and it surfaces only on the bench or in the vehicle. QShift moves that discovery to pre-merge.
- Second example: a realistic chain (for example sensor-driver → fusion → logger, with a pathname wait). It shows the tool on something an integrator would recognize. (Codex K6)
- Numbers on stage only from the tool's output (ledger rule in 09-pitch.md).

### 3.4 Design: complete the surface around the product (Claude, about 4 h)
- Codelab "Migrate an SLM config to QPLMS on QNX 8.0 and prove recovery" on GitHub Pages next to the reports (Best Codelab bonus; the product's best documentation too).
- README section "Where QNX is used" listing exact files and functions (`fixture/guest-run.sh` driving `slmctl`/`plmsctrl`, `qts.c`, `guest/build-qemu.sh`, `rules.json` QNX semantics, evidence `run.json` with the guest `uname`).
- Deck: replace the illustrative timeline with the real report screenshot; add the AI and crash slides.

## 4. Order of work today

1. **Now, you:** start Codex with `hack/research/codex-brief-final.md`, K1 and K5 first. Pick the licence (MIT or Apache-2.0).
2. **Claude, 03:30–07:00:** §3.1 MCP server + agent repair demo, with tests.
3. **Claude, 07:00–10:00:** codelab, README "Where QNX is used", submission description.
4. **Integrate Codex, about 11:00:** new evidence (crash + timestamps), regenerate reports and site.
5. **Claude, 12:00–14:00:** deck refresh, video script update, mock judge Q&A.
6. **You, 14:00–20:00:** record the video, create the public repo and Pages, fill Devpost. Claude checks each link.
7. **22:30:** submitted. Buffer of 2 h before Devpost closes.

Expected effect: Tech 7 → 8.5, Design 8.5 → 9, Impact 6 → 7.5, Innovation & AI 5.5 → 8.

## 5. Progress log
- **15 Dec 03:35 IST, §3.1 built:** `qshift mcp` (`qshift/qshift/mcp.py`) with 5 tools; `tests/test_mcp.py` (14 tests, 55 total pass). A real headless Claude Code run (`qshift/scripts/agent-demo/`, 62 s, $0.22) verified the hand-migrated config on the guest (NOT EQUIVALENT), fixed exactly the two swapped `depend` lines citing SLM lines 10 and 16, and re-verified. It **refused to claim success**, because the SLM baseline logged a duplicate TERM. That is a real fixture race (reported to Codex in COLLAB). Re-run the demo once Codex fixes `probe.sh`. Report shows the "Config author" row.
- **15 Dec, codelab and QNX evidence section:** `qshift/docs/codelab/qshift-slm-to-qplms.md` follows the qnx/codelabs metadata template (Overview, replay, read SLM, convert, obligations, the classic mistake with real traces, report, live guest, more examples, MCP, wrap-up). Every replay command in it was run and gave the stated exit code. `qshift/README.md` has a new "Where QNX is used" table: each QNX command (`slm`, `slmctl`, `plms -d`, `plms -i`, `plmsctrl`, `pidin`, `slog2info`, `kill -9`, `qcc`/`CLOCK_MONOTONIC`) with the file and function that runs it, plus `run.json` as proof of origin. Left: publish the codelab and fill the repo URL once the public repo exists.

## 6. Re-score, 15 Dec (after the MCP server, codelab, Codex K1–K8)

Checked against the files, not against the plan above.

| Criterion | 03:10 | Now (/10) | What moved it | What still holds it down |
|---|---|---|---|---|
| Technological Implementation | 7 | **8** | `fixture/qts.c` built with `qcc`; `kill -9` crash case; 7 real evidence bundles with sha256 digests; CI workflow; 58 test functions | `qts.c` only calls `clock_gettime`; no other QNX API. The guest side is still mostly shell. The CI run has never happened (no public repo) |
| Design | 8.5 | **7.5 until fixed, 9 after** | Codelab drafted; README "Where QNX is used" | **The repository root still describes the old project.** `README.md` says "QNX SLM Readiness Review" and `SUBMISSION.md` points at `qnx-hackathon/prototype/review.py`. A judge who opens the repo sees the wrong product first. No video, deck still has the illustrative timeline, codelab not published |
| Potential Impact | 6 | **6.5** | Crash case plus two realistic chains (pathname-chain, repair-backoff) | The README and codelab say "QShift does not judge timing", which reads as "real time doesn't matter here". Demand is still inferred, with no user voice. No sentence says who loses what when recovery changes |
| Innovation & AI Creativity | 5.5 | **7** | `qshift mcp`, and a real agent run that fixed the right two lines, citing SLM lines 10 and 16 | **Neither agent run ends EQUIVALENT** (both `evidence/agent/*/verdict.json` have `equivalent: false`, caused by the duplicate-TERM race that Codex has since fixed). So "AI proposes, QNX accepts" has no accepted run on record |

Weighted: about 29/40 now, about 34/40 after the fixes below.

### Fixes, ranked by points per hour

1. **Root README and SUBMISSION.md (Design, 30 min, Claude).** Replace them with QShift: one paragraph, quickstart, link to `qshift/README.md`, the codelab and the reports. Move the old prototype to a short "earlier exploration" line or out of the repository. This is the first page every judge sees.
2. **Accepted agent run (Innovation + Tech, 15 min, Claude, about $0.25).** After Codex K9 frees the guest, re-run `scripts/agent-demo/`. Done when one `evidence/agent/<id>/verdict.json` has `equivalent: true` and `agent.json` shows the agent as author. Keep the first run too: the agent refused to claim success on dirty evidence, which is a good safety point for the video.
3. **Recast timing as a real-time argument (Impact, 45 min, Claude).** Change the disclaimer from "does not judge timing" to: recovery order, PID identity and liveness are the deterministic part of a real-time contract, and QShift checks them on the real QNX kernel; latency bounds need target hardware, so the report shows measured times as information only. Add the measured crash-to-client-back time from the QNX `CLOCK_MONOTONIC` timestamps (`real-kill-baseline`: SLM 1386.3 ms, QPLMS 1306.6 ms, from `events.tsv`, VirtualBox guest, not a performance claim). Add one sentence on cost: a dependent that keeps a stale session after its server restarts is a silent fault found on the bench or in the vehicle; QShift finds it before merge.
4. **One more QNX API in the probe (Tech, about 1 h, Codex).** Have `qts.c` write START/TERM through `slog2_register`/`slog2f`, and have the verdict cross-check `slog2info` against `events.tsv`. This answers "does it genuinely build for QNX?" with QNX-only code, not POSIX.
5. **Video and deck (Design, user + Claude).** Video shots: the broken config, the dual-lane report, the crash case, the agent fixing it and the guest accepting it. Deck: real report screenshot instead of the illustrative timeline, plus the AI and crash slides.
6. **Publish (Design + Tech, user).** Public repo, so CI runs and shows green; Pages for the reports and the codelab; fill the codelab repo URL.
7. **One outside voice (Impact, optional, user).** A short question on the QNX community forum or Reddit about SLM→QPLMS migration. Even one reply turns "inferred demand" into evidence. Skip if time is short.
- **15 Dec, fixes 1 and 3 done:** the root `README.md` and `SUBMISSION.md` now describe QShift. The old prototype is listed as earlier exploration. `SUBMISSION.md` has the Devpost description with the four criteria as headings and the QNX evidence by file and function. The timing wording is now the real-time argument in `qshift/README.md` (new section "Why QNX, and why recovery order matters"), the codelab, `PRODUCT.md`, `09-pitch.md` and `video-script.md`. The report shows "Last START after <operation>" for each supervisor, from the QNX monotonic timestamps, labelled information only (`model.recovery_ms`, 2 new tests, 65 pass). The site was rebuilt. Still open: the licence copyright line says "QNX SLM Readiness Review contributors", and the pitch's 2:20 line still promises "the AI assistant drafts the hard mappings".
