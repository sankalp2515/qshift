# Product discovery for the QNX hackathon

Decision record dated 13 December 2026. **GO on the existing SLM readiness checker as a narrow hackathon candidate. Product demand and differentiation remain hypotheses.** Improve the entry by showing a believable merge review that exposes a downstream consequence, then running the same check on a repaired revision. Finish the submission before widening the build.

## How the product manager starts

The product manager owns the problem, first user, outcome and evidence of value. The senior developer owns technical truth, feasible scope and reproducibility. Both can stop an idea. The PM cannot waive an unsupported technical claim, and working code alone does not establish demand.

1. Read the event rules together. Write down the eligibility gates. For us they are demonstrable QNX 8.0 use, a working entry in one category, a public source repository and a working demo. The first judging stage screens fit and viability. Technical implementation, design, potential impact, and innovation and AI creativity are equally weighted afterwards. The deadline is **16 December at 12:30 a.m. IST**. [Official rules](https://qnx.devpost.com/rules) · [Official schedule](https://qnx.devpost.com/details/dates)
2. Pick a workflow where QNX matters. Start with a QNX platform integration engineer reviewing changes to boot and application startup of an existing device program. Narrow the moment to the merge decision. The engineer is the day-to-day user. A platform or test lead may own CI and the burden of maintaining a policy file.
3. Map what actually happens using a recent example. Follow the change from author to reviewer, build, first target or bench run, diagnosis, fix and rerun. Record where the readiness requirement is written, which checks run before merge, who waits for the target and which service is affected. Ask for a shareable diff, test failure or redacted incident detail.
4. Write several problem statements in the user's language. For each, identify the person deciding, the trigger, the consequence, the current workaround and what evidence would make us drop the idea.
5. Give engineering the leading hypotheses for a short spike. Compare the current workaround, a native tool where applicable and one proposed workflow. Keep the smallest case where the prospective user can make a better decision from inspectable evidence.
6. Lock the problem and MVP together. PM defines the user's task and the boundary of the claims. Engineering defines supported inputs, outputs and how uncertainty is reported. Use that agreement to write the acceptance tests and demo.

## Candidate problems before building

Scores are working estimates from 1–5 in the order *evidence of pain, gap in alternatives, QNX fit, delivery feasibility, demo clarity*. The weights are 30%, 25%, 20%, 15% and 10%. These weights rank discovery bets. The official rubric governs the entry.

| Candidate | Falsifiable problem statement | Evidence and decision | Score |
| --- | --- | --- | --- |
| Startup readiness in an existing SLM PR | An integration engineer reviewing a startup change can see every dependency in the diff while a readiness requirement has weakened. They may have to trace the chain manually or wait for a target run. Disprove the need if pre-merge checks already catch equivalent edits or these reviews rarely happen. | QNX documents prerequisites and waits. BootWave overlaps in startup review. The narrower case validates a team-owned rule against existing SLM revisions. **GO to validate**. [QNX SLM](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html) · [BootWave](https://devpost.com/software/bootwave) | 3/2/5/5/4 → 71 |
| Library dependencies in an image change | A release engineer can lose a target library even when it exists in the development SDK. They need to see which app loses the library and what to restore. Drop the opportunity if available offline tooling already answers that for the intended workflow. | An existing entrant shows real extracted images, affected apps and a repair. **KILL as a broad entry**. [QNX IFS Dependency Lens](https://devpost.com/software/qnx-ifs-dependency-lens) | 3/1/5/2/4 → 57 |
| Scheduling failures behind green tests | An engineer can see a green CI job while kernel events reveal what blocked a real-time task. They need a repeatable explanation they can use to fix the failure. Drop the opportunity if available trace tools cover the chosen case with comparable setup and evidence. | qgate already provides trace-derived CI verdicts, failure chains and reproducible target traces. **KILL as a broad entry**. [qgate](https://devpost.com/software/qgate-bfpqlc) | 3/1/5/1/4 → 54 |

**Working problem statement.** When a QNX 8.0 integration engineer reviews a startup configuration change, they need to verify that a designated consumer still has to wait for its producer's device path. Removing the pathname wait can leave the dependency chain intact while changing when a downstream service is eligible to start. Today the reviewer may need to trace it manually and wait for a bench run to confirm behavior. We aim to support an earlier merge decision with evidence the reviewer can inspect. [QNX SLM dependency and wait semantics](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html)

QNX 8.0 documents a network startup chain in which ifconfig depends on if_up, which depends on io-sock and its wait for /dev/socket. The QNX 7.1 Sensor Framework documents a second example in which a sensor waits for a Screen component and path. These establish a real configuration pattern. QNX's own survey reports 35% average effort on foundational integration. That figure gives broad context. Frequency, impact and cost of lost waits, and willingness to adopt or pay for a review tool, remain open. [QNX 8.0 SLM example](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html) · [QNX 7.1 Sensor Framework](https://www.qnx.com/developers/docs/7.1/com.qnx.doc.adas.system_services/topic/slm.html) · [QNX integration survey](https://qnx.software/en/press-release/2026/qnx-research-finds-automotive-developers-spend-more-than-a-third-of-their-time-on-software-plumbing)

## Research and validation plan

Ask two QNX platform, integration or release engineers, if available, to reconstruct the last time an application started before its upstream resource was usable. Have them describe what happened before showing them the tool.

- Which producer, consumer and resource were involved? When did the team discover the problem?
- What checks ran before merge? What did the ordinary diff, CI or native tooling reveal?
- Who diagnosed and repaired it? What bench waiting, repeated work or release delay actually occurred?
- Could a reviewer name the required producer, consumer and path upfront? Who would maintain that rule?
- Has it happened again? Can a redacted file, incident link or reduced reproduction substantiate the example?

Record the role, platform version, trigger, observed consequence, workaround and permission to use evidence. One recent concrete occurrence merits a stronger demo story. Repetition in another context would strengthen demand. If nobody is available, keep the team's walkthrough as a usability check and mark pain as a hypothesis.

The smallest job is *read one configuration change, decide whether to merge, point to the reason and verify the fix*. Give two reviewers comparable diffs, allow reference docs, and compare their ordinary review with the CLI. Swap the order between reviewers where possible. Record decision accuracy, the correct consumer and missing wait, time to explain the answer, false approvals and time to enter the rule. Keep the exact small-sample counts. The immediate bar is correct decisions on baseline, changed and restored examples, and a second person who reproduces the demo from the README alone. A maintainer saying they would run a check provides early adoption evidence. An actual repeat run on their own eligible config would be stronger.

## Choose the product shape

| Approach | What it proves | Why it is in or out |
| --- | --- | --- |
| Manual review guide plus a text check | A known wait still appears in a specific file | Keep as the baseline. The check is cheap, and the prototype needs to earn its cost by explaining the consumer's transitive path or flagging an edited graph that no longer connects the consumer to the correctly configured producer. |
| Rule-based comparison of existing revisions | The specified consumer still depends on a producer that has the expected pathname wait in the supported configuration | Select for this MVP. A reviewer can read the dependency path, check the exact wait and rerun the repair locally. Include an unrelated change as a control. |
| Target launch experiment or general startup simulator | A target experiment can observe behavior in its test conditions. A simulator can explore behavior under declared assumptions. | A licensed target and repeatable fixture could make a strong supporting artifact. Neither route is required for the narrow merge decision. A general simulator expands both scope and overlap. |

The three inputs are the known-good revision, proposed revision and team-authored rule. The output must let the reviewer identify the consumer, prerequisite chain, changed evidence and whether the proposed revision satisfies the rule. The reviewer inspects the fix and reruns the same command. Existing violations and unsupported inputs deserve distinct verdicts. The claim ends at the supported configuration model.

## Reassess the current product

BootWave is the strongest objection. Its current entry describes a Windows comparison of generated SLM configurations, fault replay when a path is missing, a trace to an XML line and a repair recheck. Our credible distinction is **review an existing, supported SLM config against an explicitly declared consumer–producer–pathname rule**. We catch removal of a wait where the graph stays the same. BootWave's featured case adds a dependency that can block an otherwise independent app when storage is missing. A distinct demo must show how a team would run our checker on the files it already reviews and why the dependency chain alone leaves the merge decision unresolved. [BootWave current entry](https://devpost.com/software/bootwave)

Current substitutes include reviewing the diff, following dependencies manually, running project-specific CI or target tests, and querying running SLM with slmctl. The proposition is an earlier decision from host-side evidence of a declared rule. Test it against a competent manual review. [QNX slmctl](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slmctl.html)

- **GO for the contest build** with a scenario modeled on the documented network case, a visible downstream consequence and a clean reviewer-run walkthrough. The starter verifies a configuration rule against illustrative inputs. Use target behavior as evidence only if collected on a licensed QNX target. [Prototype instructions](../qnx-hackathon/prototype/README.md)
- **PIVOT the claim** if the overlap remains close. Position it as targeted review of existing configuration under one versioned readiness rule. Prioritize the meaning of the changed wait and the action a reviewer can take. Leave startup simulation, timing prediction and configuration generation outside the MVP.
- **KILL the candidate as a serious entry** if the result fails to reproduce, the interpretation contradicts documented QNX semantics or the demo cannot show an actionable decision. If practitioner evidence is the only gap, retain the technical prototype and state the evidence honestly.

## Product lifecycle and handoff

| Gate | Product manager output | Senior developer deliverable | Decision |
| --- | --- | --- | --- |
| Event fit | User, track, deadline and scoring contract | A concrete QNX 8.0 host-analysis approach | **GO** with Developer Tooling & Host Tools |
| Problem discovery | Workflow map, competing problem statements and substitute analysis | Check the failure mechanisms and available artifacts | **GO with provisional evidence**. PIVOT if current review catches equivalent edits. |
| Product discovery | Comparison tasks, acceptance bar and value proposition | Reproducible spike and supported-input boundary | **GO** with existing SLM revisions and one pathname rule. |
| MVP design and build | One journey from diff to verdict to repaired revision | Parser, rule evaluator, exit codes, line evidence and tests | **GO** for current scope. Block any expansion that could turn an unknown input into approval. |
| Validation and demo | Observe a second person, check narrative against rubric and verify claims | Fresh checkout run, repeatable output and actual Windows footage | **GO** after reproduction and recording. PIVOT wording to host configuration proof if target results are unavailable. |
| Submission | Devpost description, track, video and receipt | Freeze the release and verify public code instructions | **GO** after ownership, public links and entry checks. KILL unsupported claims. |

Spend the first remaining session on the documentation-pattern case and the competition comparison. In the second, do the manual-diff exercise with a teammate or available practitioner and rehearse the video. Freeze scope before recording. Use 15 December at 10:30 p.m. IST as the internal submission target. [Submission checklist](../SUBMISSION.md)

**How you can help.** Run the demo using only the README. Explain which consumer is affected and which assurance changed before asking the author. Mark any confusing term or uncertain merge decision. Read the pitch and check that each claim points to something visible in the demo or traceable to the QNX documentation.
