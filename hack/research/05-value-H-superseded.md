# Stage 5: Value proposition and model (14 Dec 2026, autopilot)

## In plain words
Who it helps: anyone moving Linux code onto QNX. What it gives them: proof that their code gives the same answers on QNX, or a precise explanation and fix when it doesn't. Who might pay: companies shipping that code in cars and robots, since they need evidence for safety reviews. QNX benefits because trusted ports grow its ecosystem.

## Value proposition
> **For developers porting C/C++ libraries to QNX 8.0** who can't tell whether their port quietly behaves differently than on Linux, **QParity** runs the same tests on both systems, shows every difference with its likely QNX cause and fix, and produces a parity report anyone can rerun. **Unlike porting scanners**, which only tell you what won't compile, **and unlike hand comparison**, which takes days and is rarely done, QParity catches the bugs that compile, run, and are wrong.

## Kept pains → relievers
| Pain (01-pain) | Reliever |
|---|---|
| P1 silent wrong output | Differential run against the Linux reference, with a numeric-tolerant diff (ULP and relative/absolute) |
| P2 crash or hang only on QNX | The runner classifies CRASH (signal, core) and HANG (timeout with no output) separately from value divergence |
| P3 libc/toolchain differences need per-port detective work | Hazard rules plus a knowledge base mined from real qnx-ports issues. Each finding links its source issue and a known fix |

## Kept gains → creators
| Gain | Creator |
|---|---|
| Confidence to ship or upstream a port | A parity report (HTML + JSON) with SDP version, guest `uname`, binary hashes, commands and raw logs, so a reviewer can rerun it |
| Faster review for qnx-ports maintainers | A Markdown summary block to paste into a PR ("4,779/4,779 parity, 0 divergences on QNX 8.0.x x86_64") |

## Model (raw-idea depth: four parts)
- **Key resources:** the differential runner, the hazard rules, the knowledge base (KB) of QNX divergences, and QEMU guest automation.
- **Transactions:** open-source CLI for free (community, qnx-ports). Teams pay for a hosted or CI-integrated version with history, more targets (aarch64 boards, hypervisor guests) and audit-ready evidence bundles.
- **Value:** community porters get correctness and faster PR acceptance; product teams get safety-review evidence; QNX gets more trusted ports and fewer silent bugs in its ecosystem.
- **Story:** the KB is a network effect. Every divergence anyone finds becomes a rule that protects every other port.

## Unit of sale and pricing (illustrative)
- Unit: **per CI runner (target) per month**. Free CLI line: unlimited local runs on one QEMU target. Paid: a team CI integration plus evidence retention.
- Price: an assumed $200 per runner per month. Value per porting engineer is about $8,000 a year (see `02-market.md`: 10 days × $800). One runner serves several engineers, so the price sits well below the value. Labelled as an assumption. We don't present unit economics on stage beyond one line, because viability isn't a scored criterion.

## Metrics
- **North star:** divergences found and fixed before release, per month (each is a bug that would have shipped).
- **Inputs:** ports with a parity report attached; test cases compared per run.
- **Guardrail:** false-divergence rate, i.e. flagged differences a human marks "not a bug". This must stay below 5% on the demo set. Tolerances are explicit and visible in the report.
- **Pilot success:** parity reports on 10 qnx-ports libraries, at least 1 previously unreported divergence, and 0 false positives on the control library (RapidJSON).

## Answers to the red-team questions
1. *"How many new divergences does it find?"* Our live run on real ports (cJSON, jansson, Lua, pugixml) tests the `strtod` hazard reported in MuJoCo #376. We report exactly what we find, including zero. A zero across 10 ports on SDP 8.0.x is also useful evidence.
2. *"Tolerance stability?"* Comparison happens per value, not per text line. The modes are exact bits, ULP distance and rel/abs tolerance, declared in `parity.toml` and printed in the report. The defaults are exact for integers and strings and 0 ULP for parsed doubles (since correct rounding is the spec), with an override per test.
3. *"General, or replays #355?"* The runner and diff are generic (any test command). Rules and KB entries are data, and five classes are seeded from five different real issues. The AI only ranks known causes against evidence and must cite a KB entry or say "unknown cause".

## Responsible-by-design
- **Fairness:** not applicable to people. The tool must work equally for x86_64 and aarch64; v1 covers x86_64 only, and the report says so.
- **Interpretability:** every verdict shows the raw Linux and QNX values, the tolerance used, and the KB entry with its source URL. The AI's explanation is labelled as a hypothesis until a rerun confirms the fix.
- **Privacy:** runs locally. Only the divergence summary (no source) goes to the LLM, and only if the user turns AI triage on. An offline mode works without AI.
- **Security:** test binaries run inside a disposable QEMU guest. No credentials are stored. The QNX licence stays the user's.

## Gate 5: GO (auto)
The value proposition is clear and differentiated from both scanners and hand comparison. Weakest point: willingness to pay is untested. That's acceptable because viability isn't scored, and the pitch leads with ecosystem impact.
