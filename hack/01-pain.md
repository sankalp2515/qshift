# Stage 1: Pain discovery (redone 14 Dec 2026, autopilot)

> **Decision note (14 Dec, 04:45 IST):** the pain analysis below stands, and porters (S3) have the strongest evidence. But Gate 4 chose the platform-integrator segment (S1) and the QShift concept, because S3 is already served by qnx-porter plus 16 scanners in this contest (see `04-ideas.md`). The S1 user, pain and evidence for QShift are in the section "Chosen segment: S1" at the end of this file.

Raw evidence: `research/pain-hunter.md` (17 sourced pains). Issue #355 was re-read first-hand by Claude.

## In plain words
We checked who suffers most around QNX, using public evidence rather than our own guesses. The clearest and newest pain isn't setup or startup configuration. It's **code that compiles and runs on QNX but quietly gives different answers than on Linux.** Developers find these bugs by luck, after days of digging.

## The user
**A developer porting an existing open-source C/C++ library (AI inference, robotics, maths, networking) to QNX 8.0, for a product or for QNX's own qnx-ports program.** They already have the library working on Linux, with its test suite.

Out of scope: first-time QNX users fighting board bring-up (Raspberry Pi boot, SSH, networking), OEM process-supervisor migrations (SLM/HAF→QPLMS), and safety certification teams. These are real problems, but they have thinner evidence or are already crowded (see `03-competition.md`).

