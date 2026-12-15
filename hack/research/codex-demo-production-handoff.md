# QShift demo production handoff

15 December 2026 · Recommended judging cut 2:40

Use the [recording script](qshift-demo-final-script.md) for narration and the final timeline. This handoff covers source reference frames, evidence selection and capture setup.

## Decision for the editor

Open on a real result. The server restarted under both QNX supervisors. The client received a new PID under SLM and kept its original PID under the mutated QPLMS config. Then show the one-word change, the QNX run that revealed it, the precise failure and the successful rerun after the fix. That is one complete job for a QNX platform engineer reviewing a migration.

Put this line over the actual failure report. **The server restarted. The client kept its old PID.** The current script reveals the first failure around 1:35. Move the report ahead of the conversion explanation. In the voiceover, call the sample programs probes. The trace establishes process identity and recovery sequence. A stale connection is a consequence that a real session-dependent client could experience. [Existing video script](../video-script.md) · [Observed QNX traces](../../qshift/evidence/README.md)

## References that earned a place in the cut

I inspected frames from the publishers' playback pages at the times below. The longer Percepio embed did not play in my review browser, so its recommendations are based on the 30-second clip. The full shortlist is in the research brief. Use the commercial references for staging and editing and record QShift's own footage. [Earlier research brief](codex-demo-research.md) · [Official QNX rules](https://qnx.devpost.com/rules)

| Keep | What is visible | Direction for QShift |
| --- | --- | --- |
| **Percepio Tracealyzer, 0:00 and 0:04–0:13** | The opening pairs the application with a target board. The clip labels Task Trace, CPU Load, Data Plot and Object History directly on the working interface. | Establish the target once. Label the two relevant observations in plain words and crop to the client lanes. [30-second video at 0:04](https://www.youtube.com/watch?v=fd9smbZDBxk&t=4s) |
| **Docker Scout, 0:31, 0:51 and 1:45** | An arrow points to the fix version in the issue view. Later shots show successive image versions with the result in the same Docker Desktop inspector. The wider dashboard follows the technical proof. | Use a close-up of the one-word edit, then match the framing of the red and green reports. [Fix-version shot](https://www.youtube.com/watch?v=tEb36jZdd9E&t=31s) · [Recheck shot](https://www.youtube.com/watch?v=tEb36jZdd9E&t=105s) |
| **Playwright Trace Viewer, 0:42, 1:22 and 2:32** | The failed assertion is visible in the actions list alongside the recorded browser state. The later sample highlights a time range on the same action timeline. | Open O5 and keep the failing check, paired observations and trace citation together. [Trace walkthrough at 0:42](https://www.youtube.com/watch?v=yP6AnTxC34s&t=42s) |
| **Cypress Studio, 0:04–0:06 of its seven-second clip** | The app interaction and generated test code appear in the same view. It works as a short insert. | Give the dependency edit a separate crop. Hold the changed word for about three seconds before switching to verification. [Clip in Cypress's launch post](https://www.cypress.io/blog/cypress-studio-no-code-test-generation-now-built-in#what-is-cypress-studio) |

These four samples cover the shots needed. Use Devpost's scrub test. Put the product and its initial result in the first eight seconds. [Devpost screencast guidance](https://info.devpost.com/blog/6-tips-for-making-a-hackathon-demo-video) · [QNX judging and video rules](https://qnx.devpost.com/rules)

## Lock the evidence before opening the editor

At review time there were two valid capture sets. I replayed the restart mutation, restart baseline and crash baseline from both sets in disposable copies. Both sets returned **2, 0, 0** and verified **14 file digests per run**. The staged set requires the new native probe-log cross-check. The shipped site report I opened uses the older mutation.

| Capture set | Mutated QPLMS client | Corrected QPLMS client | Use |
| --- | --- | --- | --- |
| Current bundled reports | Kept PID `1964118051` | Changed from `1958670371` to `1958952995` | Ready fallback. Label the footage as recorded QNX evidence. |
| K16 staged captures | Kept PID `1998372894` | Changed from `1996988445` to `1997201439` | Preferred if the report pair is rebuilt together from this set. Fresh paired takes are also suitable. |

- The staging path is recorded in [COLLAB.md](../COLLAB.md). Keep the failed report, terminal proof, overlays and close-up PIDs tied to their selected takes. For a fresh run, read the PID from its report. The screenshot below shows the K16 case.
- The O5 check says **kept pid**. The corresponding QPLMS `liveness.txt` shows the same client PID alive. Its `events.tsv` contains the server restart and no client TERM or replacement START after the marker. SLM shows a TERM for the old client and a START with a new PID. O5 links back to SLM line 10. These are the views to show if a viewer asks how the tool knows. [Config under test](../../qshift/examples/session-client/slm.xml)
- For K16 only, an optional native-log insert can show a matching `QSHIFT_PROBE START` or `TERM` line from `slog2.txt` alongside `events.tsv`. Say **QShift checks that its native QNX probe log agrees with the trace**. The same probe supplies the two records. The restart marker is in the TSV. The O5 card is sufficient for the main edit.

![Actual QShift O5 card rendered from the staged K16 mutation](qshift-demo-o5-reference.png)

## Record these five clips

| Clip | Capture and acceptance |
| --- | --- |
| **01 Failure report** | Open the selected failed report. Use **Event order**, let replay reach the end, and record both client lanes. Then click **O5** and scroll the check detail into view. The current UI renders **SLM PASS**, **QPLMS FAIL**, **kept pid** and the SLM line. An open report may initially show event 1. Inspect the final frame before recording. |
| **02 Config edit** | Load `examples/session-client/slm.xml` in Studio. Show the generated client dependency and the single edit from `server:session` to `server:stateless`. Studio exposes this under **Try a typical migration mistake**. Capture **Reset to generated** at the same scale for the correction. |
| **03 Real target** | Record **Verify on guest** with actual SLM and QPLMS progress. Keep two distinctive stages and the QNX version visible between this clip and the result. Label a cut through the wait **Run shortened**. Label saved playback **Replay of recorded QNX 8.0 run**. |
| **04 Passing rerun** | Restore `session`, repeat `restart(server)`, and hold on **Equivalent** with all seven checks passing under both supervisors. Match the failure shot framing. |
| **05 Review and close** | Capture one review artifact, either the report evidence panel or the failing replay's actual terminal exit code `2`. Finish with **QShift · Verify SLM-to-QPLMS recovery on QNX 8.0** and one verified public report or repo link. |

The terminal fallback is `qshift/scripts/demo.ps1`. It produces both live reports and expects 0 for the baseline and 2 for the mutation. Use `-Replay -NoOpen` for recorded guest evidence. Work from a disposable copy when running replay commands during recording because `verify` writes `verdict.json` to the bundle. [Demo runner](../../qshift/scripts/demo.ps1)

## Assembly and approval

| Time | What the judge must learn |
| --- | --- |
| 0:00–0:12 | Open on the two client lanes and **Not equivalent**. The server restarted under both supervisors. The migrated config kept the original client process. |
| 0:12–0:31 | QShift verifies recovery for QNX teams converting SLM startup configs to QPLMS. Show the source and the generated dependency line. |
| 0:31–0:50 | Change `session` to `stateless` on the client. Both configs start. The edit changes recovery behavior after restart. |
| 0:50–1:09 | Show the real QNX verification. The same operation ran under SLM and QPLMS on the QNX 8.0 guest. |
| 1:09–1:37 | Follow O5 to the observations. Hold on **replaced pid** and **kept pid**. This is the longest evidence beat. |
| 1:37–2:02 | Restore `session`, rerun, and show **Equivalent** with 7/7 checks under each supervisor. State the scope as **in this scenario**. |
| 2:02–2:25 | Show the output used at a config review. The original SLM config defines the expectations. The behavior observed under each supervisor decides the result. The replay exit code is the CI connection. |
| 2:25–2:40 | End card and replay link. Existing verified SIGKILL footage can take the first few seconds of this beat if it fits. Finish the restart story before adding it. |

- Use separate readable close-ups for the dependency diff and O5. Leave the lower timing table out of the crop. Review the render at 720p with the audio muted. Check that the word change, the verdict and the retained PID can be read.
- The earlier agent demo used two swapped edges and its original run stopped short of claiming success. Use the manual one-word fix for this recording. A separate AI clip needs its actual diff, an accepted rerun and provenance on screen.
- Ask a viewer to scrub to 0:08, 0:55 and 1:25. They should see the product's problem, a real QNX run and the specific evidence. The viewer should be able to explain what the QNX integrator can now decide before merging. Export under three minutes using original footage and audio, and verify the public YouTube upload while signed out. [Devpost checklist](https://info.devpost.com/blog/6-tips-for-making-a-hackathon-demo-video) · [QNX submission rules](https://qnx.devpost.com/rules)
