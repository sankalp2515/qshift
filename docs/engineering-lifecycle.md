# Senior Engineering Approach for the QNX Hackathon

**Decision on 13 December 2026: GO on the reproducible Windows proof. Keep the problem and final submission decision open until product discovery and the release gate.** The prototype answers one technical question: does a proposed QNX SLM change preserve a declared startup pathname requirement? The team still needs evidence that integration engineers encounter this change and would act on the result.

## Start engineering before selecting a product

The product manager brings evidence about the user, the last time the problem occurred, the current workaround and the decision the user needs to make. The developer checks which candidate problems admit a credible QNX 8.0 proof with the team's time, access and skill. Run these activities in parallel. Ask the PM for example inputs and the user's current decision rule, then return a small working demonstration and the limits of what it can prove.

| Stage | What the senior developer does | Checkpoint and PM handoff |
| --- | --- | --- |
| 0. Decode constraints | Read the rules before touching the SDK. Write down the host or target submission route, QNX evidence, reproducibility and video requirements, and the hard deadline. List the QNX environments, sample inputs and licensing access the team actually has. | **GO** when at least one route can be evidenced from a clean machine. **PIVOT** to a supported host workflow if native setup consumes the experiment window. |
| 1. Assess candidate problems | Independently ask what signals are available, whether the truth can be established, and which test would disprove feasibility. Estimate time to the first meaningful result, including test data and setup. | **GO** if one experiment can compare the proposed workflow to the current manual decision. **KILL** a candidate that depends on inaccessible inputs or unverifiable claims. |
| 2. Run disposable technical spikes | Use one small sample per candidate. Prepare a positive case, an altered case and an unsupported case. Record host or target details, actual behavior, and the specific dependency that could block the demo. | **GO** on a working QNX-specific input → decision → evidence loop. **PIVOT** to a narrower claim when the evidence is static. |
| 3. Design the MVP with the PM | Agree on the smallest complete journey, the supported input, exact verdicts, and what a user does after each verdict. Map each proposed feature to a rubric criterion and a demo moment. | **GO** when both roles agree what the user can accomplish and which acceptance tests demonstrate it. **KILL** work that does not improve the accepted journey or its proof. |
| 4. Build and verify | Use the normal entry point from the start. Review one change against one explicit contract. Test the positive case, one-line regression, restored behavior, and cases that must fail visibly. | **GO** when the run is repeatable and every promised answer can be traced to the input. **PIVOT** if available configurations cannot be analyzed safely in the supported scope. |
| 5. Prepare the evidence and release | Freeze the demo fixture and commands, run from a fresh checkout, rehearse with the PM and capture the actual output. Hand off source paths, expected result, known limits and an approved claim for the Devpost description. | **GO** to the entrant's submission step only after the technical proof, demo and required public links pass. **KILL** an unverified native-runtime claim. |

