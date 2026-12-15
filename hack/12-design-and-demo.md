# 12: Design directions, landing page, demo and score plan (15 Dec 2026, about 19:00 IST)

Time left: about 3.5 h to the internal deadline (22:30 IST), 5.5 h to Devpost closing (00:30 IST). Everything below is sized to fit.

## 1. Honest read of the current UI

What judges see today at `qshift/site/index.html`: the report. It is a working tool UI, but:
- **There is no landing page.** The site opens straight into a dense report, with no story, no "what is this", and no way in for someone who has never heard of SLM.
- Several AI tells from the reference reels: tiny all-caps mono labels on every box ("CERTIFICATE NO.", "SLM SOURCE ·"), the rubber-stamp verdict shown twice, one teal-green ground everywhere, and every block given the same weight in the same bordered box.
- The chart's PID labels collide with the lines and with each other.
- Motion exists (replay, play) but nothing on screen says "this was made with care". The one moment that matters, the two supervisors parting at `restart(server)`, isn't staged.

What the reels agree on (8 watched, frames in the scratchpad): remove the tells (cream grounds, pastel gradients, eyebrow labels, made-up stats), then one huge typeface, a Swiss grid with lots of empty space, one strong accent, and **one** living hero moment. The product itself is the visual.

## 2. Three design directions

Palettes and type were dealt by the design skill for "developer tool", not picked by taste. All fonts are OFL and get self-hosted, because the report must work offline with no CDN.

### A. Bench Instrument (recommended)
- **Mood:** a precision instrument on a dark bench. Quiet graphite, and one safety-orange signal that only appears where recovery went wrong.
- **Type:** Geist (display 500, tight tracking) + Geist Mono for PIDs, lines and commands.
- **Palette:** ground `#18191b`, surface `#222427`, ink `#eff0f1`, muted `#9a9ea6`, signal `#ff4a1f` (QPLMS divergence, FAIL), with SLM drawn in ink white. PASS is shown as a plain check in ink. There is no second loud colour.
- **Layout:** x.ai-style centred hero. The headline sits over one window: the real dual-lane trace, rising out of a lit frame. Below that, a 12-column Swiss grid, one idea per screen, and large mono numerals taken from real output (7 runs, 65 tests, 14 digests).
- **Motion level:** medium.
  - The hero trace draws once on load. Events pulse along both lanes, and at `restart(server)` the orange lane parts from the white one.
  - Elsewhere, only hover and press feedback, plus one diagram where a pulse runs convert → obligations → QNX.
- **Why it fits:** QNX lives in dark labs and bench rigs, and orange is the colour of a fault light. The design is about a single deviation, which is exactly what QShift finds.

### B. Blueprint
- **Mood:** an engineering test certificate. Warm drafting paper, blue ink, precise and printable.
- **Type:** Instrument Sans (display 500) + DM Mono.
- **Palette:** ground `#dfdedb`, surface `#d3d2ce`, ink `#26251e`, accent blue `#2456d6`, fault red `#c8321e` (used only for FAIL).
- **Layout:** editorial split. Text sits left, and a schematic of the component graph sits right (server, client, control as boxes, with `session`/`stateless` edges). The report becomes a one-page certificate with ruled lines and numbered clauses (O1–O7).
- **Motion level:** low. The dependency graph plots itself line by line once, like a pen plotter, and then holds still.
- **Why it fits:** migration evidence is a document that gets attached to a review. Its risk is that it looks quiet in a 3-minute video, and the light ground reads close to the "cream" tell.

### C. Monumental Verdict
- **Mood:** one word, very large. EQUIVALENT or NOT EQUIVALENT set edge to edge, with the evidence pinned to the corners.
- **Type:** Chivo (display 400, at monumental size) + Chivo Mono.
- **Palette:** ground `#eef0f3`, surface `#e2e5ea`, ink `#0b0c0e`, cobalt `#1f2de6` for the migrated lane, red `#d92d20` for FAIL.
- **Layout:** poster-like. Each screen leads with one huge word or number (`kill -9`, `1306.6 ms`, `O4`) and the proof sits small in a corner. The report keeps its tool layout, re-skinned.
- **Motion level:** high. The verdict word assembles from the trace's events, and the numbers count up from the real values.
- **Why it fits:** it is the most memorable in a video. Its risk: it is close to the "monumental type" trend the reels themselves show, so it may read as a template, and it says less about the product than A does.

**Recommendation: A.** The hero then *is* the product (the real trace from `evidence/real-mutated`), which is the reels' main lesson and the skill's rule for software. It also needs the least redesign of the report: its dark ground stays, the tells go, and the trace becomes the staged moment.

## 3. Landing page structure (software page, one section per screen)

There are no invented testimonials, logos or customers. Trust comes from the evidence, which is real and checkable.

