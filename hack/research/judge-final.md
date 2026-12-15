# Judge panel, red-team of the finished entry: QShift (15 Dec 2026, 20:40 IST)

Panel: a technical judge (T), a product and business judge (P) and a QNX domain judge (D). We checked the files and pages listed below, not the team's own scores. Web pages were read as data only.

Sources read: `hack/00-brief.md`, `01-pain.md`, `02-market.md`, `03-competition.md`, `11-judging-audit.md`, `12-design-and-demo.md`, `video-script.md`, `09-pitch.md`, `research/qshift-demo-final-script.md`, the root `README.md`, `SUBMISSION.md`, `qshift/README.md`, `qshift/fixture/qts.c`, `qshift/qshift/rules.json`, and `qshift/evidence/agent/*/verdict.json`. Live pages: https://sankalp2515.github.io/qshift/, https://sankalp2515.github.io/qshift/reports/mutated.html, https://github.com/sankalp2515/qshift (MIT detected, CI "QShift tests" green on `main`, Pages deployed). Rival entries: Devpost search pages and three rival project pages (links in section 4).

**State at the time of judging:** the video is **not recorded yet**. QShift is **not yet listed on Devpost**: a search for "QShift" returns nothing, so the entry is either a draft or not started. About 3 h 50 min remain before Devpost closes at 00:30 IST, and the internal deadline of 22:30 IST is under 2 h away.

---

## 1. Official criteria (equal weights, 25 each; tie-break Tech → Design → Impact → Innovation)

### Panel scores (1–5 per judge)

| Criterion (weight) | T | P | D | Avg | Points /25 | /10 |
|---|---|---|---|---|---|---|
| Technological Implementation (25) | 4 | 4 | 3.5 | 3.8 | 19.2 | **7.5** |
| Design (25) | 4 | 4.5 | 4 | 4.2 | 20.8 | **8** (only if the video lands) |
| Potential Impact (25) | 3 | 3 | 3 | 3.0 | 15.0 | **6** |
| Innovation & AI Creativity (25) | 3.5 | 3.5 | 3 | 3.3 | 16.7 | **6.5** |
| **Weighted total** | | | | | **71.7 / 100** | **7.0 / 10** |

### Evidence per criterion

**Technological Implementation: 7.5**
- Real QNX: the evidence records the guest's `uname` (`QNX qshift 8.0.0 … x86_64`), tool paths (`/system/bin/plms`, `/system/bin/slm`), SDP package versions, and 14 SHA-256 digests per bundle. A replay re-checks the digests. That is better provenance than most entries.
- QShift drives `slm`/`slmctl`, `plms -d`/`plms -i`, `plmsctrl`, `pidin`, `slog2info` and `kill -9` (`fixture/guest-run.sh`). `fixture/qts.c` is built with `qcc` and uses `slog2_register` and `CLOCK_MONOTONIC`. The 2,941 lines of Python include 61 test functions, and CI is green on the public repo.
- Held down by:
  - (D) The components under test are `/bin/sh` probe scripts. The only native QNX code is a 132-line timestamp and slog2 helper. Rivals in the same category build their whole technique on QNX primitives. DarkStart holds processes REPLY-blocked and reads `DCMD_PROC_TIDSTATUS`. qtk runs 20 end-to-end tests against a target plus 190 unit tests, and covers librcheck, gcov and dumper.
  - (T) There are three systems, each with 2 to 4 components, on one x86 VirtualBox guest.
  - (D) The `slm` command-line options are assumed (`-r restart -R 2/min -b 0`), and on a real system they come from the boot script.
  - The converter has 31 rules (4 UNSUPPORTED). No large or real-world SLM config was ever converted.

**Design: 8**
- The report is the best artefact in the entry. It has one verdict sentence, both traces on one axis, checks linked to trace lines, the ledger tying each QPLMS line to its SLM line, and an offline single file. Replay mode needs no licence, Studio adds a workbench, and exit codes 0/2/3 make it usable as a gate.
- Held down by:
  - **No video**, and the video is how judges experience Design (Brief, Part A).
  - The landing h1 is a category label ("QPLMS migration tool for QNX 8.0"), not a benefit.
  - `og:image` is the relative path `share.jpg`, so link previews on Devpost, Discord and LinkedIn can show no image.
  - The site never links to the codelab. The codelab front matter says `status: draft` and its `feedback_link` points at `qnx/codelabs` issues, not at this repository.
  - The report still carries the "Certificate no." eyebrow labels that `12-design-and-demo.md` itself called an AI tell.

