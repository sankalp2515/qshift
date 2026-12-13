# QNX SLM Readiness Review

Catch a lost QNX 8.0 startup readiness wait before merging a configuration change.

## What the hackathon wants

Build working software that runs on QNX 8.0 or helps developers build, test, analyze, or manage software for it. We are entering **Developer Tooling & Host Tools**. Our tool runs on Windows and analyzes QNX 8.0 System Launch and Monitor (SLM) configuration. The organizer accepts host tools with demonstrable QNX-specific functionality. [Official rules](https://qnx.devpost.com/rules)

Our example is a display that depends on a status service, which depends on a sensor service. The revised configuration keeps both dependencies but removes the wait for the sensor's device path. The tool shows the broken requirement, both dependency links, and the line where the wait changed. A corrected configuration passes the same check. [QNX 8.0 SLM reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html)

## Run the starter

From the repository root on Windows with Python 3.9 or newer and PowerShell:

```powershell
./demo.ps1
python qnx-hackathon/prototype/test_review.py
```

The demo verifies **PASS → REGRESSION → PASS** and prints each tool exit code. The test suite covers 12 cases. Python's standard library is the toolchain. The demo uses original QNX 8.0 SLM sample configurations and runs on the Windows host without an SDK. See the [CLI instructions](qnx-hackathon/prototype/README.md) for the raw commands, JSON output, and supported configuration subset.

The fixture uses placeholder executables. A passing result establishes that the configuration satisfies the declared pathname rule. Device readiness and actual launch behavior require target evidence.

## Skills that help us score

Judges first screen for a viable project with meaningful QNX use. The four scored criteria then carry equal weight. [Official judging criteria](https://qnx.devpost.com/rules)

| Criterion | Skill to practice on this project |
| --- | --- |
| Technical implementation | Read QNX SLM XML. Explain the difference between a dependency and a pathname wait. Use Python, tests and exit codes to make the review reliable. |
| Design | Make the failing line, affected service and repair easy to understand from one screen. Run the demo from a clean checkout. |
| Potential impact | Explain who reviews these changes and what they can catch before a bench test. Ask a QNX maintainer to sanity-check the workflow if available. |
| Innovation and AI creativity | Show why an unchanged dependency graph can still hide a readiness regression. The official requirements do not mandate an AI feature. |

If you are new to QNX, start by running the demo and comparing the two XML files. Then explain to a teammate why the display is affected by a change in the sensor service. This host workflow needs Python and PowerShell skills. Native C/C++, cross-compilation and target debugging become useful for optional QNX target validation. [Organizer resources](https://qnx.devpost.com/resources)

## Submission

**Deadline: 16 December 2026 at 12:30 a.m. IST** (15 December at 2:00 p.m. EST). The [submission checklist](SUBMISSION.md) includes the official deliverables, a Devpost description draft and a recording plan.

The [team playbook](docs/hackathon-playbook.md) records the problem selection, product and engineering gates, historical winner evidence, and the current decision on scope.