The organizer permits working host software that directly supports QNX 8.0. The core technical deliverable is demonstrable platform-specific behavior. The judging order favors technical implementation as the first applicable tiebreaker, reinforcing the value of a reproducible result. [Official rules, sections 4 and 6](https://qnx.devpost.com/rules)

## Compare technical routes before committing

| Route | First cheap experiment | Decision for the remaining hackathon window |
| --- | --- | --- |
| Inspect an SLM change on Windows | Parse two versions of a flat SLM fixture. Keep the dependency edges identical, remove a pathname wait, and show the rejected change with source lines. | **GO.** The core path runs today using Python's standard library. It yields direct evidence tied to SLM semantics and only needs a Windows host for the demo. |
| Observe an SLM launch on QNX | If a licensed QNX 8.0 target with `slm` is already available, compare two configurations using a disposable provider and consumer. Record whether the consumer starts before or after the provider creates the declared path. | **Optional proof upgrade.** This adds stronger evidence of launch behavior. Drop this demo segment if the target, repeatable result or logs are unavailable before feature freeze. |
| Diagnose generic boot or scheduler failures | Ask for a representative boot or trace artifact, choose an observable and check whether known-good versus bad runs can be distinguished. | **PIVOT away for this entry.** Broad diagnostics need a new source of truth, new data and more time. An unrelated timing claim weakens the existing pre-merge configuration story. |

For the selected check, SLM treats declared dependencies as prerequisites and can wait for a pathname before dependents start. Removing that wait changes the configured readiness requirement even when the dependency graph is unchanged. This evidence supports a configuration-review tool. Actual device readiness and launch timing require observation on a QNX target. [QNX 8.0 SLM reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html)

## Freeze one user journey and its evidence

**Inputs.** Baseline XML, candidate XML, and a contract naming one consumer, one producer and the required absolute pathname.

**Mechanism.** The analyzer parses the supported SLM structure, rejects unresolved prerequisite references or cycles, follows the consumer's dependency chain, and checks for the producer's exact pathname wait. The result includes the path through the configuration, the wait location and an exit code. XML is read locally and commands in the fixture are never executed.

**User action.** Review the reported line, restore the wait if the requirement is still valid, and rerun. A violation means the candidate fails the policy when the baseline already failed it. An indeterminate input requires separate inspection before the reviewer relies on the result.

| Acceptance case | Required evidence | State on 13 December |
| --- | --- | --- |
| Known good and harmless formatting edit | Exit 0 and an intact path | Verified in tests |
| Removed, wrong or omitted wait with unchanged edges | Exit 1, source location, and the naming of both prerequisite links | Verified by the demo and fixtures |
| Required dependency chain removed | Exit 1 and an explanation of the missing path | Verified in tests |
| Missing reference, cycle, malformed XML, DTD or module | Exit 2 with an explanation | Verified in tests |
| Candidate still violates a previously broken baseline | Exit 1 and `VIOLATION` in the output | Verified in an additional JSON run using the failing XML for both revisions. |
| Real QNX behavior | Recorded target build and run context, a controlled test and enough evidence to reproduce it | Pending |

Run from the repo root on Windows.

```powershell
./demo.ps1
python -X utf8 qnx-hackathon/prototype/test_review.py -v
```

Observed on 13 December with Python 3.12: `PASS → REGRESSION → PASS` with exit codes `0 → 1 → 0`. All 12 checked scenarios passed. The network case uses a flat fixture modeled on the documented `io-sock → if_up → ifconfig` sequence. It verifies the source line and the two prerequisite links in JSON. See the [reviewer](../qnx-hackathon/prototype/review.py), [tests](../qnx-hackathon/prototype/test_review.py), and [demo](../demo.ps1).

## Risks that can change the release decision

| Risk | Evidence and decision |
| --- | --- |
| A user's SLM configuration exceeds the supported subset | The checks cover flat configurations with individual components. A temporary fixture with a module returned `INDETERMINATE`. The official network example includes a module, so describe our test as a flat adaptation. Obtain a permitted representative input before committing to wider support. |
| A judge reads `PASS` as full configuration validation | Temporary probes with invalid dependency `state` and wait `polltime` values still returned `PASS`, because the checker currently evaluates the pathname rule and ignores those attributes. State the precise scope in the recording. Prioritize validation of recognized attributes if real inputs expose that ambiguity. Sample-dependent schema expansion competes with the release window. |
| A candidate works locally but fails in the judge's setup | Verify from a fresh Windows checkout with the documented toolchain. Record a single command sequence, expected output and evidence locations. The main run should stay independent of target access, cloud accounts and keys. |
| A representative QNX target is available late | Time-box the optional native check. If target access is ready, use a disposable QNX 8.0 setup containing SLM, record the version, reset the readiness signal between runs, and compare only the event ordering. The QNX documentation lists VMware or VirtualBox on Windows and QEMU on Ubuntu for image generation. Keep the public demo reproducible on Windows. [QNX VM matrix](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html) |
| The reviewer cannot show value over a plain diff | Take an unseen control and regression. Ask a reviewer to identify the affected consumer, exact configuration line and next action from normal diff, then from the tool using equivalent examples. Record accuracy, time and unresolved cases. Discuss the result with the PM before strengthening the impact claim. |

## Pair the work during the remaining window

- **13 December.** The PM asks for one actual startup-review case and permission to use a sanitized example. The engineer confirms the host evidence on a clean checkout and identifies which real config features fall outside scope. If time or target access runs out, retain the verified host workflow.
- **14 December.** Lock the fixture and record the demo. The PM owns the opening problem and the reviewer benefit. The developer owns the visible before-and-after run, precise claim, and independent replay of the commands.
- **15 December.** Check that final repo and video links are accessible to a signed-out viewer, and verify the submission description names the actual evidence. Target 10:30 p.m. IST for the handoff, before the official 16 December 12:30 a.m. IST deadline. [Submission checklist](../SUBMISSION.md) · [Official schedule](https://qnx.devpost.com/details/dates)