**Potential Impact: 6**
- The why-now argument is sourced: HAF/HAM are deprecated, QPLMS is safety-certified, and the migration guide exists.
- Held down by:
  - (P and D) **The deprecation is of HAF/HAM, not SLM.** The README's own wording, "QNX has deprecated HAF and HAM in favour of QPLMS … migration guide moves process launch from SLM", lets a QNX VP ask why anyone must leave SLM now. The final demo script cites the guide's HAM Scenario 5, which shows that the guide is HAM-centred.
  - QShift reads SLM XML only. It doesn't read `ham_*` configs, which are the documented migration input (`09-pitch.md` puts this in "Next month").
  - Demand is inferred: "No interviews; we say so". There is no outside voice.
  - The market is the subset of QNX safety programmes doing this migration, and the entry gives no number or assumption for its size.

**Innovation & AI Creativity: 6.5**
- The idea is genuinely non-obvious. The old config is the oracle, the converter never grades itself, and two supervisors are differentially tested on one kernel. We found no rival entry doing an SLM→QPLMS migration with differential verification.
- Held down by the AI half:
  - **Both recorded agent runs end `"equivalent": false`** (`evidence/agent/20261214T214356Z`, `20261214T214420Z`). So "the agent proposes, QNX decides" has no accepted run on record. The README says the agent "refused to claim success".
  - `qshift-demo-final-script.md` says to "hold crash and agent footage for a separate clip", so the video will show **no AI at all**.
  - A judge who scores from the video alone gives the AI half of this criterion close to zero.
  - The MCP server is also a common pattern this year (QNXPilot, qnx-mcp, QNX-Pilot AI and others).

### Toughest question from each judge
- **T (Mike Shane type):** "Your services are shell scripts. Show me a difference QShift catches that depends on QNX itself (a resource manager's pathname appearing, a channel, a pulse) rather than on two supervisors' config semantics. Where is the native QNX code beyond a timestamp helper?"
- **P (Patrick Murtha type):** "SLM isn't deprecated. HAM is. Who is moving SLM configs to QPLMS this year, how many of them are there, and have you spoken to one?"
- **D (Sheridan Ethier type):** "Recovery depends on `slm -r/-R/-b`, which you assume. In production those come from the boot script. And what happens with modules, runmasks, priorities, multi-task components and a 60-component config?"

### Most likely reason QShift loses
It is a narrow, jargon-heavy problem with asserted demand, and its AI angle is unproven on screen. It competes with rivals that offer broader everyday utility (qtk) or deeper native-QNX technique with a visceral story (DarkStart: a dark instrument cluster, tied to a real NHTSA recall).

### The one change that would raise the weighted score most
Ship the video tonight with one 15-second accepted-agent-run shot in it. That rescues Design, which is otherwise unscored, and the AI half of Innovation.

---

## 2. Our own criteria (senior QNX platform engineer + seasoned hackathon judge)

| Criterion | /10 | Evidence |
|---|---|---|
| Would I use it? | **5** | Only during an SLM→QPLMS migration, which is a one-off project. The probes test config semantics, not my services. Assumed `slm` flags and a ceiling of 3 to 4 components mean I would still hand-check a real config. The ledger alone (each QPLMS line tied to its SLM line and doc rule) is the part I would actually use on day one. |
| Is it credible? | **8.5** | This is the entry's strongest trait. It has digests, the guest `uname`, package versions, a "Limits, said plainly" section, a banned-claims ledger, timings labelled "information only", and the honest note that the agent refused to claim success. Nothing we checked was overstated, with one exception: the "AI agents repair configs" headline is ahead of the evidence (no accepted run). |
| Is it memorable? | **6** | "One word, session → stateless, the client keeps PID 1964118051" is a good hook, but a viewer must understand SLM, QPLMS and dependency states before it lands. DarkStart ("the cluster stays dark", a recall of 508,354 cars) and Twinlane ("the brake never waits") land in 3 seconds with no vocabulary. |
| Is the demo legible in 3 minutes? | **5 now / 8 if the final script is executed** | No video exists yet. The 2:40 script is well built: the failure is visible by 0:08, the user is named by 0:31, the fix is rerun by 2:02. But it depends on two live guest runs, and it carries about 8 new terms (SLM, QPLMS, session, stateless, obligation, O5, probe, supervisor). |
| **Average** | **6.1** | |

---

## 3. Competition check

- **Gallery:** https://qnx.devpost.com/project-gallery is **not public**. The page says the managers "haven't published this gallery yet".
- **Public listings found anyway:** Devpost's software search already lists entries submitted to the QNX Global Hackathon. "QNX" returns 1,410 projects across all hackathons, "QNX SLM" returns 81 and "QPLMS" returns 7.
- **Caveat:** we could not see which category each rival chose.

