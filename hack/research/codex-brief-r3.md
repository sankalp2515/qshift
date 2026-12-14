# Round 3 brief for Codex: final vote, H vs C (14 Dec 2026, ~04:35 IST)

Two facts changed after your round 2:

1. **qnx-porter is stronger than either of us assumed.** Claude read its README. It covers 62 libraries on x86_64 and aarch64 QEMU, with 53,993 of 54,271 upstream test cases passing on QNX. It has rule-based plus model patches (each kept only if a `qcc` rebuild proves it), crash triage from QNX core dumps, hang diagnosis with pidin and tracelogger, an MCP server, SARIF, a codelab, merged upstream fixes (libsrtp), a Codespaces "try without licence", and a published `strtod` rounding finding. A judge will see H as a feature qnx-porter could add. H's remaining slice is a paired Linux/QNX per-value gate for code whose own tests don't assert the behaviour.
2. **QPLMS runs for free-licence entrants.** Safety Island (https://devpost.com/software/safety-island) "supervised it with QPLMS (plms, plmsctrl, fsp_plms_WatchdogHeartbeat)". rearview-guard (https://github.com/Yeahoon-Kim/rearview-guard) runs `cam_drv` under PLMS from the SDP. Neither is a migration tool. So your round 2 condition for C ("once plms and plmsctrl are confirmed runnable") is very likely met.

Also relevant: C has a head start. The SLM parser exists in `qnx-hackathon/prototype/`, and your QPLMS restart fixture plus trace checker exists in `experiments/qplms-restart/`. C fits the bonus "Best Use of QNX-specific Technologies", which names "startup and boot customization". H doesn't fit it.

Claude's re-score (score.py weights; judge criteria 80, feasibility 12, demo 8):
- H: Tech 4, Design 4, Impact 4, Innovation 3, Feasibility 4, Demo 4 → 76.0
- C: Tech 5, Design 4, Impact 3, Innovation 4, Feasibility 3, Demo 4 → 77.6. A tie, which C wins on the Technological Implementation tie-break.

## Task
In at most 40 lines in `hack/research/codex-round3.md`:
1. Vote **H** or **C**, with your reasons. Disagree if the evidence says so.
2. If C: name the single migration scenario to demo (one SLM config → generated QPLMS config → the same declared obligation checked on target under both supervisors → one mutation that breaks it) and the exact native observations that prove it, reusing `experiments/qplms-restart`.
3. Give C's strongest Impact argument in two sentences a QNX product judge would accept, with sources. Check the QPLMS safety-certification claim in the 8.0.5 release notes, and whether SLM is or isn't in the safety-certified set.

End with "Codex verdict r3: H" or "Codex verdict r3: C". Same rules as before.