| # | Section | Content | Why it exists |
|---|---|---|---|
| 1 | Hero | h1: "Migrate SLM to QPLMS. Prove recovery didn't change." Fact line: "Checked on a real QNX 8.0 target, with 7 recorded runs you can replay." The live trace window. Buttons: "Replay a real run", "Read the codelab" | In 5 seconds: what it is, who it's for, and proof that it's real |
| 2 | The problem | "It boots. It recovers wrong." The one-word diff (`session` → `stateless`) next to the client PID that QPLMS kept. QNX's deprecation of HAF/HAM, quoted with the link | Makes the pain concrete before anything is sold. Answers "why now" |
| 3 | How it works | Convert → derive obligations → run both supervisors on QNX. One pulsing diagram: one input, the processor, two lanes | Lets an engineer judge the method in 20 seconds |
| 4 | The report | The real report in an app frame: verdict, O1–O7, the trace line behind O4 | The product visualization, drawn from actual output |
| 5 | Three systems tested | session-client, pathname-chain, repair-backoff: each shows its broken migration and the check that caught it | The case studies: it isn't one toy |
| 6 | AI repair | The agent's real transcript excerpt: it found SLM lines 10 and 16, fixed them, and the guest accepted the fix. "The agent proposes, QNX decides" | Innovation & AI criterion, with the safety guardrail made visible |
| 7 | Proof | Seven runs table with SHA-256, QNX `uname`, SDP package versions, test count, CI badge | Social proof replaced by verifiable proof. Builds trust with engineers |
| 8 | Cost | "Free and open source (MIT). Replay needs only Python. A live run needs your own QNX 8.0 guest." | Answers the pricing question honestly, so it isn't an objection |
| 9 | Questions | Is it a safety certificate? (No.) Are these real services? (Probes; QNX and the supervisors are real.) Do I need a licence? (Not for replay.) What about timing? (Measured, information only.) | Handles the objections a QNX engineer raises first |
| 10 | Close | "Replay a real QNX run in one minute", with a copyable command | One last, low-effort action |

## 4. The demo: how we present it

The rules make the **video** the demo. Judges don't have to run anything (00-brief.md, line 26). So the demo is a 2:45 recording with one storyline, and every claim is visible on screen:

| Time | Shot | What it proves |
|---|---|---|
| 0:00–0:15 | Landing hero: the trace replays, and the orange lane parts at `restart(server)` | The problem, in one image |
| 0:15–0:35 | Studio: SLM on the left, generated QPLMS on the right, a ledger row selected | Convert, tied line by line to the QNX docs |
| 0:35–0:50 | Click "Make client stateless" (the one-word slip) | The realistic mistake |
| 0:50–1:20 | "Verify on guest": live progress, a 2-second cut to the VirtualBox QNX console (`uname`) | Real QNX 8.0, both supervisors |
| 1:20–1:50 | Report: NOT EQUIVALENT, O4 opened, the `events.tsv` line, the SLM line | Evidence, not opinion |
| 1:50–2:15 | Agent repair: Claude Code in the terminal calls `qshift_verify`, the guest says EQUIVALENT, and the report shows "Config author: agent" | AI proposes, QNX decides |
| 2:15–2:35 | Crash case: `--op kill`, both recover, "client back in 1386.3 / 1306.6 ms (VM, information only)" | The real-time angle |
| 2:35–2:45 | Landing close plus repo URL | Where to try it |

To make recording reliable, a "demo mode" in Studio pre-loads session-client and keeps the guest warm. `scripts/demo.ps1` already runs the whole flow in about 40 s, which is the fallback if the guest misbehaves on camera.

## 5. Why the scores aren't higher, and the plan

The engineering isn't the low part. Judges score what they **see**, and today they would see:
- a site with no landing page;
- no video;
- an AI story with no accepted run;
- an Impact argument that only recently said why QNX's real time matters.

These are presentation and proof gaps, and all of them are fixable tonight.

| Criterion | Now | Target | What gets it there | Who |
|---|---|---|---|---|
| Technological Implementation | 8 | 9 | `qts.c` writes to `slog2` (QNX-only API) and the verdict cross-checks it; fresh evidence; CI green on the public repo | Codex (K15, K16), you (publish) |
| Design | 7.5 | 9 | Landing page (direction A); report clean-up (tells removed, staged trace moment, label collisions fixed); the video | Claude, you (record) |
| Potential Impact | 6.5 | 8 | Landing sections 2, 5 and 9; the crash timing in the video; one outside voice if possible | Claude, you (optional forum post) |
| Innovation & AI | 7 | 8.5 | Accepted agent run on record, shown in the video and on the landing page | Claude (after Codex K9) |

### Claude, in order (about 3.5 h)
1. Landing page in direction A, built in `qshift/site/index.html`, with the reports moved to `site/reports/`. Must pass the design skill's gate (2 h).
2. Report clean-up in the same system: drop the eyebrow caps and the duplicate stamp, fix PID label collisions, stage the divergence. Then the improve-animations and review-animations audits, with fixes applied (1 h).
3. The accepted agent run, once Codex writes "guest free" (15 min).
4. Rebuild the site and reports, and update SUBMISSION.md and the video script to the new shots (15 min).

### Codex, in parallel
- K9–K14 from `research/codex-brief-r4.md`, K9 first.
- **K15 (new):** `qts.c` logs START/TERM through `slog2_register`/`slog2f`, built with `qcc`, plus the Makefile. The verdict cross-checks `slog2info` against `events.tsv` and reports a mismatch as UNVERIFIED.
- **K16 (new):** fresh evidence for all seven bundles after K15, with the same expected exit codes and new digests.

### You
- Choose the direction (A, B or C).
- Record the video around 21:00, once the landing page and the agent run exist.
- Create the public repo and Pages, then submit on Devpost.
