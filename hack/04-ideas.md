# Stage 4: Ideas and selection (redone 14 Dec 2026, autopilot)

Earlier version (13 Dec, recommended SLM→QPLMS) archived at `research/04-ideas-13dec-superseded.md`.

## FINAL DECISION (14 Dec, 04:45 IST): C, "QShift". Claude and Codex agree.
The analysis below first chose H ("QParity"). Two facts found afterwards reversed it, and Codex's round 3 vote independently reached the same conclusion (`research/codex-round3.md`):
1. **qnx-porter** (https://github.com/thegoodengineers/qnx-porter) already ports 62 libraries on x86_64 and aarch64 QEMU and runs 53,993 of 54,271 upstream test cases on QNX. It has AI patches verified by rebuild, crash and hang triage with QNX tools, MCP, SARIF, a codelab, merged upstream fixes, and a published `strtod` finding. To a judge, H would look like a feature of that entry. The porting pain is the best-evidenced pain in the contest, which is exactly why it's the most crowded.
2. **QPLMS runs for free-licence entrants.** rearview-guard deploys the PLMS packages from the free SDP and restarts `cam_drv` under PLMS on QEMU, and Safety Island supervises with plms and plmsctrl. Neither is a migration tool. That removes C's main feasibility risk.

Re-score with these facts (judge criteria 80%, feasibility 12%, demo 8%): **C 77.6, H 76.0**. That's a near tie, and C wins the official tie-break (Technological Implementation, 5 vs 4). C also gains what H can't: the uncontested position (zero migration tools), a head start (our SLM parser plus Codex's QPLMS restart fixture already exist), and the "Best Use of QNX-specific Technologies" bonus, which names startup and boot customization. QPLMS is QNX's **safety-certified** process launcher ([QPLMS overview](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_overview.html)). We make no claim about SLM's certification status.

**PM lesson recorded:** the strongest pain (porting) attracted the strongest competitor. In a contest with one winner per category, an uncontested, QNX-native problem with thinner public evidence beats a crowded, well-evidenced one. The weakest point is that C's demand evidence rests on QNX's own deprecation and migration guidance plus one forum post. The pitch must lean on QNX's own words ("launch must move from boot script, shell script, slm to plms" in the HAF migration guide) and on the silent-failure demo.

H is kept as a feature idea: a "parity" mindset (same behaviour, proven on target) is the brand promise of QShift too.

## Original analysis (H first, superseded by the decision above)

## In plain words
We tested 9 product ideas against the evidence. The winner is **QParity**: a tool that runs the same tests on Linux and on QNX and tells you, with proof, whether your ported code gives the same answers. When it doesn't, it tells you why and how to fix it. We chose it because it has the strongest real-world evidence (bugs reported in QNX's own repository this month), the clearest gap (16 other entries check whether code compiles, none check whether it's correct), and a demo where a judge watches a wrong number turn right.

## All concepts considered (one line each)

| # | Concept | Source | Verdict |
|---|---|---|---|
| A | SLM startup config checker (host only) | existing prototype | Fallback only: 15+ boot linters, host-only |
| B | HAF→QPLMS recovery test | Codex 13 Dec | KILL (both agents): one test, input hard to get |
| C | SLM→QPLMS migration + target equivalence proof | Claude 13 Dec | Runner-up: open gap, thin demand, `plms` in free SDP unconfirmed |
| D | Linux→QNX porting scanner | — | KILL: 16 entries |
| E | mkifs buildfile/image doctor | — | KILL: 15+ entries |
| F | secpol least-privilege assistant | — | KILL: `secpolgenerate` exists, one thin competitor, no user complaints found |
| G | Startup readiness first-operation test | Codex 14 Dec r1 | Fold in later as a feature; crowded field, doc-caveat evidence |
| G2 | devctl() compatibility matrix | Codex 14 Dec r1 | KILL: weak demand evidence |
| **H** | **QParity: silent-divergence detection for QNX ports (differential Linux vs QNX + hazard scan + grounded AI triage)** | Claude 14 Dec, from pain-hunter evidence | **WINNER** |

## Premises H depends on, each checked
1. **Silent divergences are real and recurring.** ✓ Two independent, dated, first-hand cases this month in QNX's own tracker:
   - Assembler `/` treated as a comment: ONNX Runtime wrong, 3,507 of 27,931 MLAS tests fail with no error ([#355](https://github.com/qnx-ports/build-files/issues/355), 2–11 Dec 2026).
   - libc `strtod`: "QNX 8.0 libc rounds 102,248 of 200,000 random doubles wrong on a print/parse round trip" (MuJoCo port [PR #376](https://github.com/qnx-ports/build-files/pull/376), 11 Dec 2026).
   - Plus a C++ runtime-mismatch crash (#361) and a pre-main deadlock (#344).
2. **The method works, and nobody has packaged it.** ✓ Both #355 and #376 were found by comparing against Linux by hand. QNX Test Farm runs QNX-native tests without a Linux oracle. The 16 scanners are static. (Codex r2 is checking portwright.)
3. **It reaches many users.** ✓ The `strtod` hazard alone touches any port that parses numbers with libc. Checked tonight in upstream sources: cJSON (`cJSON.c:378`), jansson (`strconv.c:84`), Lua (`lua_str2number`), pugixml and nlohmann/json all call libc `strtod`/`strtof`. cJSON, jansson, Lua and pugixml are in `qnx-ports`. RapidJSON has its own parser, which makes it a useful control.

What would change our mind: (a) SDP 8.0.6's libc and assembler no longer show either divergence. We still keep the method, but the demo would rest on historical reproductions, which weakens Impact. (b) An existing entry already runs differential Linux-vs-QNX parity.

## Scores (`score.py --rubric-share 0.8`, file `research/scores-r2.json`)
```
H Silent-divergence parity for ports    4 4 5 5 | 3 5   87.2
C SLM->QPLMS migration + equivalence    4 3 3 4 | 2 4   67.2
G Startup readiness test (Codex)        3 3 3 2 | 4 4   60.0
A SLM checker (host only)               2 3 2 2 | 5 3   52.8
Winner: H (+20.0 over C)
```

## Blind red team (judge-panel, didn't see our scores): `research/judge-panel-redteam.md`
- H 78/100 (Tech 3.67, Design 3.67, Impact 4.00, Innovation 4.33). C 68. G 57. Same winner, same order.
- Our scores are higher than the panel's on Impact (+1) and Innovation (+0.7). The panel discounted both because tonight's scan found no *new* live `/` bug. The `strtod` evidence (found after the panel ran) addresses that: it's a hazard that should reproduce in real libraries live.
- Toughest questions:
  1. "How many divergences does this find that weren't already found by hand?"
  2. "How stable are numeric tolerances?"
  3. "Is the triage general, or does it replay #355?"
  Answers live in `05-value.md` and `09-pitch.md`.

## Codex
- Round 1 picked G, with C if a native trace existed by 13:00.
- Round 2 (H red team) is in progress. Its verdict is appended to `COLLAB.md` and here.

## Three approaches for H
```
APPROACH A — Minimal (ships fastest)
  Build: differential runner (Linux vs QNX QEMU) + tolerant diff + HTML report, two hazard
         rules (asm '/', strtod round-trip), demo on cJSON + a minimal #355 reproduction.
  Effort: ~16 h. Risk: low once the guest boots. Wow: the same JSON parsed on two OSes gives
          different doubles; QParity names the cause and the fix; rerun goes green.
  Faked: nothing on the demo path. The KB is seeded by hand from 5 real issues.
APPROACH B — Ambitious
  A + AI triage agent (Claude API) grounded in the KB, an auto-fix-and-rerun loop, a scan of
  10 real qnx-ports libraries with a public results table, and a GitHub Action template.
  Effort: ~30 h. Risk: medium (scope). Wow: as A, plus "we ran it on 10 ports and found N."
APPROACH C — Lateral
  A "parity certificate" only for qnx-ports PR review (a badge and a reproducible evidence bundle).
  Smaller product, strong devrel story, less tech.
RECOMMENDATION: A as the committed scope, B's AI triage and 10-library sweep as Should.
  This matches the panel's advice to cut to one library and two hazard classes, while keeping
  the AI and Impact upside.
```

## Runner-up (fallback)
C, only if `plms` is confirmed in the free SDP early. If QNX access fails entirely, A (host-only SLM checker) remains as the last-resort entry.

## Gate 4: GO on **C (QShift)**, scope in `06-scope.md` (auto, autopilot, Claude and Codex agree. **The user can overturn this.**)
Runner-up: H (QParity), as a fallback only if `plms` turns out to be missing from the guest at first boot. Last resort: A (host-only SLM checker).
