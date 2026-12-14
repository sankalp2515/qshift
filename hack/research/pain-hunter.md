# Pain hunter: QNX Global Hackathon 2026

Run date: 14 Dec 2026. Mode: Standard. Method: public sources only, no contact with anyone.
Quotes are verbatim and kept short, taken from the fetched pages. Years are stated for every source.

Evidence caveats up front:
- Reddit (r/QNX), Stack Overflow and LinkedIn could not be fetched (blocked or not indexed by the search tool). Nothing from them is claimed.
- The old QNX community forum (community.qnx.com) is archived and mostly pre-2020. I did not use it as 2024-26 evidence.
- Segments 1, 4 and 5 have thin first-hand evidence. Segments 2 and 3 have rich, dated, public first-hand evidence on GitHub and GitLab.

## Pains found

Frequency: L = 1-2 sightings, M = 3-6, H = 7+ sightings in the sample. Severity: L = annoyance, M = lost hours/days, H = silent wrong behaviour, blocked adoption, or cost in the thousands.

| # | Pain | Who has it (segment) | Evidence (quote or stat) | Source URL | Date | Said by | Type | Freq / Sev |
|---|------|------|------|------|------|------|------|------|
| P1 | Silent wrong results from porting: QNX x86_64 assembler treats `/` as a comment, so ONNX Runtime MatMul/Gemm return wrong numbers with no error | S3 Linux/ROS/OSS porters (also robotics AI) | "Models load, run and raise no error; only the numbers are wrong." | https://github.com/qnx-ports/build-files/issues/355 | 2 Dec 2026 | KINGAURAV (issue author) | complaint + fix (PR #372 merged, README note #373) | M / H |
| P2 | C++ runtime mismatch: port ships a different libc++ than SDK 8.0, first exception crashes the app | S3 | "at run time the first exception thrown inside onnxruntime crashes the program." and "Memory fault (core dumped)" | https://github.com/qnx-ports/build-files/issues/361 | 8 Dec 2026 | AbrahamPaulJ | complaint | L / H |
| P3 | Startup deadlock before main() when libraries allocate through oneTBB in constructors | S3 | "a program hangs before `main()` if two or more of its shared libraries allocate through TBB in a constructor" | https://github.com/qnx-ports/build-files/issues/344 | 15 Nov 2026 | helenkwok | complaint | L / H |
| P4 | Missing platform APIs and detection force per-port patches: no ARM CPU-feature API, libc rounding bug, `localtime_r`, BSD socket/BPF raw-frame bugs, x86 macros, `/proc` layout | S3 | Port PRs: MuJoCo patch "correctly rounded `strtod` to fix a QNX libc rounding bug"; libiec61850 "five patches" for BSD socket and BPF; cpptrace patch for "five QNX differences" (my paraphrase of PR summaries) | https://github.com/qnx-ports/build-files/pull/376 , /pull/380 , /pull/366 , /issues/370 | 9-12 Dec 2026 | jenzylove, darshanrajagoli, Dream-no24, 21stStarstreet | behaviour (people patch by hand) | H / M-H |
| P5 | Cross-compile and Docker build breakage for ROS 2 and Qt (missing headers, jobserver errors, WSL2 path mapping, license errors) | S3, S2 | "I'm following steps for cross compiling ros2 humble with qnx800 in Docker." (sys/endian.h not found). Also "As it turns out, using WSL2.0 messed up some path mappings." | https://github.com/qnx-ports/build-files/issues/216 , /issues/102 , /issues/117 , /issues/255 | Mar-Nov 2025 | Oliverzhc, danhin891 | complaint | H (about 7 of 17 issues) / M |
| P6 | Quick-start image does not boot or work: rainbow screen, no network, no SSH, no `qnx.local` | S2 newcomers (Raspberry Pi) | "rpi4 Quick Start Image stops at rainbow -- fails to boot on a 8GB rpi4." Also "the network interface remains unusable, making it impossible to access network resources." | https://gitlab.com/qnx/quick-start-images/raspberry-pi-qnx-8.0-quick-start-image/-/work_items/1 , /work_items/14 , /work_items/3 , /work_items/2 , /work_items/6 | Nov 2024 - Oct 2025 | Don Barrekette, Fan Yang (lapudasail) | complaint | H (6 of 17 issues) / M |
| P7 | First app does not run: "Exec format error", CMake works on 7.1 but not 8.0 | S2 | "-bash: ./pi_app: cannot execute binary file: Exec format error." | https://gitlab.com/qnx/quick-start-images/raspberry-pi-qnx-8.0-quick-start-image/-/work_items/7 and /work_items/8 | 20-23 Jun 2025 | Huarong ZHANG | complaint | M / M |
| P8 | Docs name libraries that are not in the image; Linux I2C/SPI/serial code has no obvious QNX path | S2 and S3 | "I cannot find the spi-master library, but the document introduces it." and "I want to port the source code from linux to qnx" | https://gitlab.com/qnx/quick-start-images/raspberry-pi-qnx-8.0-quick-start-image/-/work_items/9 | 25 Jun 2025 | bruce yang | complaint | H (about 7 of 17: #9, #11, #12, #13, #16, #17, #4) / M |
| P9 | Hardware enablement needs buildfile/BSP edits that newcomers cannot work out (I2C bus 0, SPI1, extra serial ports, resolution) | S2 | "editing rpi4_board_config.h, rpi4.build, and definitions.m4 did not make either bus operational" (summary of issue, 9 comments, still open) | https://gitlab.com/qnx/quick-start-images/raspberry-pi-qnx-8.0-quick-start-image/-/work_items/17 | 14 Oct 2025 | bruce yang | complaint | M / M |
| P10 | Cost and registration friction to even start | S2 | "forking out 5-digit amounts of dollars to start learning about QNX and how to use it was a tall order!" | https://forums.openqnx.com/t/topic/47580 | 20 Nov 2024 | ger | complaint | M / M. Partly fixed by the free licence (Nov 2024). |
| P11 | Registration gate and no download-and-run VM image | S2 | "Requiring registration is going to kill a lot of casual developer interest right there." | https://forums.theregister.com/forum/all/2024/11/11/qnx_8_freeware/ | 11 Nov 2024 | thames | opinion | L / L-M |
| P12 | Vendor support did not resolve a timing problem despite spend | S5 timing; S1 | "spending $50,000 on support, they were still unable to resolve the issue." and "It took too long to migrate waiting threads between cores" | https://forums.openqnx.com/t/topic/47580 | 29 Jan 2025 | mario | complaint (second-hand anecdote, unverified) | L / H |
| P13 | Classic AUTOSAR timing semantics do not map onto QNX 8.0 threads; more jitter, loss of timing assumptions, possible move back to MCU | S5, S1 | "QNX SDP 8.0 was never designed to replicate Classic AUTOSAR execution semantics." No jitter numbers given. | https://www.trustmotion.com/knowledge-platform/achieving-mcu-class-determinism-microprocessors-motionwise-schedule-and-qnx-sdp | 10 Sep 2026 | TrustMotion (vendor of a competing scheduler product) | opinion with commercial interest | L / H |
| P14 | QPLMS arrives with QNX 8.0.5 but is not in the DRIVE OS image; the old SLM is still there | S1 Tier 1 / OEM on NVIDIA | "I could not find PLMS in the OS but still saw the old SLM." Reply: contact your NVIDIA representative. | https://forums.developer.nvidia.com/t/drive-os-qnx-7-2-6-nsr-missing-qnx-plms/390238 | 25 Nov 2026 | Peter Ling | complaint (0 replies of substance, 64 views) | L / M. This is the only first-hand S1 quote found. |
| P15 | Security policy is invisible when it fails: non-root resource managers get EPERM from `procmgr_ability()` | S4 safety/security | Docs state some failures are "invisible to secpolgenerate" and will not show in its errors file (my paraphrase of QNX docs) | https://www.qnx.com/developers/docs/7.1/com.qnx.doc.security.system/topic/manual/troubleshooting.html | docs, 7.1/8.0 | QNX documentation | statistic-free, vendor admission | L / M. No dated community complaint found for 2024-26. |
| P16 | Certification burden is the integrator's problem; QOS 8.0 is only a SEooC | S4 | QNX calls ISO 26262 certification "a huge burden" with unproven software (vendor framing, not measured) | https://www.automotiveworld.com/news-releases/qnx-launches-qnx-os-for-safety-qos-8-0-to-accelerate-development-of-safety-and-security-critical-embedded-systems/ | 27 Aug 2025 | QNX press release | opinion (vendor) | unknown / H in theory, unproven |
| P17 | Toolchain and IDE reputation: "utter garbage" opinion on Momentics; removed tools | S1, S3 | HN comment calling it "some utter garbage like QNX Momentics" (as returned by the fetch summary, not independently reread). On forum: "I notice a few traditional QNX utilities have been removed." (ger, 20 Nov 2024) | https://news.ycombinator.com/item?id=50603204 ; https://forums.openqnx.com/t/topic/47580 | 22 Nov 2026 ; 20 Nov 2024 | samiv ; ger | opinion | L-M / L-M |

