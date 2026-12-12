# QNX Hackathon Submission Checklist

- **Track** — Developer Tooling & Host Tools
- **Deadline** — 16 December 2026 at 12:30 a.m. IST (15 December at 2:00 p.m. EST)
- **Internal target** — 15 December at 10:30 p.m. IST

## Prepared in the repository

- [x] Working Windows application that analyzes QNX 8.0 SLM configuration.
- [x] Exact host, target format, Python toolchain, run commands, example inputs and tests in the README.
- [x] QNX evidence in [the analyzer](qnx-hackathon/prototype/review.py), [the fixture](qnx-hackathon/prototype/examples/baseline.xml), and [the network-example test](qnx-hackathon/prototype/test_review.py). The latter follows the QNX 8.0 documentation's launch pattern.
- [x] English project description draft and demo plan below.
- [x] MIT license text for the project source. Confirm the copyright attribution before publishing.

## Entrant and publishing steps

- [ ] Confirm eligibility, sign in and select **Join hackathon** on Devpost. If entering as a team or organization, designate an eligible representative and verify the correct teammates are attached.
- [ ] Publish a public GitHub, GitLab, or Bitbucket repository containing source, necessary assets, build and run instructions, and the open-source license. Confirm the hosting service detects the license in the repository overview. Review rights to files and media before publishing. The working product brief is kept outside Git tracking.
- [ ] Run the demo and tests from a fresh checkout. Include the public repository link and make the project freely accessible to judges through the end of judging, 30 January 2027 at 3:30 a.m. IST.
- [ ] Record the working application on Windows. Keep the video under three minutes, use English narration or a complete English translation, and clear rights for any third-party material. Upload to **public YouTube** and check playback while signed out.
- [ ] On Devpost, select **Developer Tooling & Host Tools** as the single category. Paste the description, link the repository and video, point to the QNX-specific evidence, fill all other required fields, and submit before the deadline. Confirm the submission receipt.

The codelab URL applies if entering the optional tutorial bonus. Upstream and pull request links apply to the ports track. Our primary entry is the Windows host tool. An optional native QNX demonstration needs a licensed QNX 8.0 setup and a runtime-tested fixture. [Official rules](https://qnx.devpost.com/rules) · [Organizer resources](https://qnx.devpost.com/resources)

## Devpost description draft

QNX SLM Readiness Review helps embedded integration engineers catch startup configuration regressions before merge. It compares two QNX 8.0 SLM XML revisions against a declared readiness requirement. A change can retain every launch dependency yet remove the wait for the device path a downstream service needs. The tool identifies that change, shows the dependency chain and relevant XML lines, and returns a CI-friendly verdict.

The host tool runs on Windows with Python 3.9 or newer. See `qnx-hackathon/prototype/review.py` for the QNX SLM dependency and wait analysis, `qnx-hackathon/prototype/examples/` for the configurations and contract, and `qnx-hackathon/prototype/test_review.py` for a test based on the QNX 8.0 network startup example. The prototype verifies a configuration rule on the host. Its demo fixtures use placeholder executables.

## Demo recording plan

| Time | What to show |
| --- | --- |
| 0:00–0:25 | Explain why a sensor service can start before its device path appears. |
| 0:25–0:55 | Run the baseline and point out the pathname wait and the display's dependency chain. |
| 0:55–1:35 | Run the candidate. Show the unchanged dependency links, changed wait, exact XML line and exit code 1. |
| 1:35–2:15 | Show the restored wait and passing comparison, then point viewers to the reproduction commands. |
| 2:15–2:30 | State that the demo is a Windows host check of QNX 8.0 SLM configuration. |
