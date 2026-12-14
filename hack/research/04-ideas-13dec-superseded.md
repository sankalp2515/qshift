# Concept decision, 13 Dec 2026 (evening)

**Recommendation: build "SLM → QPLMS migration assistant with on-target equivalence proof".** It combines our working SLM parser with Codex's QPLMS insight. Codex proposed migrating HAF to QPLMS. I move the source side to SLM, because SLM is what QNX 8.0 developers in this contest actually use, and it is config-to-config, which we can build in the time left.

## Why the current SLM checker is no longer good enough

The Developer Tooling field is already crowded with **host-side static checkers for QNX boot configuration**. I found at least 15 published entries on 13 Dec: [qnx-ifs-lint](https://devpost.com/software/qnx-ifs-lint), [QNX Buildfile Studio](https://devpost.com/software/qnx-buildfile-studio-mkifs-buildfile-checker), [forge8](https://devpost.com/software/forge8-qnx-sdp-8-0-build-generator-validator), [QNX Boot Workbench](https://devpost.com/software/qnx-boot-workbench), [qnx8-lint](https://devpost.com/software/qnx8-lint-qnx-8-0-safety-ipc-auditor), [qnx-lens](https://devpost.com/software/qnx-lens-see-inside-your-qnx-boot-image-before-you-boot-it/updates/902001) ("prove boot order"), [qnxkit](https://devpost.com/software/qnxkit), [qnx-bld](https://devpost.com/software/qnx-bld-host-side-developer-tools-for-qnx-8-0), [QNX Build Doctor](https://devpost.com/software/qnx-build-doctor), [qnxcheck](https://devpost.com/software/qnxcheck-host-side-static-analysis-toolkit-for-qnx-8-0), [qnxprobe](https://devpost.com/software/qnxprobe-qnx-8-0-readiness-checker), [qnx-devkit](https://devpost.com/software/qnx-devkit-host-side-tooling-for-qnx-neutrino-8-0), [QNXForge Studio](https://devpost.com/software/qnxforge-studio), [QNX Doctor](https://devpost.com/software/qnx-doctor-eaubz5), plus [BootWave](https://devpost.com/software/bootwave) and [Boot Order Atlas](https://devpost.com/software/boot-order-atlas), which cover SLM and startup-dependency review. A judge who sees our checker after those reads "another linter". Its real distinction (a lost wait with unchanged dependencies) is too fine to survive a 3-minute video.

## Evidence for concept C

| Claim | Evidence |
|---|---|
| QPLMS is new, strategic and safety-certified | Introduced in SDP 8.0.5 ([release notes](https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.5_prod_release_notes/8.0.5_rn.html)). The overview calls it "a safety-certified process launcher" ([overview](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_overview.html)). HAM is deprecated in its favour ([notice](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.discontinuation_notice/topic/general.html)). |
| Official migration help exists only for HAF, not SLM | The [migration guide](https://qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) covers 5 HAF scenarios. It says most of them also require moving "the launch action … from their current launcher (e.g., boot script, shell script, slm)" to plms, with no SLM mapping given. **Gap.** |
| Real developers are asking about it | NVIDIA DRIVE AGX Thor developer, 25 Nov 2026: found SLM but not PLMS on DRIVE OS QNX 7.2.6 and asked when it ships ([forum](https://forums.developer.nvidia.com/t/drive-os-qnx-7-2-6-nsr-missing-qnx-plms/390238)). The poster believes SLM "will be deprecated". **QNX's notice does not say that: never claim it.** |
| SLM users exist right here | Contest entries using SLM: [CANopy](https://devpost.com/software/canopy-a-qnx-8-0-incident-recorder-for-can-driver-crashes), [Unspilt](https://devpost.com/software/unspilt), [Puncture](https://devpost.com/software/puncture), [Has Your Walk Changed?](https://devpost.com/software/has-your-walk-changed), [Cold-Chain Guardian](https://devpost.com/software/cold-chain-guardian). |
| QPLMS runs on SDP targets in practice | An entrant's repo runs `cam_drv` under PLMS "from the SDP", with measured restarts ([rearview-guard](https://github.com/Yeahoon-Kim/rearview-guard)). |
| Semantics really differ | QPLMS `session` dependencies stop clients when the server stops, while `stateless` ones do not ([states](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_comp_states.html)). A naive conversion can boot cleanly and still recover differently. That difference is the demo. |
| No direct competitor found | Searches of Devpost and public code for QPLMS/plms tools returned none (13 Dec). Treat as a hypothesis: the gallery is unpublished. |

## Scores (script output, `hack/research/concept-scores.json`, judge criteria scaled to 80)

| Concept | Total /100 |
|---|---|
| **C. SLM → QPLMS migration + target equivalence proof** | **77.6** |
| B. HAF → QPLMS recovery review (Codex) | 61.6 |
| A. SLM readiness checker (current) | 52.8 |

Scores are my 1–5 judgments. C wins on all four judge criteria. Its only weaker line is feasibility (3/5), because we still need to install the QNX SDK and QEMU. Neither is on this machine as of 13 Dec 19:40 IST.

## What the product does (one line per step)

1. **Read** an existing SLM XML (our parser already handles components, dependencies and pathname waits).
2. **Convert** it to a QPLMS config: `depend` → `depend = ["x:session|stateless"]`, waits → `waitfor_pathname(...)`, restart policy → `task "recovery"`.
3. **Report** every mapping as *exact*, *changed behaviour* (e.g. the session-vs-stateless choice) or *no equivalent*. It never silently approves.
4. **Prove** it on QNX 8.0 in QEMU: boot with SLM, then with the generated QPLMS config, kill the server, and compare launch and restart order from `slmctl` and `slog2info -b plms`.

Demo "whoa" moment: both configs boot identically. Kill the server, and the clients behave differently. The tool predicted that before boot and names the line to change.

## Gate 4 risks and kill criteria

- **14 Dec 13:00 IST:** if QNX SDP 8.0 + QEMU are not booting a target with both `slm` and `plms` available, **drop step 4**. Ship steps 1–3 labelled "host-side, documented semantics" (still unique, but weaker on Tech Implementation).
- If `plms` is not in the free QNX Everywhere packages, fall back to concept A plus polish. Don't build a converter for a runtime no judge can run.
- Scope: support only the SLM subset our parser covers. Report anything else as "not converted".

## Review of Codex's deck "The restart test" (6 slides, read 13 Dec 19:55 IST)

**What Codex gets right, and we keep:**
- The demo moment. "Both versions can boot"; a `session` client is stopped with its server while a `stateless` client keeps running. This is the same failure concept C is built around, so both analyses landed on the same proof.
- Evidence discipline. Every slide note cites QNX docs, and the deck claims no adoption it doesn't have.
- The "why now". HAF is officially deprecated in favour of QPLMS. That is a stronger timing signal than SLM, which is **not** deprecated.

**Where it would lose with the judges:**
1. **It is a test case, not a product.** Slide 5 ships "a versioned requirement and two configurations". Design asks for "a complete, coherent product experience, not just a technical proof of concept". A fixture set scores like a proof of concept.
2. **The input is hard to get.** HAF lives in C API calls inside application code (`ham_attach`, `ham_action_restart`…), and the plan also needs a hand-written "versioned requirement". Nobody in the contest field uses HAF, so there are no real configs to run it on.
3. **Its own gate probably sends us back to the weakest entry.** Gate 02 needs "an independent QNX practitioner" within ~51 h. If that fails, the deck says to keep the SLM checker, which is the crowded linter category.
4. **One claim needs checking.** Slide 3 says the session client "stops *before* the server stops". The docs say the client is stopped when a stateful dependency stops ([states](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_comp_states.html)). They don't specify the order. Verify it on the target before saying it on stage.
5. Nothing answers "why a real-time foundation like QNX" (Impact) or the AI half of the Innovation criterion. That's fixable in the pitch.

**Merged plan (final recommendation):** one tool, two inputs, one QPLMS equivalence check.
- **Input 1 (core): SLM XML.** We already have the parser, contest entrants already use it, and it's config-to-config.
- **Input 2 (stretch, from Codex): the HAF subsystem pattern** (migration guide scenario 5), extracted from the documented `ham_*` calls. This gives the pitch Codex's official "why now".
- **Output:** a QPLMS config, a mapping report (exact / changed behaviour / no equivalent), and a QEMU trace for the correct, changed and restored configs. That covers Codex's three-configuration proof.
- **Gates:** keep Codex's gate 01 (a QNX 8 trace reproduces the difference) as the hard gate, by 14 Dec 13:00 IST. Make gate 02 (practitioner) a bonus for the Impact score, not a blocker: one Discord reply quoted with permission is enough.

## Where Codex's work still counts

Codex's research is the source of the QPLMS idea, the competition history and the HAF scenario analysis. HAF → QPLMS (scenario 5) can be a stretch goal in the same tool once SLM works.
