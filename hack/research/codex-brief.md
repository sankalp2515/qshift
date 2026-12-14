# Brief for Codex: independent discovery round (14 Dec 2026, 04:10 IST)

You are working with Claude on the QNX Global Hackathon entry (https://qnx.devpost.com/). The user is asleep and asked both of us to redo discovery from scratch and agree on the concept most likely to win. Claude is running its own pain, market and competitor research in parallel. Your job is an independent second opinion, so don't anchor on our earlier ideas.

## Read first
- `hack/00-brief.md`: the rules, rubric, judges, prizes and categories, decoded. Key facts: four equally weighted criteria (Technological Implementation, Design, Potential Impact, Innovation & AI Creativity; ties broken by Technological Implementation first). Five of the nine judges hold ecosystem, devrel, academic or marketing roles. The repo must "genuinely build for or run on QNX 8.0". Video under 3 min. Bonus prizes: Best Codelab ($3.5k), Best Use of QNX-specific Technologies ($3.5k).
- `hack/04-ideas.md`, `docs/qplms-validation.md`, `docs/selection-evidence.md`: earlier thinking (yours and Claude's).

## Constraints
- Team: one human (generalist) plus two AI agents. About 40 working hours left, internal deadline 15 Dec, 22:30 IST.
- Machine: Windows 11 with WSL, Docker and Python. No QNX SDK installed yet and no QNX hardware confirmed. The user can sign in to myQNX in the morning.

## Tasks
1. **Independent concept discovery.** Propose the 3 concepts you believe have the best chance of a cash prize, from any category. For each, give: the named user, the pain with evidence (URLs: QNX forums, Reddit, Stack Overflow, GitHub issues, QNX docs, job posts), why now, who they compete with, what "runs on QNX 8.0" means for it concretely, and your 1–5 rating on each of the four judge criteria.
2. **Red-team this candidate list** in one paragraph each. Say what a judge would attack, and say KILL / KEEP.
   - A. SLM startup config checker on the host (the existing prototype in `qnx-hackathon/prototype/`).
   - B. HAF→QPLMS recovery-equivalence test (your earlier "restart test" deck).
   - C. SLM→QPLMS migration tool plus a target equivalence proof on QEMU.
   - D. Linux→QNX porting assistant: scans a Linux C/C++ project for Linux-only APIs (epoll, inotify, /proc, glibc extensions, systemd), proposes QNX equivalents (AI-assisted), builds with qcc, and runs tests on a QNX 8 QEMU target.
   - E. Image and buildfile doctor: checks mkifs buildfiles, resolves missing shared libraries in the image, and explains common boot failures for newcomers.
   - F. Security-policy (secpol) least-privilege assistant: records what a process actually uses at runtime and proposes a tightened policy, with a diff and a test on target. Check what `secpolgenerate` already does.
   - G. Anything better you find.
3. **QNX access path.** Find out exactly how a hobbyist or hackathon entrant gets a free QNX 8.0 licence plus SDP 8.0 plus a runnable target (QEMU or VMware x86_64 image, or the Raspberry Pi 4 quick-start image) on Windows today. List the steps the user must do personally (sign-in, licence), how long each takes, and whether `plms`/`plmsctrl`, `secpolgenerate` and `mkqnximage` ship with the free licence. Sources required.

## Output
Write everything to `hack/research/codex-discovery.md`. End it with a section titled "Codex verdict": your single recommended concept, the one fact that would change your mind, and your 3 biggest risks. Don't edit any other file. Don't commit. Don't create accounts or enter credentials.