Why this segment won (evidence ranking from pain-hunter): it has the highest frequency (port PRs #364–#380 all opened 9–12 Dec 2026, and 17 issues in a year), the highest severity (silent wrong output, crashes, hangs) and the most recent, named, reproducible reports.

## Journey

| Step | How they do it today | Pain point | Underlying need |
|---|---|---|---|
| 1. Pick a library and cross-compile with qcc | Copy a qnx-ports `build-files` recipe and fix build errors | Build breakage (missing headers, jobserver, WSL2 paths) | Get it to build |
| 2. Patch Linux-only code | Hand patches, sometimes guided by a static porting scanner | Tedious, but the scanners handle this | Compile cleanly |
| 3. Run it on a QNX target | Copy to a QEMU or Pi target, run a sample | "It runs", so they assume it works | Know it works |
| 4. **Check it behaves like on Linux** | **Mostly skipped.** If done, it's a manual side-by-side comparison of outputs | **Silent divergence: wrong numbers, rounding, crash on first exception, hang before main()** | **Trust the port** |
| 5. Debug a divergence when one surfaces | Bisect kernels and compare assembler output by hand (days) | No tool tells them which QNX toolchain or libc difference causes it | Root cause quickly |
| 6. Upstream or share the fix | PR to qnx-ports with prose evidence | Reviewers can't easily verify claims of "bit-exact" | Evidence a reviewer can rerun |

## Pain scores (F×S×C, 1–5 each)

| Pain | F | S | C | Evidence | Score |
|---|---|---|---|---|---|
| P1 Silent wrong results after a port (e.g. assembler `/` treated as a comment, so ONNX Runtime GEMM is wrong: 3,507 of 27,931 MLAS tests fail, no error raised) | 3 | 5 | 5 | [qnx-ports #355](https://github.com/qnx-ports/build-files/issues/355), 2–11 Dec 2026, two independent reporters, fixed in PR #372 | **75** |
| P2 Runtime divergence that crashes or hangs (C++ runtime mismatch, "Memory fault" on the first exception; deadlock before main() with oneTBB) | 3 | 5 | 4 | [#361](https://github.com/qnx-ports/build-files/issues/361) 8 Dec 2026; [#344](https://github.com/qnx-ports/build-files/issues/344) 15 Nov 2026 | **60** |
| P3 libc and platform behaviour differences needing per-port patches (strtod rounding, BPF/socket, /proc) | 4 | 3 | 3 | PRs [#376](https://github.com/qnx-ports/build-files/pull/376), [#380](https://github.com/qnx-ports/build-files/pull/380), [#366](https://github.com/qnx-ports/build-files/pull/366), 9–12 Dec 2026 | 36 |
| P4 Cross-compile/build breakage | 4 | 3 | 2 | #216, #102, #117, #255 (2025) | 24 (crowded: 16 scanners and setup tools) |

## Top pains
1. **P1, silent wrong output.** The best quote: "Models load, run and raise no error; only the numbers are wrong." (KINGAURAV, qnx-ports #355, 2 Dec 2026). The reporter adds that other x86 ports may be affected the same way.
2. **P2, runtime crash or hang that only appears on QNX.**
3. **P3, libc and platform behaviour differences.**

Surprise: both #355 reporters found the bug by **comparing QNX output against upstream Linux output by hand**, with AI help (the PR credits Claude Code). The method that works exists. Nobody has packaged it.

## Problem statement
> **A developer porting a C/C++ library to QNX 8.0** struggles to **know whether the port behaves like the Linux original** because **QNX toolchain and libc differences fail silently** (wrong numbers, crashes, hangs with no build error), which costs them **days of hand-bisecting per incident. In the #355 case, 3,507 failing tests went unnoticed until someone compared outputs by hand.** Today they **run a sample and assume it works**, which fails because **nothing compares QNX behaviour against the Linux reference automatically.**

Cost caveat: no public figure for hours lost exists. "Days" is inferred from the issue timeline (reported 2 Dec, root cause and full validation by 11 Dec). We label it as an estimate.

## Gate 1: GO (auto, autopilot)
Specific user, top pain scores 75 with first-hand dated sources. The weakest point is that frequency rests on one public tracker (qnx-ports). Private Tier 1 porting work is invisible to us.

## Chosen segment: S1, QNX platform integrators moving startup and recovery to QPLMS (for QShift)
**User:** a platform or integration engineer at a Tier 1, OEM, robotics or industrial company. They own the boot and recovery configuration of a QNX 8.0 system and must move it from SLM (or HAF/HAM plus SLM) to QPLMS, QNX's safety-certified process launcher.

**Pain:** a migrated configuration can parse and boot normally yet **recover differently**. For example, a client that held session state with a server stays alive with stale state after the server restarts, or a component restarts on a different schedule. Nothing fails at boot, so it's found late (in a vehicle-level test or in the field) or not at all.

**Evidence (thinner than S3, stated honestly):**
- QNX deprecated HAF/HAM in favour of QPLMS ([discontinuation notice](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.discontinuation_notice/topic/general.html)). The official [migration guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) says launch must move from "boot script, shell script, slm" to plms, but it maps HAF scenarios only, with no SLM mapping.
- Restart semantics are configuration-dependent and silent. Both SLM and QPLMS: "if a component must be stopped or restarted, [the supervisor] first stops the component that depends on it" only with `session`, while `stateless` dependents are unaffected ([SLM](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html), [QPLMS depend](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/depend.html)). QPLMS adds behaviour SLM doesn't have: starting a dependent restarts a failed prerequisite "even if the recovery for comp_a says it should not be started again".
- Recovery models differ. SLM's `repair` backoff grows by the same step on every attempt, while QPLMS `recovery` uses `max_tries` and a fixed `wait_time`. SLM `waitfor wait="blocks"` (thread RECV-blocked) has no direct QPLMS equivalent.
- Real users are hitting QPLMS now: an NVIDIA DRIVE developer, "I could not find PLMS in the OS but still saw the old SLM" (25 Nov 2026, no answer); and contest entrants adopting QPLMS (Safety Island, rearview-guard).
- Pain from a stale session after a restart is documented by both supervisors' own docs, which is the reason the `session` type exists.

**Problem statement (S1):**
> **A QNX platform integrator** must move a subsystem's startup and recovery from SLM to QPLMS, QNX's safety-certified launcher, but **has no way to prove the new configuration recovers the same way**, because differences in dependency type, defaults and recovery policy **fail silently: the system still boots**. Today they **translate the XML by hand and test boot**, which fails because **recovery is only exercised when something breaks**.

Cost: not publicly measured. An estimate: one migration review takes 1–3 engineer-days per subsystem, plus bench time, and the cost of a missed recovery regression is open-ended. Labelled an assumption.

**Gate 1 (S1): GO with a caveat.** The user is specific, the mechanism is documented, and the why-now is official (deprecation). The weakest point is that we have no first-hand quote of a migration going wrong. We must not claim one.
