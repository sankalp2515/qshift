# QShift launch demo script

**Recommended cut 2:40** · English voiceover · Real QShift footage · One repeatable workflow

## Product and marketing brief

**Primary viewer.** A QNX platform or integration engineer reviewing an SLM-to-QPLMS startup-config migration. The engineer wants to know whether the same services recover in the intended order after a restart.

**Promise.** Verify recovery on QNX 8.0 before you merge the migration.

**Why this product.** QShift reads the original config to establish the checks, exercises both supervisors on QNX and reports the exact behavior behind the result. The finished workflow gives the integrator something concrete to use at a config review or in CI. The initial path for a new user is to open a recorded result and inspect the same evidence shown in the video.

**Editorial decision.** Open with proof, then explain the mechanism. The demo's surprise is that both configurations start successfully and a one-word migration edit changes which client process survives a restart. This keeps the launch centered on a specific engineering decision. QNX's own HAF-to-QPLMS documentation calls out the need to preserve restart order in its subsystem example. The QNX rules let judges evaluate the submission materials without running the code, so every critical claim must be understandable on screen. [QNX migration guide, Scenario 5](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html#ham_to_plms__launch_monitor_subsystem) · [Official judging rules](https://qnx.devpost.com/rules) · [Devpost demo guidance](https://info.devpost.com/blog/6-tips-for-making-a-hackathon-demo-video) · [April Dunford on differentiated value](https://aprildunford.substack.com/p/sales-first-storytelling)

## Record this version

Read only the **Voiceover** column. Collect the footage in the order that is easiest to record, then edit it in the order shown below.

| Time | Shot and action | Voiceover |
|---|---|---|
| **0:00–0:11 · Hook** | Start in the actual failed QShift report. Freeze the client lanes after the restart. Label them **SLM · Client replaced** and **QPLMS · Original client still running**. Keep **Not equivalent** visible. Put QShift's name in the corner without covering the evidence. | “The server restarted. Under the new config, the client kept its old process ID. QShift caught it.” |
| **0:11–0:31 · Problem and product** | Cut to the loaded session-client example in Studio. Show the SLM XML beside the generated QPLMS config. Highlight the client dependency. | “If you're moving a QNX startup config from SLM to QPLMS, both versions can start successfully and still recover differently. We built QShift so you can catch that change before you merge.” |
| **0:31–0:50 · One-word change** | Crop to the client line and show `server:session` becoming `server:stateless`. Use **Try a typical migration mistake**, or make the same edit by hand. Hold the change for three seconds. Briefly show the startup status with the probes running. | “I load the original config, and QShift generates the QPLMS version. I deliberately change one word on the client dependency, from session to stateless. Both versions still start. The difference shows up when the server restarts.” |
| **0:50–1:10 · Run on QNX** | Click **Verify on guest**. Show the SLM and QPLMS operation stages and the QNX 8.0 guest identity. Caption a jump through waiting time **Run shortened**. | “QShift runs the same probe processes under both supervisors on a QNX 8.0 virtual machine. It restarts the server under each supervisor and records which processes stop, which start, and which stay alive.” |
| **1:10–1:36 · Show the evidence** | Open **O5** in the failed report. Hold on the SLM observation **replaced pid** and the QPLMS observation **kept pid**. Point to **Derived from SLM line 10** after the viewer has read the two observations. | “Here's the check that failed. SLM replaced the client with a new process. The QPLMS client kept its original process ID. You can see the trace lines behind that finding and the exact line in the original config that defines what should happen.” |
| **1:36–2:02 · Fix and rerun** | Click **Reset to generated** or restore `session` on the same line. Repeat **Verify on guest**. Match the red verdict framing for the passing report and hold on **Equivalent** and **7/7**. | “I restore session and run the same restart again. This time the client comes back after the server under both supervisors. All seven checks pass on each side. For this tested restart, the migrated config preserves the recovery behavior we expected.” |
| **2:02–2:25 · Why it matters** | Show the HTML report as the review artifact. Briefly show the CLI's actual exit code `2` for the failed run if a terminal take is ready. Keep the report visible while the voiceover explains what the reviewer uses. | “The original SLM config tells QShift what to check. The QNX traces decide the result. You can attach the report to a migration review, or use the verifier's exit code in CI to catch this regression again.” |
| **2:25–2:40 · Close** | End card **QShift · Verify SLM-to-QPLMS recovery on QNX 8.0**. Put one verified public report or repo link on screen with the label **Replay a real QNX run**. Give the final card at least four seconds of clear screen time. | “QShift gives QNX teams a repeatable recovery check for launcher migrations. Open the recorded run from our submission and inspect the client for yourself.” |

## Why this earns the judging time

| What the judge needs to see | Where the cut earns it |
|---|---|
| **Technological Implementation** | The real QNX 8.0 run, both supervisors, the restart operation and the linked trace evidence at 0:50–1:36. |
| **Design** | One complete job with a source config, generated output, a failed check you can inspect, a corrected run and a report an engineer can share. |
| **Potential Impact** | A specific regression that startup alone missed, plus a practical place to catch it in a QNX migration review or CI. |
| **Innovation & AI Creativity** | A check derived from the source configuration and judged against the behavior of both supervisors. The underlying method is visible at O5 and explained at 2:02. |

The product's first adopter is a team already doing a QNX launcher migration. Give that team the recorded report as its first interaction and make the local workflow visible in the video. That is the adoption case judges can see today. Publication of the report, a reusable CI check and an inspectable failure are concrete product outcomes. [Official judging criteria](https://qnx.devpost.com/rules) · [Frame-checked production references](codex-demo-production-handoff.md)

## Capture and export gates

1. **Choose one capture set.** Use the same failed run for the opening, O5, and any PID overlay. The current bundled mutation shows `1964118051`. The newer staged mutation shows `1998372894`. A fresh take will have different PIDs. Use the actual value from the chosen report. [Evidence and PID continuity notes](codex-demo-production-handoff.md#lock-the-evidence-before-opening-the-editor)
2. **Keep the authority of the footage clear.** Use real verification stages where possible. Label authentic saved playback **Replay of recorded QNX 8.0 run**. For a confirmed native-log capture, the log is optional supporting evidence. The main story is complete with the on-target run and O5. [Actual O5 close-up](qshift-demo-o5-reference.png)
3. **Protect the comprehension beats.** Review the cut muted at 720p. By 0:08 the failure should be visible. By 0:31 the viewer should know who uses QShift. By 1:36 the viewer should be able to point to the old PID, and by 2:02 they should have seen the fix rerun. [Devpost scrub test](https://info.devpost.com/blog/6-tips-for-making-a-hackathon-demo-video)
4. **Keep the scope precise.** Use **probe processes**, **QNX 8.0 guest**, and **this tested restart**. Hold crash and agent footage for a separate clip unless it has its own complete, verified sequence. Use original footage and audio, export under three minutes, and check the public YouTube page while signed out. [Official submission rules](https://qnx.devpost.com/rules)

## Optional 1:45 cut from the same footage

Use this before-and-after version if the full rehearsal runs long or for the project page. Record the 2:40 version for judging when the footage is ready.

| Time | Shot | Voiceover |
|---|---|---|
| **0:00–0:20** | Failed report and client lanes. | “Both configs started on QNX. After the server restarted, the original supervisor replaced the client. The migrated config kept the old client process. That's the sort of recovery regression a QNX integrator needs to catch before merging.” |
| **0:20–0:39** | Corrected line and passing report. | “Restoring this one dependency to session brings the client back under both supervisors. All seven checks pass for this restart. QShift gives the reviewer a way to see exactly what changed.” |
| **0:39–1:12** | Studio, one-word diff, real QNX run and O5. | “Here's how it works. Load the original SLM config and generate the QPLMS version. QShift takes its recovery expectations from the original config, runs both supervisors on a QNX 8.0 guest, and records what they actually did. Open the failed check and there's the process ID the migrated config kept.” |
| **1:12–1:45** | HTML report, CI result if available, end card. | “You can share that evidence in a migration review and use the verdict in CI. Open the recorded QNX run from our submission to see the check and the trace for yourself.” |