Sample sizes and stats worth citing:
- QNX SDV Developer Report: 1,100 auto software developers, NA/EU/Asia, released about Oct 2025 (article dated 1 Feb 2026). 58% say software recalls changed how they develop. The article gives no migration or safety numbers. Vendor survey. https://www.mobilityengineeringtech.com/component/content/article/53979-survey-qnx-finds-challenges-openings-in-sdv-work
- qnx-ports/build-files: 17 issues in the last 12 months listed (search "is:issue"); 4 opened between 8 Nov and 10 Dec 2026 alone, plus about 17 port PRs in the 12 Dec 2026 first page (PRs #364-#380 all dated 9-12 Dec 2026). That is a very active, very recent stream.
- Raspberry Pi QNX 8.0 quick-start issue tracker: 17 issues in about 11 months (Nov 2024 - Oct 2025), several opened by the same people.

## Current workarounds

| Workaround | Cost (time/money/errors) | Source |
|---|---|---|
| Hand-patch each Linux library and carry patches in qnx-ports build-files | Maintainer and contributor hours per port; patches stay outside upstream (e.g. libcsp depends on an unmerged upstream PR, openMHA depends on an unmerged branch) | https://github.com/qnx-ports/build-files/pull/378 , /pull/367 |
| Pass `-Wa,--divide` to the assembler, or disable precompiled headers (`-no-pch`) | Days of debugging wrong numbers (ONNX) or a failed Qt build; found by trial | https://github.com/qnx-ports/build-files/issues/355 ; https://forum.qt.io/post/811680 (Oct 2024, QNX 7.1) |
| Run builds without parallelism or in Docker | Slower builds; parallel make fails with jobserver errors (issue #255), killed builds (#102) | https://github.com/qnx-ports/build-files/issues/255 |
| Switch the Pi back to Raspberry Pi OS to prove the hardware is fine | Time lost; the user abandons QNX for that session | gitlab work_items #1 and #6 (links in P6) |
| Contact the OEM or "your NVIDIA representative" | Slow, per-case, no public answer | https://forums.developer.nvidia.com/t/drive-os-qnx-7-2-6-nsr-missing-qnx-plms/390238 |
| Pay for QNX professional services when a 7.1 to 8.0 BSP port stalls | Money; QNX's own migration guide says to contact professional services if issues persist | https://qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.migration/topic/bsps.html |
| Add a third-party scheduler (MotionWise Schedule) to get deterministic timing | Licence cost, integration effort (vendor claim) | TrustMotion link in P13 |

## Surprises

1. The loudest, newest pain is not newcomer setup. It is silent correctness bugs in ported open-source code (wrong matrix maths, C++ exceptions that crash, hangs before main). They are found by chance by people already experienced enough to file a clean report.
2. Many newcomer issues are closed within hours, often by the reporter (#7 closed in about 4 hours, #14 self-closed). The docs fix these quickly, but the same classes recur (SSH, network, serial, I2C/SPI).
3. Newcomers are not mostly students asking "hello world". The repeat reporters (bruce yang, Fan Yang) are porting Linux hardware code (PX4 I2C, SC16IS752 SPI UART) to QNX. They are S3 users arriving through S2's door.
4. A QNX staff member answers in public, quickly (e.g. John Hanam on GitLab). Support responsiveness is not the complaint. Missing capability is.
5. Developer-opinion sources are mostly nostalgia and licensing arguments (Register, HN), not tooling detail. Real tooling pain shows up only in issue trackers.
6. The only first-hand QPLMS evidence is a thread that got no real answer. The "Tier 1 migrating HAF/HAM to QPLMS" pain is plausible but not publicly documented.

## Segments that look more painful than the one given

- S3 (Linux, ROS 2, open-source porters) looks more painful than S1 on every measure I could verify: more public sightings, more recent, and higher severity (silent wrong output, crashes, hangs). It is the only segment where the pain is documented weekly and where each fix is reusable by others.
- Inside S2, the sub-group "makers porting Linux I2C/SPI/serial code to the Pi" overlaps with S3 and has the most repeated reports.

## Segment ranking by evidence strength

| Rank | Segment | Why | Confidence |
|---|---|---|---|
| 1 | S3 Linux/ROS 2/OSS porters | Highest frequency (about 17 recent PRs/issues in a 4-day window, plus 17 issues in a year), highest severity (silent wrong results, crashes, deadlocks), recent (Nov-Dec 2026), named reporters, public repro | High |
| 2 | S2 Newcomers on Raspberry Pi | 17 quick-start issues in 11 months, plus licence and registration complaints, all dated and linked. Severity is medium and mostly resolved by the reporter or QNX staff. | High on existence, medium on cost |
| 3 | S1 Tier 1 / OEM migrating to 8.0 | One first-hand quote (QPLMS missing in DRIVE OS), official migration docs listing real breaking changes (io-pkt to io-sock, `[data=c]` removed, binaries must be rebuilt, ARMv7 dropped), job-posting demand for QNX BSP engineers. Likely costly but private. | Low-medium |
| 4 | S5 Timing proof | One vendor article (Sep 2026), one second-hand anecdote of $50,000 support spend (Jan 2025), a Bosch/academic RTAS 2022 paper on APS response-time analysis showing the analysis is research-level. No developer complaint about the tooling found. | Low |
| 5 | S4 Safety/security config | Vendor docs admit failures invisible to secpolgenerate; no first-hand community complaint found. | Very low |

## Which segment has the strongest, most frequent and costly pain

Segment 3, Linux/ROS 2/open-source developers porting to QNX 8.0.

- Strongest: wrong numbers with no error ("Models load, run and raise no error; only the numbers are wrong.", 2 Dec 2026), exceptions that crash ("Memory fault (core dumped)", 8 Dec 2026), pre-main deadlock (15 Nov 2026).
- Most frequent: build-files repo shows port PRs #364-#380 all created 9-12 Dec 2026, each one carrying QNX-specific patches. Seven of the 17 issues in the year are build/cross-compile failures.
- Most costly: each silent bug can invalidate a downstream product test, and the fix is a hand patch that must be re-done per port and per SDP version. Cost figures are not published, so I only claim cost qualitatively.

S2 is second: more total complaints about "it does not boot / does not network / my first app does not run", but each costs hours, not days.

## Gaps in evidence

- S1 (Tier 1/OEM): no first-hand posts on SLM to QPLMS migration, HAF/HAM, or 7.1 to 8.0 cost. What would prove it: job postings that list "migrate to SDP 8.0" with effort, LinkedIn posts by QNX devrel, or interviews. Public data is unlikely because these are NDA projects.
- S4 (security/safety): no dated user complaint about secpol/procmgr. Would prove it: threads on QNX Everywhere community or customer forum, certification-consultant blog posts, or a survey. The `secpolgenerate` blind spot comes only from QNX's own docs.
- S5 (timing): only one vendor article and one anecdote. Would prove it: forum threads on `tracelogger`/System Profiler/APS usage, or a survey of RTOS timing validation effort.
- Reddit r/QNX and r/embedded, Stack Overflow, YouTube comments, LinkedIn: not reachable with my tools. They may hold more S2 quotes.
- The HN comment attributed to user samiv and the HN dates came through an automated summary; they were not re-read on the HN page. Treat P17 as low reliability.
- Counts of "issues per year" are from the pages I fetched (GitHub search returned 17 issues; the full tracker has more, with the earliest returned dated Jan 2025). Counting PRs as pain signals is an inference.
- Job postings (Aptiv, Capgemini, Experis, Portland OR BSP roles with USD 45-174k pay) confirm paid demand for QNX BSP/platform engineers in Nov-Dec 2026 but do not describe pain. Source: Firecrawl jobs search run 13-14 Dec 2026.
