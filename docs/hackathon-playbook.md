# Product and engineering playbook for the QNX hackathon

Decision review for 13 December 2026. This updates the competitive assessment in the 9 December product brief. The intended entry is **Developer Tooling & Host Tools**. The submission closes **16 December at 12:30 a.m. IST**. Use the [submission checklist](../SUBMISSION.md) for registration, publication, and the final video. [Official schedule](https://qnx.devpost.com/details/dates) · [Official rules](https://qnx.devpost.com/rules)

## Current decision

The [selection evidence review](selection-evidence.md) supersedes this section's earlier recommendation. It holds SLM readiness as fallback and proposes a gated feasibility spike on QNX recovery migration.

**GO for a short validation sprint on SLM readiness review. PIVOT the pitch from general startup analysis to one pre-merge decision on an existing SLM configuration.** The product question is whether an embedded integration reviewer can tell that a change dropped a required wait even though the launch dependencies stayed the same.

**Provisional problem statement.** When reviewing changes to an existing QNX 8.0 SLM configuration, an embedded integration reviewer needs to identify whether a downstream service has lost a required readiness wait before approving the change. The team needs to verify how reviewers catch this today, whether a representative example exists, and whether a separate contract costs less to maintain than the review effort it saves.

QNX documents the underlying mechanism. A declared dependency orders launch. An SLM pathname wait adds a condition before dependents can proceed. The Windows CLI finds a seeded regression and prints its XML lines. The fixture and host result establish technical feasibility for the supported subset. User incidence, business impact, and the behavior of a running QNX target remain open. [QNX SLM reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html)

### What changed in the competitive assessment

The earlier comparison described BootWave mainly as a config generator. Its current public entry also shows BootWave Guard replaying two generated SLM configurations under missing-path scenarios, locating the changed XML dependency, and rerunning a repair. Source inspection establishes a concrete difference. Guard reads two BootWave JSON specifications and accepts dependency edits while requiring readiness and other workload fields to match. Our CLI reads the existing SLM XML directly and checks a changed wait with identical dependency edges. Boot Order Atlas offers source-linked review against a service contract for the different `mkifs` startup-script format. [BootWave entry](https://devpost.com/software/bootwave) · [Guard source](https://github.com/ByungwoongYoo/bootwave-qnx/blob/main/guard.py) · [Boot Order Atlas](https://devpost.com/software/boot-order-atlas)

That distinction defines a testable product opportunity. Its value still depends on whether teams review existing SLM files and benefit from a team-owned pathname rule. The comparison used published artifacts and code inspection. It included no head-to-head reviewer trial. The official gallery is unpublished, so the public pages give a partial view of the field. [QNX project gallery](https://qnx.devpost.com/project-gallery)

## How I would run it from the start

| Stage | Product manager owns | Senior developer owns | Shared gate |
| --- | --- | --- | --- |
| 0. Interpret the challenge | Translate each judging criterion into evidence. Identify the decision maker, target segment and submission dependencies. | Confirm platform paths, rule fit, SDK and hardware access, and a reproducible host environment. | **GO** if there's a credible route to a working QNX-specific artifact and a complete submission. |
| 1. Discover problems | Observe one recent incident or walk through a real change. Document the actor, triggering event, workaround, consequence and what would disprove each candidate pain. | Inspect official platform behavior and artifacts from plausible workflows. Locate the smallest input on which the failure can be demonstrated. | **GO** for a specific, plausible failure. **PIVOT** from broad themes and invented frequency. |
| 2. Compare problem candidates | Compare readiness review, image/deployment diagnosis and runtime trace triage against severity, access, alternatives and market fit. Write the problem in terms of the user's decision. | Run small reversible spikes. Estimate setup risk, source availability, failure semantics and whether a result can be independently checked. | **KILL** options that overlap heavily with public entries or require a target that cannot be validated on time. |
| 3. Discover the product | Compare human review, native tools and an assisted workflow. Test a low-fidelity report with a real reviewer if accessible. | Prove the riskiest technical assumption with one pass, a seeded failure, and an input outside the supported subset. | **GO** if the product exposes useful evidence with acceptable setup. **PIVOT** if a manual check performs equally well. |
| 4. Define and build the MVP | Set one user, one job and measurable acceptance criteria. Write explicit scope limits and what viewers should take away from the demo. | Implement the thin path through actual inputs, predictable exit statuses, source evidence and repair. Exercise it from a clean checkout. | **GO** after the full flow works. Reject feature additions that threaten repeatability or clarity. |
| 5. Evaluate and prepare the pitch | Observe a reviewer with and without the tool. Collect what they found and what they missed. Remove unsupported market or runtime claims from the pitch. | Run the frozen matrix and reproduce the demo. Preserve the exact inputs and results. Verify a native target separately if available. | **GO** for the validated claims only. **PIVOT** the scope or pitch if the evidence is thinner than expected. |
| 6. Package and submit | Own the track, narrative, deadline and evidence checklist. The authorized representative handles account and publication steps. | Check public reproducibility, accessible links, licensed assets and backup demo. Show which file and result demonstrate real QNX semantics. | **GO** once the runnable artifact, documentation and public video all match. |

Product discovery and feasibility run in parallel until stage 3. The PM can recommend dropping a pain when the current workflow already solves it. The developer can identify a blocker when a required behavior cannot be proven. At the gate, both write the evidence that would change the decision. See [PM discovery notes](product-discovery.md) and the [engineering playbook](engineering-lifecycle.md).

## What the historical evidence changes

| Pattern | Closest evidence | How we apply it |
| --- | --- | --- |
| Complete the developer's workflow | QNX judges highlighted a complete multi-step workflow and clear architecture in QNXtainer, a prior partner-track winner. [QNX recap](https://qnx.software/en/blog/2026/qnx-at-cuhacking-6) | Demonstrate review, diagnosis, repair and passing rerun. Give the judge the exact command and result. |
| Make the platform's contribution visible | The QNX account of Beats By Air highlights QNX threading and priorities within its working hardware-to-audio demo. [QNX and embedded competition research](competition-history.md) | Show the SLM pathname condition on screen and explain what the configuration change permits. |
| Demonstrate a meaningful failure under controlled conditions | ARIAC uses repeatable trials and human evaluation. Intrinsic's leading teams had to carry their solutions into a physical workcell. [Edge and robotics precedents](edge-and-robotics-precedents.md) | Freeze the original case, the altered case, a repair, and a harmless control. Show the supported scope. If we can get SLM access quickly, separately show observed target behavior. |
| Make reconstruction easy | SparkFun and NVIDIA explicitly weighted documentation, components and working code. [Hackster rubric](https://www.hackster.io/contests/SparkFun-NVIDIA-AI-Innovation-Challenge/rules) | Preserve one-command reproduction and point to the fixture and relevant code in the video, description and README. |
| Put evidence at the decision point | GitLab credited Sankofa for putting findings in a merge request or issue and Carver for a compact, risk-prioritized result. [GitLab sponsor verdicts](https://gitlab-transcend-june-2026.devpost.com/updates/44639-winners-announcement-gitlab-transcend-hackathon-how-the-community-built-on-orbit) | Frame the tool output as the evidence a reviewer needs before approving one specific change. |

## Decisions before submission

1. **13 December — Pressure-test the problem.** Spend a focused hour on the strongest available evidence. Ask an available QNX or embedded integration reviewer to walk an actual case, or use a permitted representative config when no reviewer is available. Record the source and what was learned. Compare the ordinary XML diff and the tool on the same task. Revisit the source-level competitor distinction if the representative case turns out to involve generated files or `mkifs`.
2. **14 December — Freeze the narrow proof.** Keep the Windows host workflow. Have someone who did not build it identify the affected service, broken pathname wait and exact source line, then rerun after the repair. Use verified output in the video. Widen the work only if unsupported inputs cause a representative fixture to fail and the fix fits the deadline.
3. **15 December — Ship the contest package.** Use 10:30 p.m. IST as the internal deadline. A clean run should show exit codes 0, 1, 0 and the stated test matrix. The video and submission copy should describe a pre-merge checker for documented SLM semantics. Confirm publication rights, visible license, playability and final receipt. [Submission checklist](../SUBMISSION.md)

**KILL trigger for this concept as a competitive bet.** A representative reviewer already has equivalent verification with less effort, or the same-input comparison shows an existing entry handles our remaining use case just as directly. A fallback submission is still reasonable if it clearly communicates its limited value and the team wants to finish. Make that an explicit judgment before recording. With this deadline, restart only if another problem has stronger firsthand evidence and an immediately reproducible artifact.

## How you can help

Run `./demo.ps1` without reading the expected outcome first. Explain what could start too early, where you would fix it, and what the successful rerun proves. Time it and write down anything you had to infer. That is a useful usability check. Someone who regularly reviews embedded startup changes can separately tell us whether the problem matches their work.
