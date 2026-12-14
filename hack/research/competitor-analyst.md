# Competitor analysis: QNX Global Hackathon 2026 concepts A-G

Date: 14 Dec 2026. Method: web search plus Firecrawl search of devpost.com/software and github.com. Counts come from search hits, not from the full gallery. The gallery page (qnx.devpost.com/project-gallery) returned 403 to fetch and an empty list to scrape, so every count is a lower bound. "Unverified" means seen only as a search snippet or not opened.

## Competition by level (shared across concepts)

| Level | Name | URL | What it does | Price | Serves segment? |
|---|---|---|---|---|---|
| L0 | Read QNX docs, hand-edit configs, trial and error in QEMU | n/a | Slow, but it is what every developer does today | Time | Yes, it is the default |
| L0 | `mkifs` `autoso` list mode, `ldd`, `DL_DEBUG` | https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.building/topic/buildfiles/autoso.html | Reports missing shared libraries. Docs say it does not say which binary needs the library | Included in SDP | Yes |
| L0 | `secpolgenerate` + `mkqnximage --secpol` | https://www.qnx.com/developers/docs/8.0/com.qnx.doc.security.system/topic/manual/security_policy_maintenance.html | Observes a running system and emits policy. Docs: "not designed to generate a security policy that you can use as is" | Included | Yes |
| L0 | QNX HAF to QPLMS migration guide | https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html | Five HAM scenarios with config snippets. Covers HAM only | Free docs | Yes |
| L0 | QNX Porting Guide (system-call replacement matrix, dependency mapping) | https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.qpg/topic/porting_Sys_call_replacement.html | Maps epoll to poll+ionotify and similar. Manual lookup | Free | Yes |
| L1 | QNX Toolkit for VS Code | https://qnx.software/en/blog/2026/qnx-toolkit-for-vs-code | Targets, debug, profile, trace, projects. No SLM, PLMS, secpol or porting scanner features seen in docs | Free | Yes (primary IDE) |
| L1 | Momentics IDE (System Builder, System Profiler) | https://www.qnx.com/products/neutrino-rtos/qnx-momentics.html | Image building GUI, profiling. Eclipse-based, being superseded by the Toolkit | Included | Partly |
| L1 | qnx-ports build-files | https://github.com/qnx-ports/build-files | Ready ports of open-source packages with CI dashboard | Free | Yes (reuse, not scanning) |
| L1 | qnx/qnx-agent-skills (official) | https://github.com/qnx/qnx-agent-skills | 7 agent skills for porting Alpine packages. No mention of secpol, SLM, PLMS or mkifs | Free | Yes |
| L2 | Generic Linux-to-RTOS porting by hand, grep for epoll | n/a | Common workaround | Time | Yes |
| L2 | Generic LLM coding assistants (Copilot, Claude, Cursor) | n/a | Hallucinate QNX specifics without grounding | Subscription | Partly |
| L3 | Other hackathons, day jobs, evaluating Zephyr or Linux RT instead | n/a | Same attention | n/a | n/a |
| L4 | Buying QNX commercial support or training | https://qnx.software/en/developers/get-started/training/course-modules | Same budget | Paid | n/a |

## Per-concept analysis

### A. SLM startup config linting
- Direct: BootWave https://devpost.com/software/bootwave (generates SLM config plus BSP fragment), Boot Order Atlas (named in prior notes, URL not re-verified), qbom https://devpost.com/software/qbom (reads SLM components and dependencies from an image), Boot Ledger https://devpost.com/software/boot-ledger (wait/timing drift in buildfiles).
- Indirect: the whole IFS lint field (see E) already checks boot order and `waitfor`, which overlaps SLM ordering. QNX docs for `slm`/`slmctl`.
- Workaround: `slmctl listall`, `slog2info`, reading the XML, booting QEMU.
- Crowdedness: 3 SLM-specific tools plus 15 IFS or boot linters (see E). A further 8 entries only use SLM as a launcher: Cold-Chain Guardian https://devpost.com/software/cold-chain-guardian, CANopy https://devpost.com/software/canopy-a-qnx-8-0-incident-recorder-for-can-driver-crashes, Has Your Walk Changed https://devpost.com/software/has-your-walk-changed, Puncture https://devpost.com/software/puncture, Holdover https://devpost.com/software/holdover-tmw0ps, GhostBoard https://devpost.com/software/ghostboard-t1cngj, When the AI Crashes https://devpost.com/software/when-the-ai-crashes-the-robot-doesn-t, Unspilt https://devpost.com/software/unspilt. Crowdedness: very high.
- Open gap: a checker that proves behaviour under failure (restart storms, `-R` rate limits, dependency kill propagation) on a real target, not static rules. Thin and arguable.

