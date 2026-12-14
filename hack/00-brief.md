# Brief: QNX Global Hackathon, decoded

Read on 13 December 2026 at 19:20 IST from the [main page](https://qnx.devpost.com/), the [official rules](https://qnx.devpost.com/rules), the [resources](https://qnx.devpost.com/resources), the [schedule](https://qnx.devpost.com/details/dates) and every [update](https://qnx.devpost.com/updates). When the main page and the rules disagree, **the rules win** (Rules §11.4). Use this file as the single reference for every later stage. Re-read the rules page before submitting, because the sponsor can amend it (§11.5).

---

## Part A. The hackathon in simple terms

**What QNX is.** QNX is an operating system, like Windows or Linux, built for machines that must never be late or crash: car dashboards and driver assistance, medical devices, robots, trains and factory controllers. "Real-time" means it guarantees *when* the code runs, not just *that* it runs. BlackBerry owns QNX. Until recently you needed a paid licence to build anything on it. Now "QNX Everywhere" gives it away free for non-commercial use.

**Why BlackBerry runs this hackathon.** They want developers outside the car industry to try QNX, build useful things, and make the ecosystem bigger: more tools, more ported open-source software, more tutorials, more people who know QNX. Every judging question rewards projects that make QNX look useful and easy. That is the lens to use when we ask "would the judges like this?".

**What we must build.** Either:
1. software that **runs on QNX 8.0** (on a Raspberry Pi 5, or on QEMU, which is a free virtual computer on a laptop), or
2. a **tool on Windows/Mac/Linux that helps people build for QNX 8.0**. Ours is this kind.

**What we must hand in, by 16 Dec 12:30 a.m. IST:**
- a public GitHub repo with an open-source licence that GitHub shows at the top of the page,
- instructions that name the QNX version, the target (hardware or QEMU) and the toolchain,
- a written description that tells judges *which files or outputs prove the QNX connection*,
- a public YouTube video **under 3 minutes**, showing it working, in English, with no copyrighted music or other companies' logos,
- one category picked on the form.

**How we're scored.** First a pass/fail check: is it really a QNX project? Then four equal scores: how well it is built, how complete the product feels, how much real-world impact it could have, and how creative and knowledgeable it is.

**The single most important fact.** Judges **don't have to run our code**. They can score us from the video, the description and the images alone (§4 Testing). They may also use AI tools to screen entries (§6). In practice, **the video and the description are the product judges experience.** Code quality matters because it shows up in those two.

**What we can win.** Each project can win at most **one main prize + one bonus prize + Community Choice**. Realistic targets for us: Developer Tooling category win ($4,000) or runner-up ($2,000), plus a bonus ($3,500). The best case is $13,500 (Grand Prize plus a bonus).

**How you can help most.** (1) Watch our video draft as a stranger would and tell us the first moment you got confused. (2) Read the submission description and check that every claim points to a file or a moment in the video. (3) Check the official checklist items in Part F on submission day.

---

## Part B. Clock

| Event | Eastern Time (official) | India Time (IST) |
|---|---|---|
| Submissions opened | 2 Nov 2026, 11:00 a.m. | 2 Nov, 9:30 p.m. |
| **Submission deadline** | **15 Dec 2026, 2:00 p.m.** | **16 Dec, 12:30 a.m.** |
| Our internal deadline | — | **15 Dec, 10:30 p.m.** (2 h buffer) |
| Judging + public voting | 15 Jan – 29 Jan 2027, 5:00 p.m. | ends 30 Jan, 3:30 a.m. |
| Winners announced | ~4 Feb 2027, 2:00 p.m. | ~5 Feb, 12:30 a.m. |

- At 19:20 IST on 13 Dec, **53.1 hours** remain until the official deadline (computed with `datetime`). About 51 hours remain until our internal deadline.
- **Nothing can be edited after the deadline** (§5). Save drafts now: the form accepts drafts, and starting it early shows every question (Update, 24 Nov).
- The repo must stay public and free to test **until judging ends on 30 Jan, 3:30 a.m. IST** (§4 Testing). Don't make it private, rename it or break `main` before then.
- Mode: **Standard, compressed** (≈51 h). The concept and fallback already exist (see `docs/selection-evidence.md`). Little planning budget remains, so the remaining stages are about evidence, polish and packaging.

---

## Part C. Judging, decoded

### C1. Two-stage process (Rules §6)

| Stage | Type | What they check | What it means for us |
|---|---|---|---|
| **1. Viability screen** | Pass/fail | "Reasonably fits the theme and reasonably applies the required APIs/SDKs." | For a host tool, the "SDK" proof is **QNX-specific functionality and output** (Rules §4, Evidence of QNX use). The description must name the files, functions and video timestamps. If we fail this stage, nothing else gets scored. |
| **2. Scoring** | Four criteria, **equal weights (25 each)** | See C2. | No criterion can be ignored. |

The method "may utilize expert panels, peer review, **automated AI-driven analysis**, or any combination." **Implication:** write the description so a machine can parse it. Use literal headings that match the criteria, exact file paths, exact commands and exact QNX terms (SLM, QNX SDP 8.0, pathname wait, QEMU). Avoid vague claims.

### C2. The four criteria, translated into checkable sentences

| Criterion (weight) | Official question, condensed | Checkable sentence for a top score | Main risk for a host tool |
|---|---|---|---|
| **Technological Implementation (25)** — *also the first tie-breaker* | Well built? Uses QNX 8.0 effectively? A working, non-trivial implementation that **genuinely builds for or runs on QNX**? | A judge sees real QNX 8.0 artifacts (SLM XML parsed with documented semantics), a test suite, and **at least one moment where real QNX (QEMU or a Pi) confirms the tool's verdict**. | A Windows-only Python script with no QNX target in sight reads as "names QNX" rather than "builds for/runs on QNX". **This is our largest scoring gap.** |
| **Design (25)** | A **complete, coherent product experience**, not just a technical proof of concept. | A reviewer goes from "change proposed" to "verdict + exact line + fix + passing rerun" in one flow, with output they could paste into a merge request or CI. | A bare CLI with raw text looks like a proof of concept. Design here means workflow completeness, not visual polish. |
| **Potential Impact (25)** | A **credible, specific** case for a **real problem** in a **market QNX serves**, and **why a real-time foundation like QNX is the right choice**. | We name the user (platform integration engineer at an automotive Tier 1 or OEM), the moment (pre-merge review of a startup config), the cost (a bench or vehicle-test cycle lost to a startup race), and why it matters on QNX (deterministic startup ordering is part of what customers rely on). | Unsourced market claims. Every number needs a source or an "assumption" label. Host tools also have to answer the "why QNX" half, so we tie the tool to what QNX guarantees. |
| **Innovation & AI Creativity (25)** | **Creative, non-obvious** use of QNX, and **genuine understanding of the problem space**. | We show a failure that ordinary review misses (dependencies unchanged, readiness wait lost), with an explanation only someone who has read the SLM semantics could give. | "AI" is in the criterion's name, and the listing is tagged Machine Learning/AI. AI is **not required**, but a team with zero AI angle gives that half of the label away. An optional plain-language explanation of a finding, with deterministic checks as the source of truth, would earn credit without risking correctness. |

**Tie-break order** (§6): Technological Implementation, then Design, then Impact, then Innovation. If we're close to another entry, **QNX-genuine engineering decides it.**

### C3. Who the judges are, and what each will look for

| Judge | Role | What they'll probe |
|---|---|---|
| Sheridan Ethier | VP, Engineering Middleware | Correct QNX semantics; would this survive in a real product |
| Patrick Murtha | Sr Director, Product Management | Named user, real problem, why anyone would adopt it (Impact) |
| Cris Sinnott | Sr Director Engineering, Open Source | Licence, reproducibility, upstream quality |
| Andy Gryc | Director, Developer Ecosystem | Does it make QNX easier for developers (core of the tooling category) |
| Dongkai Guo | Director, Software Development | Engineering depth, tests, edge cases |
| John Dallas | Principal Academic Partnerships Mgr | Can a student or newcomer learn from it; tutorial value |
| Morgan McKeen | Developer Engagement Marketing Mgr | Clear story, shareable video, blog-worthy |
| Mike Shane | Senior Systems Software Developer | Will poke at the technical claims hardest |
| John Hanam | Manager, Developer Relations | Docs, onboarding, community appeal |

**Read:** 5 of 9 are ecosystem, developer-relations, academic or marketing roles. The panel is tuned to *"does this grow and help the QNX developer community"*. Developer tooling fits that well. A clean README, a codelab and a clear video earn points with this panel well beyond their rubric line. The rules allow the panel to change (§6).

### C4. The hidden criteria (unwritten, but they decide outcomes)

1. **The video is the product.** Judges may not run anything. The first 20 seconds must state the problem and show the failure.
2. **Verifiability.** The rules repeat "show, don't name" three times (main page, §4, Update 24 Nov). Pointing to `file:function` and to timestamps is the cheapest way to score on Technological Implementation.
3. **Honesty about scope.** Senior QNX engineers will spot an overclaim immediately. Labelled limits ("checks documented SLM semantics. Device readiness needs target evidence") build credibility.
4. **Sponsor's phrase:** *"when nobody hands you a spec."* They reward self-directed problem finding. Show that we found a real, specific failure mode ourselves.

---

## Part D. Categories and prizes: where the money and odds are

### D1. Prize table (total $50,000 cash, computed: 10,000 + 5×4,000 + 5×2,000 + 3×1,000 + 2×3,500)

| Prize | Cash | Count | Pool | Extras |
|---|---|---|---|---|
| Grand Prize | $10,000 | 1 | all | Code the Future podcast, coffee with QNX CEO John Wall |
| Best of [category] | $4,000 | 5 (one per category) | that category | coffee with a QNX senior executive |
| [Category] Runner-Up | $2,000 | 5 | that category | — |
| Honorable Mention | $1,000 | 3 | all | — |
| **Bonus: Best Codelab / Tutorial** | $3,500 | 1 | any eligible entrant | — |
| **Bonus: Best Use of QNX-specific Technologies** | $3,500 | 1 | any eligible entry | — |
| Community Choice | swag + blog/social feature | 1 | all, public vote | — |

**Stacking rule:** a project can win at most **1 overall** (Grand, category or honorable mention) **+ 1 bonus + Community Choice**. Maximum cash for one project is $13,500.

### D2. The five categories (pick exactly one)

| Category | Definition | Fit for us |
|---|---|---|
| Robotics & Medical | Real-time apps where timing, safety or reliability is critical | Needs hardware and timing proof. Not our entry. |
| Automotive & Mobility | Software-defined vehicle and mobility apps | Likely the most crowded, since it is QNX's home market. Not our entry. |
| Low-level Software | BSP components or drivers built with the QNX DDK | Needs DDK and target work. Not our entry. |
| **Developer Tooling & Host Tools** | Tools that make building for QNX easier, **on the host or the target** | **Our entry.** "On the target" matters: a target-side helper is also allowed in this category. |
| Open-Source Contribution & Ports | Port or upstream contribution. **New repo created during the period, not a fork**, upstream referenced by URL, PR URL if any | Not our entry. |

### D3. The bonus prizes are underpriced opportunities

- **Best Codelab / Tutorial ($3,500).** Open to any entrant with an eligible submission. The codelab must be **authored during the submission period** and teach a task **on or for QNX 8.0**. It **doesn't need to relate to our project**, and it is entered by URL in a dedicated form field. Model it on [QNX Codelabs](https://qnx.github.io/codelabs/). A tutorial such as *"Make QNX 8.0 startup wait for a device: SLM dependencies vs pathname waits, step by step"* uses knowledge we already have. Estimated effort is 3–4 h. **This is the highest return per hour left in the contest.** One caveat: the stacking rule allows one bonus, so if we win this one we can't also win the other bonus.
- **Best Use of QNX-specific Technologies ($3,500).** The list explicitly names **"startup and boot customization"**, along with message passing, resource managers, microkernel, real-time services and security policies. SLM is QNX's startup and launch system, so our domain is named in the prize text. Sophistication on the platform is what's judged, and running against a real QNX target strengthens the case.

### D4. Competition density (estimates, labelled)

- **4,878 registered participants** (main page, 13 Dec). On Devpost, most registrants never submit. *Assumption:* 5–15% submit, i.e. roughly 250–700 projects across five categories.
- There are 16 cash slots in total. Category prizes are the realistic target: 2 per category, plus the 3 honorable mentions and the Grand Prize drawn from all entries.
- The project gallery is **not published yet** (checked 13 Dec), so the field can't be counted. Public neighbours we already know: BootWave and Boot Order Atlas (startup review), Faultline, Recovery Lab and CANopy (recovery), qnx-mcp (crash diagnostics). See `docs/selection-evidence.md`. Startup and boot tooling is **not empty**: our edge has to come from QNX-genuine depth and a clearer story, not from the topic.

---

## Part E. Rules that can disqualify us (each one checked against our repo)

| # | Rule (source) | Our status / action |
|---|---|---|
| 1 | Age 18+; not resident in an excluded country (Brazil, Russia, Crimea, Cuba, Iran, North Korea, other OFAC-sanctioned). Not an employee or family member of BlackBerry, Devpost or a judge's employer (§3) | India is eligible. Confirm each teammate is 18+. |
| 2 | Project **new since 2 Nov 2026**, or significantly updated during the period with an explanation (§4) | Repo commits date from 12–13 Dec 2026. Created within the period. |
| 3 | No **financial or preferential support** from the sponsor, including a commercial licence from them (§4) | Use only the free non-commercial QNX Everywhere licence. |
| 4 | Public repo on GitHub, GitLab or Bitbucket with an **OSI licence visible in the About section** (§4) | MIT `LICENSE` exists. After pushing, confirm GitHub shows "MIT license" in the About sidebar. |
| 5 | Repo must show the project **genuinely builds for or runs on QNX 8.0**, "not merely that QNX 8.0 is named in the README" (§4) | **Weakest point.** Today the tool runs on Windows with no QNX SDK or target. Mitigations are in Part G. |
| 6 | Build/run instructions state **QNX version, target (hardware or QEMU), toolchain** (§4) | README covers host and Python. It must state explicitly: "QNX SDP 8.0 SLM configuration format; target: QEMU x86_64 (if validated) or host-only; toolchain: Python 3.9+ standard library." |
| 7 | Video **< 3 min**, public on **YouTube**, shows it working **on the device it was built for**, no third-party trademarks or copyrighted music without permission (§4) | Device = Windows host (plus QEMU if added). Use no music, or music we own. Avoid showing unrelated brand logos. Check playback while signed out. |
| 8 | **Evidence of QNX use** explained, with files, functions, output or video moments named (§4) | Add a "Where to verify the QNX connection" section to the description with paths and timestamps. |
| 9 | **All materials in English**, or full translations (§4) | English throughout. |
| 10 | Third-party SDKs, APIs and data used under their terms (§4) | QNX docs are quoted for semantics. Don't copy large doc passages into the repo. Fixtures are our own. |
| 11 | Original work, solely owned; open-source components allowed if the licence is complied with and we build upon them (§4, §7) | Fine. |
| 12 | If the project needs **hardware not widely available**, the sponsor may demand physical access (§4) | Not applicable. QEMU, a Pi 5 or a laptop are all widely available. |
| 13 | **Multiple submissions** allowed only if each is "unique and substantially different" (§4) | Possible: SLM checker + a separate migration tool. Each would need its own repo, video and description. Only worth doing if both are strong. |
| 14 | Team: one eligible **Representative** submits; prizes are paid to them and they split it; all teammates must **accept their invitations** (§3, §8, Update 8 Dec) | Decide the Representative. Invite teammates in Devpost "Manage Team" and confirm they accept before 15 Dec. |
| 15 | Winners must complete affidavit and tax forms within **10 business days**; Indian residents likely need a **W-8BEN**; the winner pays wire and FX fees; withholding possible (§8) | Note for February. |
| 16 | Public voting: **no vote manipulation**, no multiple accounts, no paying voters (§6) | Share the project honestly between 15–29 Jan. Asking real people to vote is allowed. |
| 17 | Ambiguity: send a **written request for clarification** before the deadline (§11.6) | Ask in [QNX Discord](https://discord.gg/Jj4EkkrFTT) or email the hackathon manager (contact on main page): "Does a Windows host tool that analyzes QNX SLM configuration, validated against QEMU, meet the 'genuinely builds for or runs on QNX 8.0' bar?" Ask early on 14 Dec. |
| 18 | Sponsor gets a non-exclusive licence to use the entry for judging, and may promote our names and likeness for 3 years (§7, §10) | Accepted by submitting. We keep our IP. |

---

## Part F. Official submission checklist (merged from rules + 8 Dec and 24 Nov updates)

- [ ] Project runs on QNX 8.0, or is a host tool supporting QNX 8.0 development
- [ ] Category selected: **Developer Tooling & Host Tools**
- [ ] Repo public (GitHub/GitLab/Bitbucket), open-source licence shown at the top of the page
- [ ] All source, assets, build and run instructions in the repo
- [ ] Instructions list **QNX version, target (hardware or QEMU), toolchain**
- [ ] Description tells reviewers **where to find the QNX connection** (files, functions, outputs, video timestamps)
- [ ] Video public on YouTube, **under 3 min**, shows the project working, English, no unlicensed music or trademarks
- [ ] All teammates **accepted invitations**
- [ ] *(Ports only)* new non-fork repo, upstream URL, PR URL
- [ ] *(Codelab bonus)* codelab URL in its own form field
- [ ] *(Existing project)* explain what changed during the period (not needed: our repo is new)
- [ ] All materials in English
- [ ] Submitted before **15 Dec 10:30 p.m. IST** (internal), receipt confirmed. Organizer warning: *"Video uploads and final checks can take longer than you expect."*

---

## Part G. What this means for our entry (PM verdict)

> **Superseded on 13 Dec, evening:** after the competitor scan, the recommendation changed to an SLM → QPLMS migration assistant. See [04-ideas.md](04-ideas.md). The rubric analysis below still applies.

**Current asset:** QNX SLM Readiness Review. It is a Windows Python CLI that compares two QNX 8.0 SLM XML revisions and flags a lost pathname wait even when the dependency edges are unchanged. It has 12 tests and a PASS → REGRESSION → PASS demo. The open pivot under investigation is QPLMS recovery migration review (`docs/selection-evidence.md`).

**Scored honestly against the rubric today** (0–5 per criterion, my judgment from the evidence above):

| Criterion | Now | Why | Cheapest move to +1 or +2 |
|---|---|---|---|
| Tech Implementation | 2 | Correct semantics and tests, but no QNX SDK or target anywhere. A judge reads it as "names QNX". | **Run the baseline and candidate SLM configs on QNX 8.0 in QEMU** and show the actual launch-order difference (or the readiness wait being honoured) on video. That single clip converts the tool's verdict into a demonstrated QNX truth. If QEMU setup fails by 14 Dec midday, at least validate that our XML is accepted by the real `slm` on target. |
| Design | 2 | CLI text output only. | A one-page HTML or Markdown report (verdict, chain diagram, exact line, suggested fix) plus a GitHub Action or pre-commit example. That completes "review → decide → fix → rerun". |
| Potential Impact | 2–3 | Clear user and moment, but no field evidence. | One sentence of practitioner validation (Discord or LinkedIn reply from a QNX integrator, quoted with permission), plus a labelled cost scenario. State why on QNX: startup ordering is a product guarantee customers depend on. |
| Innovation & AI | 2–3 | Non-obvious failure mode, no AI angle. | Optional: an "explain this finding" layer that turns the deterministic finding into a plain-English review comment, clearly marked as non-authoritative. Medium value. Only do it if the first three moves are done. |

**Recommended plan for the remaining ~51 h** (the user decides at the next gate):
1. **14 Dec, morning (≤ 4 h): QEMU spike.** Boot QNX 8.0 in QEMU from QNX Everywhere and run the two fixtures under `slm`. GO if a visible difference is captured. Else fall back to "host-validated" wording. This is the decisive move for Stage 1 and the top criterion.
2. **14 Dec, afternoon: product polish.** Report output and CI example, README "QNX version / target / toolchain" block, "Where to verify the QNX connection" section.
3. **14 Dec, evening (3–4 h): codelab** on SLM dependencies vs pathname waits, for the $3,500 bonus. It doubles as documentation judges will read.
4. **15 Dec: record video, publish repo, submit by 10:30 p.m. IST.**
5. **Decide the QPLMS pivot by 14 Dec 10:00 IST at the latest.** Without a QPLMS target trace by then, keep SLM as the entry. Building a second product from zero in under 40 h while also polishing would put both at risk.

**Weakest point a judge would attack:** *"This runs on Windows and never touches QNX. How do you know your verdict matches what QNX actually does?"* Everything in step 1 exists to answer that question on camera.

---

## Part H. Resources (official)

- Free SDK: [QNX Everywhere](https://qnx.software/en/developers/get-started/qnx-everywhere) (SDP 8.0, Developer Desktop, Hypervisor; non-commercial)
- [Quick Start Guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/about.html) (organizer estimates 45 min to a first program on a target or QEMU) · [QNX Everywhere docs](https://www.qnx.com/developers/docs/qnxeverywhere/index.html) · [Full 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.nav/topic/bookset.html)
- [QNX Toolkit for VS Code](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxtoolkit.user_guide/topic/quickstart_guide.html) · [Build session recording: QNX 8.0 with VS Code](https://www.youtube.com/watch?v=wED19xeEhUg)
- [DDK guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.ddk/topic/about.html) · [Linux Porting Guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.qpg/topic/about.html) · [BSPs](https://blackberry.qnx.com/en/developers/board-support-packages)
- Inspiration: [Codelabs](https://qnx.github.io/codelabs/) (template for the bonus) · [GitLab sample projects](https://gitlab.com/qnx/projects) · [sample apps](https://gitlab.com/qnx/sample-apps) · [QNX GitHub](https://github.com/qnx) · [ports dashboard](https://oss.qnx.com/) · [qnx-ports](https://github.com/qnx-ports) · [Developer Blog](https://qnx.software/en/blog?type=qnx+everywhere) · [free training](https://learning.qnx.com/)
- Support: [QNX Discord](https://discord.gg/Jj4EkkrFTT) (the organizer's main support channel)

---

## Gate 0 summary

- Rubric: **published**, 4 criteria, equal weights (25 each), after a pass/fail QNX-viability screen. Tie-break order: Tech → Design → Impact → Innovation.
- Deliverables, deadline and eligibility are fully known (Parts B, E, F).
- Unknowns: team roster, hours available per person, and whether we have a working QNX 8.0 QEMU image yet.
- **Decision: GO**, with the QEMU validation spike as the first action of Stage 8 work.
