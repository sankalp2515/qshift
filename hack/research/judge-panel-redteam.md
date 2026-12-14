# Judge panel, red-team mode (blind): concepts C, G, H

Panel: technical judge (T), product judge (P), domain judge (D). Scores 1-5. Weights from brief Part C2: four criteria at 25 each, so the weighted total is the mean x 20. Tie-break order: Tech, Design, Impact, Innovation. Judged on `redteam-concepts.md` and the three research files only; no team scores seen.

Evidence check done: qnx-ports/build-files issue #355 is real. Opened 2 Dec 2026, fixed by PR #372 (merged 11 Dec). ONNX Runtime 1.23.2 on QNX 8.0 x86_64 gave silently wrong MatMul/Gemm results (MobileNetV2 outputs off by up to 7.0). The QNX x86_64 assembler treats `/` as a comment without `--divide`. 3,507 of 27,931 MLAS tests failed by default and all passed with `-Wa,--divide`. The reporter found it by diffing against Linux, so the concept's claim that a differential run catches it is credible. Not verified by me: the 16-scanner count, the "no live `/` instance in 10 libraries" scan, and whether `plms` ships in the free SDP.

## Score table (average of T/P/D; individual scores in brackets)

| Criterion (weight) | C. SLM to QPLMS migration | G. Startup readiness test | H. Silent-divergence for ports |
|---|---|---|---|
| Technological Implementation (25) | 3.67 (4/3/4) | 3.00 (3/3/3) | 3.67 (4/3/4) |
| Design (25) | 3.33 (3/3/4) | 3.33 (3/4/3) | 3.67 (3/4/4) |
| Potential Impact (25) | 3.00 (3/3/3) | 2.67 (2/3/3) | 4.00 (4/4/4) |
| Innovation & AI Creativity (25) | 3.67 (4/3/4) | 2.33 (2/2/3) | 4.33 (4/5/4) |
| Mean of four | 3.42 | 2.83 | 3.92 |
| Weighted total (/100) | 68 | 57 | 78 |

One-line reasons behind the scores:
- C Tech: T gives 4 because a before/after restart comparison on a real guest is real QNX behaviour. P gives 3 because the free-licence status of `plms` is unconfirmed, which could kill the demo. C Impact: audience is small and new (one NVIDIA forum post, 64 views); the official guide already covers HAF by hand. C Innovation: "session vs stateless" is a non-obvious catch; no AI angle.
- G Tech: extends an existing checker, and the `/dev/socket` caveat is already in QNX docs, so the target test confirms known guidance. G Innovation: about 15+ boot/SLM linters mean the judges have seen this twice already. G Impact: the pain is documented by QNX itself but there is no field complaint.
- H Impact: pain is dated, public and recent (#355, #361, #344, plus 17 port PRs in 4 days), and the people who feel it are the open-source and developer-ecosystem audience QNX is trying to grow (2.5K ports claimed). H Innovation: comparing against a Linux reference and not just a rule list is the first idea in the set that the 16 scanners do not have; the AI triage on a real-issue knowledge base fits the "AI Creativity" half of the label. H Design: the flow detect, diff, explain, fix, rerun to parity is a complete product loop; the T score drops to 3 because it depends on the demo being clean.

## Per concept

### C. Migration check, SLM to QPLMS
- Toughest question, technical: "You say the tool proves equivalence. Equivalence of what, exactly? Two supervisors have different restart semantics by design, so what is your oracle for 'correct'?"
- Toughest question, product: "Who has an SLM config today and is moving to QPLMS, and where is one of them saying so? Your only quote is a user who could not find PLMS."
- Toughest question, domain: "The official guide already maps HAM to QPLMS. Which of your 'no equivalent' rows would I not get from reading it?"
- Most likely reason it loses: the demo only works on the free SDP if `plms` is present; if it is not, C is a static mapper with no QNX proof, and the audience is already small.
- One change that raises the score most: show `plms` actually running in the QEMU guest in the first 20 seconds of the video, and quote the licence/package source. This is the single point where C either scores 4 on Tech or 2.

### G. Startup readiness test
- Toughest question, technical: "Your device path appears but the first request fails. QNX docs already say that. What does your tool tell me that `slmctl` plus a retry loop does not?"
- Toughest question, product: "Which of the 15+ boot linters in this contest does this beat, and why would a team adopt yours?"
- Toughest question, domain: "Is the repaired rerun just adding a `waitfor` or a longer timeout? That is what any QNX engineer does after the first failure."
- Most likely reason it loses: crowdedness. Judges see boot-order checkers many times and score Innovation low; also the impact story rests on one doc caveat.
- One change that raises the score most: merge it into H or C as a feature. As a standalone it has no ceiling above about 60.

### H. Silent-divergence detection for QNX ports
- Toughest question, technical (Mike Shane type): "Your own scan found no new live `/` bug in 10 popular libraries. So how many divergences does the tool find that were not already found by hand and filed? And how stable are your numeric tolerances across x86_64 QEMU vs the Linux host's FPU and libm?"
- Toughest question, product: "Who runs this, and when? Is it a CI step for qnx-ports contributors, or a one-off for a person porting a library? Show me where it plugs in."
- Toughest question, domain: "Your knowledge base is mined from a handful of issues. Is the triage matching real patterns or just replaying #355? Show a case that was not in the knowledge base."
- Most likely reason it loses: scope. A static pass, a two-sided differential build, a QEMU runner, a tolerance diff and AI triage in roughly 40 hours, with one human. If the differential demo is faked or replayed instead of live on a guest, a technical judge will notice, and the "no new live instance found" scan makes the empty-handed demo a real risk. It also sits near the 16 scanners in the gallery, so the video has to show the Linux-vs-QNX diff in the first minute.
- One change that raises the score most: make the demo a small, real library (or a minimal reproducer of the `/` assembly case plus a strtod case) built both ways, run live on a QEMU guest, with the failing count (like 3,507 of 27,931) going to 0 after the fix. Real numbers on screen beat any claim. Also state honestly that issue #355 is the replayed historical case if that is what is shown.

## Ranking

1. **H** (78). Back this.
2. **C** (68). Credible and uncrowded, but gated on `plms` availability and a small audience.
3. **G** (57). Do not enter standalone.

Which I'd back: **H**. It is the only concept whose problem is dated, public, recent, severe (wrong answers with no error) and aimed at the open-source porting community QNX is trying to grow, and the only one with an angle (Linux reference diff) that the crowded scanner field lacks. Conditions: the differential run must be live on a QEMU guest, and the scope must be cut to one library plus two hazard classes to survive 40 hours; if `plms` is confirmed in the free SDP early, C is the fallback and could be a feature of the same repo only if time allows, not a second product.

Panel-composition note: five of nine judges are ecosystem, devrel, academic or marketing. H's story (a real GitHub issue, wrong numbers, a before/after count) plays to them in a 3-minute video better than C's supervisor semantics, which need explaining.