### B/C. SLM or HAM to QPLMS migration, plus restart and recovery testing
- Direct (migration): none found for HAM or SLM to QPLMS. Closest are 7.1 to 8.0 migrators: QNX Migration Proof https://devpost.com/software/qnx-migration-proof, NeutrinoGuard 8 https://devpost.com/software/neutrinoguard-8, QNXForge Studio https://devpost.com/software/qnxforge-studio, QScope https://github.com/suptoo/qscope (io-pkt to io-sock). None touches plms config.
- Direct (QPLMS use): only Safety Island https://devpost.com/software/safety-island (uses QPLMS to supervise a process; not a tool).
- Direct (restart/recovery testing): qnx-resmgr-restart-test https://devpost.com/software/qnx-resmgr-restart-test, QNX Recovery Lab https://devpost.com/software/qnx-recovery-lab, Rollback Relay https://devpost.com/software/rollback-relay (OTA rollback via HAM), CANopy (above), Faultline (from earlier notes, URL not re-verified), QNX Lifeline Lab https://devpost.com/software/qnx-lifeline-lab.
- Indirect: official HAF-to-QPLMS guide (covers `ham_attach`, heartbeat, subsystem scenarios), `plmsctrl` debug utility, `slog2info -b plms`.
- Workaround: read the guide, rewrite by hand, kill the process and watch.
- Crowdedness: migration 0 for QPLMS (3 for 7.1 to 8.0); QPLMS-specific 1; restart testing 5 to 6, mostly for resmgrs and SLM. Crowdedness: low for QPLMS migration, medium for restart testing.
- Open gap: SLM (or HAM) to QPLMS config translation with a before/after restart-behaviour check on target. QPLMS is new (SDP 8.0.5), safety-certified, and its migration guide covers only HAM. Risk: the audience is small, and a judge may not know SLM-vs-PLMS history. Official guide already covers HAM scenarios by hand.

### D. Linux to QNX porting assistance
- Direct scanners (16 found): qport https://devpost.com/software/qport (also runs scanner on QNX 8 in QEMU), qnx-portkit https://devpost.com/software/qnx-portkit, QNX Port Doctor https://devpost.com/software/qnx-port-doctor-wxvymb, landfall https://devpost.com/software/landfall-40unx9, qnx-portwise https://devpost.com/software/qnx-portwise, qnx-doctor https://devpost.com/software/qnx-doctor-agdjs5, Forze QNX Studio https://devpost.com/software/forze-qnx-studio (21 Linux-isms), PortScout https://devpost.com/software/portscout (43 doc-cited differences, generates qcc build files), qnx-portscout https://devpost.com/software/qnx-portscout, qnxcheck https://devpost.com/software/qnxcheck-host-side-static-analysis-toolkit-for-qnx-8-0, qnx-port-scout https://devpost.com/software/qnx-port-scout, portcedent https://devpost.com/software/portcedent, QNX Integration Advisor https://devpost.com/software/qnx-integration-advisor, QNX Build Doctor https://devpost.com/software/qnx-build-doctor-8r532c, ntoscout https://devpost.com/software/ntoscout, PortDoctor https://devpost.com/software/portdoctor.
- Other porting entries: Shimyard https://devpost.com/software/shimyard (epoll/TLS shims), setup-qnx https://devpost.com/software/setup-qnx (GitHub Action running upstream tests on QNX), Redis 7.4.5 on QNX https://devpost.com/software/redis-7-4-5-on-qnx-8-0, mavlink-router for QNX https://devpost.com/software/mavlink-router-for-qnx.
- Indirect: QNX Porting Guide, qnx-ports build-files, qnx-agent-skills (official, Alpine-focused), AI MCP servers (G).
- Workaround: compile, read first error, grep, repeat.
- Crowdedness: 16 scanners plus 4 adjacent. Saturated. Several already run on QEMU, so "tested on target" no longer differentiates.
- Open gap: effectively none for scanning. Only differentiated angle left is shims that make code run unchanged (Shimyard owns it) or upstream CI (setup-qnx).