### Rivals that matter for Developer Tooling
| Entry | Why it threatens QShift |
|---|---|
| [qtk — QNX Target Kit](https://devpost.com/software/qtk-qnx-target-kit) | An adb-like tool for QNX: run, logs, coverage gates, librcheck leaks, ASan, AFL++ fuzzing and deadlock detection from `pidin` thread states. It has 20 end-to-end tests on a QNX VM, 190 unit tests, `mypy --strict`, a codelab, and a video already submitted. It offers broad daily utility for every QNX developer. **Our pick for the category favourite.** |
| [DarkStart](https://devpost.com/software/darkstart) | Startup-order race finder written in C with `qcc`. It holds processes by not replying to `MsgSend`, uses `DCMD_PROC_TIDSTATUS`, does delta-minimised explanations, and reports numbers (12 of 120 dark, 0 of 120 after the fix). Strongest **"Best Use of QNX-specific Technologies"** contender we saw, and it overlaps our "startup/boot customization" bonus pitch. |
| qnx-porter (from `03-competition.md`) | 62 libraries, about 54k upstream test cases passing on QNX, merged upstream fixes, MCP and a codelab. It may sit in Ports rather than Tooling. If it is in Tooling, it outranks us. |
| [CONTINUUM — Rehearse the Way Back](https://devpost.com/software/continuum-rehearse-the-way-back), [PulseGuard](https://devpost.com/software/pulseguard-alive-is-not-recovered), [ChaosLab 3D](https://devpost.com/software/chaoslab-3d-fault-injection-testing-for-qnx-8-0), [RecoveryGuard](https://devpost.com/software/recoveryguard) | Recovery-verification tools. PulseGuard ran 120 native trials with negative controls and independent recomputation, written in native QNX C with channels and pulses. These blunt QShift's "recovery evidence" novelty, although none of them do an SLM→QPLMS migration. |
| [BootScope](https://devpost.com/software/bootscope-mzbqjd), [LinkScope](https://devpost.com/software/linkscope-for-qnx), [AEGIS RT](https://devpost.com/software/aegis-rt-contract-to-runtime-engineering-studio), [QNXPilot](https://devpost.com/software/qnxpilot), [QNX Workbench](https://devpost.com/software/qnx-workbench) | Other polished host tools with codelabs, MCP servers or evidence reports. |

### Grand Prize field (from what is visible)
Entries with a stronger one-line story or more native QNX depth than QShift:
- [Twinlane](https://devpost.com/software/twinlane-score-aip-the-brake-never-waits)
- [Baton: live driver upgrades](https://devpost.com/software/baton-live-driver-upgrades-for-qnx-8-0)
- [canxl](https://devpost.com/software/can-xl-some-ip-zone-gateway-for-qnx-8-0)
- [libcsp for QNX](https://devpost.com/software/libcsp-for-qnx), which has 3 upstream PRs
- [Fault-Tolerant Cooperative Platooning](https://devpost.com/software/fault-tolerant-cooperative-platooning-on-qnx-8-0), on real hardware
- qtk
- DarkStart

### Plain verdict
- **Grand Prize: no.** QShift is very unlikely (under 5%) to be the strongest entry overall. The Grand Prize tends to go to entries that show QNX's real-time or microkernel strengths on hardware or in native code, and QShift's QNX depth is in config semantics, driven from shell.
- **Developer Tooling: not the favourite.** On the visible field, qtk is stronger on Tech (the tie-breaker), and arguably on Impact through breadth of daily use. DarkStart is stronger on QNX-specific technique.
- **Realistic outcome:** QShift is a credible **top 3 to 6 in Developer Tooling**. If the video lands well, we put the category runner-up ($2,000) at about 25–30% and the category win at about 10–15%. An honorable mention is possible.
- **Bonuses:** a long shot. Best Use of QNX-specific Technologies is likely DarkStart-class. For Best Codelab, qtk's is already published and tested on a fresh setup, while ours is marked `draft` and is markdown in a repo.
- **QShift's one structural edge:** it is the only SLM→QPLMS migration tool we found. Lean on that harder than on "recovery testing", which is now crowded.

---

## 4. Weaknesses that could lose the prize, ranked by points at risk (each fix under 3 h)

| # | Weakness | Points at risk (of 100) | Concrete fix (time) |
|---|---|---|---|
| 1 | **No video, and no Devpost entry yet, with about 3 h 50 min left.** Judges score from the video and description (Brief, Part A). If there is no video or it runs over 3:00, the entry fails, or Design and Impact go unscored. | 30–100 | Record **now**. If both live guest runs aren't clean within about 45 min, cut the **1:45 version** from the final script using replay footage labelled "Replay of recorded QNX 8.0 run". Upload as **Public** (not unlisted), check it signed out, then fill Devpost **before 22:30 IST**. Paste SUBMISSION.md and add video timestamps to the "Technological Implementation" section, because the rules ask for evidence moments. (2 h hard cap) |
| 2 | **The AI half of Innovation is invisible.** Both agent runs end `equivalent: false`, and the final script drops the agent shot. Video-only judges see zero AI. | 5–8 | Rerun `scripts/agent-demo/` on the guest now that the fixture race is fixed (15 min, about $0.25), until one `evidence/agent/*/verdict.json` has `equivalent: true`. Add a 12–15 s shot near 2:02: terminal, `qshift_verify` → EQUIVALENT, then the report's "Config author: agent". If the rerun fails, show the refusal as a 10-s safety beat and change the README and landing to "the agent proposed the fix; QNX has not yet accepted it". Don't leave the headline ahead of the evidence. (45 min) |
| 3 | **"Why leave SLM?" Impact hole.** HAM is deprecated, not SLM, and QShift doesn't read HAM configs. A QNX judge will spot this. | 4–6 | Rewrite the first problem paragraph (README, SUBMISSION "Potential Impact", landing "The problem") to quote exactly what the migration guide says about SLM and QPLMS. Say *who* moves: teams adopting the safety-certified launcher for a certified product, and teams consolidating HAM-plus-SLM systems on QPLMS. Add one honest line: "HAM input is next; SLM was first because its XML is machine-readable." Post one question in the QNX Discord asking whether anyone is planning SLM→QPLMS, and quote any reply. (45 min) |
| 4 | **Tie-breaker gap on QNX depth: shell probes against rivals' native message passing.** | 3–5 | You can't add native depth in 3 h, so make the existing depth legible. In the Devpost "Technological Implementation" section, lead with the QNX facts learned only on target: `plmsctrl -i`, QNX `sh` aliasing `stop` to `kill -STOP`, `wait_time` units, `plms -d` dry-run validation of every generated config, and slog2 cross-checked against `events.tsv`. Name `qts.c`'s `slog2_register`, `qcc -Vgcc_ntox86_64` and `-l slog2` explicitly. In the video, show `qcc` and `uname` for 2 s each. (30 min) |
| 5 | **Toy scale.** There are 3 systems of 2 to 4 components, and the `slm` flags are assumed. | 2–4 | Convert one large SLM config (20 or more components, using modules or several depends, written from the QNX SLM docs' example structure) and run `plms -d` on the guest. Ship it under `examples/large/` with its ledger counts (EXACT/CHANGED/UNSUPPORTED) in the README "Proven on QNX 8.0" table. Add a `--slm-args "-r … -R … -b …"` note to the docs so the assumption is visibly configurable. If no guest time is left, do the convert step only and label it. (1.5 h) |
| 6 | **Landing and codelab polish.** Generic h1, relative `og:image`, codelab unlinked and marked `draft`, wrong `feedback_link`, "Certificate no." eyebrow labels in the report. Local `qshift/site/*` changes are uncommitted, so the live site may differ from what you tested. | 1–3 | Change the h1 to the README promise ("Move SLM to QPLMS. Prove on real QNX it still recovers the same way."). Set `og:image` to the absolute URL `https://sankalp2515.github.io/qshift/share.jpg`. Add a codelab link in the hero and close. Set codelab `status: published` and point `feedback_link` at this repo's issues. Commit and push, then re-fetch the live pages to confirm. (30 min) |
| 7 | **Jargon load in the video.** About 8 new terms in 2:40. | 1–3 | Burn in a plain-words caption at each technical moment, for example "client kept its old process: it never restarted" at O5. Open with the failure, never with "SLM/QPLMS". Run a muted watch at 720p before upload. (inside fix 1) |

---

## 5. Ranking and backing

The panel ranks QShift as a **credible Developer Tooling placer, not a Grand Prize contender**: weighted score 71.7/100, own-criteria average 6.1/10. We back it for a category runner-up if the video ships tonight with the accepted agent run in it. Its edge is that it is the only SLM→QPLMS migration verifier in the field. Its risk is that judges see a narrow problem with asserted demand next to qtk's breadth and DarkStart's native depth.