### E. mkifs buildfile and image doctoring
- Direct (15 found): qnx-ifs-lint https://devpost.com/software/qnx-ifs-lint, qnxboot https://devpost.com/software/qnxboot (flags missing shared library; boots in QEMU), QNX ImageLens https://devpost.com/software/qnx-imagelens (dependency DAG, missing libs), forge8 https://devpost.com/software/forge8-qnx-sdp-8-0-build-generator-validator, BootLens https://devpost.com/software/bootlens-p8lq1z, qnx-bld https://devpost.com/software/qnx-bld-host-side-developer-tools-for-qnx-8-0, qbom, Boot Ledger, IFS Lens https://devpost.com/software/ifs-lens, QNX Build Doctor https://devpost.com/software/qnx-build-doctor, QNX Boot Workbench https://devpost.com/software/qnx-boot-workbench, QNXForge Studio, QNX Buildfile Studio https://devpost.com/software/qnx-buildfile-studio-mkifs-buildfile-checker, qnx-lens https://devpost.com/software/qnx-lens-see-inside-your-qnx-boot-image-before-you-boot-it/updates/902001, QNX-PULSE 8.0 https://devpost.com/software/qnx-pulse-8-0.
- Indirect: `mkifs` `autoso`, `ldd`, `DL_DEBUG`, Momentics System Builder, `mkqnximage`.
- Workaround: `autoso=list`, boot in QEMU, read the kernel/ldqnx error.
- Crowdedness: 15 or more. Saturated.
- Open gap: none worth chasing. Missing-library detection is done by at least 3 entries.

### F. Security policy (secpol) least-privilege generation
- Official: `secpolgenerate` generates from observed behaviour, usually while running permissive; docs say its output is "not designed to ... use as is" and needs human review of every rule (https://www.qnx.com/developers/docs/8.0/com.qnx.doc.security.system/topic/manual/security_policy_maintenance.html). `/dev/secpolgenerate/unused` lists rules to prune. Limits: it only sees behaviour that ran during observation, cannot monitor its own use, and rewriting rules compactly (wildcards) is manual.
- Direct: QScope https://github.com/suptoo/qscope (static audit of `.secpol` for wildcard `allow *`, root ability, broad pathspace; generates replacements; Devpost page not confirmed; demo video https://www.youtube.com/watch?v=VK-JIWHGXRo). No other dedicated secpol tool found.
- Users, not tools: Latewatch https://devpost.com/software/latewatch (has secpolgenerate tutorial; curated by script), Has Your Walk Changed (per-program types).
- Workaround: `mkqnximage --secpol=develop`, run workload, `secpolgenerate`, hand-edit, `--secpol=secure`, iterate on denials (Latewatch hit missing `public_channel` this way).
- Crowdedness: 1 dedicated tool, 2 tutorial-level users. Low.
- Open gap: turn a denial loop into a deterministic one: tighten the generated policy, diff against observed use and `unused`, replay the workload under `secure`, report which denials remain and why. Needs real QNX target evidence. Hard to do in about 2 days and hard to demo in 3 minutes, and QNX could improve secpolgenerate itself.

### G. AI assistants for QNX development
- Direct (about 9 found): qnx-mcp (two Devpost pages) https://devpost.com/software/qnx-mcp-let-an-ai-agent-drive-qnx-8-0 and https://devpost.com/software/qnx-mcp-give-your-ai-coding-agent-a-qnx-target (21 typed tools, GitHub NikhilGogu/qnx-mcp, includes porting checks and a codelab), QNX Agent Bridge https://devpost.com/software/qnx-agent-bridge-2m0fu9 and https://devpost.com/software/qnx-agent-bridge, QNX Host MCP (compile plus QEMU run; listed via aggregator, Devpost URL unverified), QNX MCP Copilot https://lobehub.com/mcp/tedin7-qnx-mcp-copilot, QNXPulse https://lobehub.com/mcp/luconyang-qnxpulse, qnx-lens MCP, QNX Test Farm https://devpost.com/software/qnx-test-farm-ai-orchestrated-qnx-8-0-regression-grid, MCP-Forge https://devpost.com/software/mcp-factory (generic).
- Official/indirect: qnx/qnx-agent-skills (Alpine porting), QNX docs, generic LLM assistants.
- Workaround: paste docs into Claude or Copilot, accept hallucinated APIs.
- Crowdedness: high (about 9). 
- Open gap: grounded knowledge for areas the agent skills skip (SLM/PLMS config, secpol, mkifs), not another transport. Weak as a standalone entry because the MCP shell is already built several times.

## Top competitors in detail (L0-L2)

### secpolgenerate and the QNX security docs
Strengths: official, on-target, observes real behaviour. Common complaint (docs): "not designed to generate a security policy that you can use as is." Gap: no pruning/tightening report, no regression replay.

### QNX HAF-to-QPLMS migration guide
Strengths: authoritative, five scenarios with config snippets, safety-certified target. Complaint (inferred from scope, not a review): covers HAM only; SLM users get no mapping. Gap: SLM and mixed setups, and restart-behaviour verification.

### qport / PortScout / qnx-portscout cluster
Strengths: doc-cited rule sets, generate qcc build files, some run on QNX. Complaint: not found in reviews (hackathon entries have no reviews). Gap: little left; the cluster overlaps heavily.

### qnx-mcp (NikhilGogu)
Strengths: 21 typed tools, codelab, eval protocol, includes porting checks. Gap: not config-aware for SLM/PLMS/secpol.

### QNX Toolkit for VS Code
Strengths: official, free, target navigator, profiler, trace. Complaint (docs known issues): crashes on very large `.kev` files; Windows pause limitation. Gap: no launcher/policy/migration tooling.

## Dead attempts
- gitlab.com/qnx/ports is deprecated in favour of github.com/qnx-ports/build-files (https://gitlab.com/qnx/ports). Not a failure, but it shows QNX's own porting assets are moving, and older third-party porting notes go stale.
- HAM is being replaced by QPLMS (migration guide above). Anything built only on HAM has a shrinking base. That explains why a HAM/SLM to QPLMS gap exists: the target is new (SDP 8.0.5).
- No shut-down startups in this niche found. Unverified whether earlier QNX hackathon projects (cuHacking, Hack the North) ever shipped beyond the event.

## Platform / bundling risk
- High for D and G: QNX already ships agent skills for porting (github.com/qnx/qnx-agent-skills) and a porting guide; adding an epoll-to-ionotify scanner to the VS Code Toolkit would be easy.
- Medium for F: QNX could improve secpolgenerate (it already has `/dev/secpolgenerate/unused` and `keep` options).
- Medium for B/C: QNX could extend the migration guide to SLM. But a config translator plus restart proof is more than a doc page.
- Low for E: docs already have `autoso`, so QNX sees it as solved.

## Feature-gap matrix
Legend: yes / partial / no. "Unverified" = snippet only.

| Pain / dimension | Status quo (docs + QEMU) | Official tools | Hackathon cluster |
|---|---|---|---|
| A. SLM static checks | no | no (partial via `slmctl`) | yes (BootWave, qbom, 15 IFS linters) |
| A. SLM behaviour under failure on target | partial | no | partial (CANopy, Has Your Walk Changed demos, not checkers) |
| B. SLM to QPLMS config translation | no | no (HAM only, manual) | no (none found) |
| B. HAM to QPLMS | partial (manual guide) | partial (guide) | no |
| C. Restart/recovery test with pass/fail | partial | no | partial (resmgr-restart-test, Recovery Lab) |
| D. Linux-ism scan with QNX fix | partial (porting guide) | partial (qnx-agent-skills, Alpine only) | yes (16 tools) |
| D. Build and test on QNX in CI | no | partial (qnx-ports CI for its own ports) | partial (setup-qnx, qport on QEMU) |
| E. Missing shared libs in image | yes (`autoso`, `ldd`) | yes | yes (3 or more) |
| E. Buildfile lint | no | partial (Momentics System Builder GUI; unverified depth) | yes (15) |
| F. Generate initial secpol | yes (`secpolgenerate`) | yes | partial (Latewatch tutorial) |
| F. Tighten and verify least privilege | no (manual) | no | partial (QScope static audit; unverified) |
| G. AI assistant with live target | no | partial (agent-skills, porting only) | yes (about 9) |
| G. AI grounded in SLM/PLMS/secpol | no | no | partial (qnx-mcp includes some checks) |

## Gaps (every column no or partial)
1. SLM or HAM to QPLMS translation with a target restart check (B/C). No hackathon entry, official guide covers HAM only and by hand.
2. Tightening and replay verification of a generated secpol policy (F). Official tool says its output needs hand review; one static auditor found.
3. Restart/recovery testing specific to QPLMS repair semantics (C), not resmgr restarts.
4. AI grounding on QPLMS/secpol/SLM (G), a content gap, not a transport gap.

## Ranking: gap we can own
1. **B/C QPLMS migration + restart equivalence.** Zero direct entries, new official target, bonus "Best Use of QNX-specific Technologies" fits, official guide leaves the SLM source side open. Risks: needs on-target QPLMS evidence (QEMU spike), small audience, QNX may extend the guide. An existing experiment sits in `E:\Codex Projects\QNX\experiments\qplms-restart`.
2. **F secpol tighten-and-replay.** One thin competitor, strong QNX-specific story (security types, abilities), official tool admits its limit. Risks: needs a QEMU target with `--secpol=secure` iterations; harder to demo in 3 minutes.
3. **G grounded assistant for SLM/PLMS/secpol knowledge.** Content gap is real, but about 9 MCP entries and QNX's own skills repo make the shell crowded. Better as a feature of 1 or 2 than as the entry.
4. **A SLM checking.** Very crowded (3 SLM tools, 15 boot linters). Only survives as a behaviour-under-failure angle, which overlaps with 1.
5. **D porting.** Saturated (16 scanners). Skip.
6. **E mkifs doctoring.** Saturated (15+). Skip.

Judge question to prepare for: "How is this different from the 15 boot linters and the official HAF-to-QPLMS guide?" Answer needs to be a target-run equivalence result, not a static rule list.
