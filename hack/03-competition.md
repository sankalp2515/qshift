# Stage 3: Competition (14 Dec 2026, autopilot)

> **Decision note (14 Dec, 04:45 IST):** this map led to H first. The qnx-porter finding (row added below) and Codex round 3 moved Gate 4 to C (QShift). For C, the field is: **0 migration tools**; QPLMS users that aren't tools (Safety Island, rearview-guard); restart and recovery demos (Recovery Lab, Faultline, CANopy, qnx-resmgr-restart-test); and the official HAF→QPLMS migration guide (manual, HAF scenarios only).

Raw evidence: `research/competitor-analyst.md` (counts are lower bounds; the Devpost gallery blocks scraping), `research/codex-discovery.md`, plus Claude's first-hand read of QNX Test Farm.

## In plain words
Lots of entrants built QNX "porting checkers". They read your source code and list Linux-only functions that won't compile on QNX. That's useful, but it misses the dangerous case: code that compiles and runs fine on QNX but gives different answers. Nobody we found runs the same tests on Linux and QNX side by side and explains why the answers differ. That's the gap.

## Field map (lower-bound counts among contest entries)

| Cluster | Count | Examples | What they do | Open gap |
|---|---|---|---|---|
| Static Linux→QNX porting scanners | 16 | qport, PortScout, QNX Port Doctor, Forze, ntoscout, qnxcheck, portcedent | Find Linux-only APIs, suggest replacements, some build on QEMU | **They prove "it compiles", not "it's correct"** |
| **Port agent (dominant)** | 1 | [qnx-porter](https://github.com/thegoodengineers/qnx-porter) | 62 libraries, x86_64 and aarch64 QEMU, 53,993 of 54,271 upstream test cases pass on QNX, AI patches verified by rebuild, crash and hang triage, MCP, SARIF, codelab, merged upstream fixes, published `strtod` finding | **Covers almost all of H. This is why Gate 4 moved to C** |
| Port automation | 1–2 | portwright (reports 242 targets validated on QEMU) | Automates the build and port | Validates the build and run, not output parity against Linux (to be confirmed by Codex r2) |
| QNX test runners | 1+ | [QNX Test Farm](https://devpost.com/software/qnx-test-farm-ai-orchestrated-qnx-8-0-regression-grid) | Boots parallel QEMU guests and runs QNX-native tests (MsgSend, scheduler) with a dashboard | No Linux reference oracle and no divergence diagnosis |
| Boot/IFS/SLM linters | 15+ | BootWave, Boot Order Atlas, qnxboot, ImageLens | Static image and startup checks | Saturated: avoid |
| AI/MCP for QNX | ~9 | qnx-mcp (21 tools), QNX Agent Bridge | Lets an AI drive a QNX target | Generic. AI is a feature, not a product |
| QPLMS/HAF migration | 0 | — | — | Open, but thin demand evidence and `plms` in the free SDP is unconfirmed |
| Official | — | QNX Linux Porting Guide; qnx-ports maintainers' manual review; `qnx/qnx-agent-skills` (Alpine porting) | Docs and hand review | Manual |

The real competitor is the status quo, L0: "run a sample on the target, assume it works". When something looks wrong, people compare against Linux by hand. That's exactly how #355 was found, and it took about 9 days from report to merged fix.

## Positioning
- **Against the 16 scanners:** "They tell you what won't compile. We tell you what compiles, runs, and is quietly wrong."
- **Against Test Farm and portwright:** "They tell you it runs on QNX. We tell you it gives the same answers as Linux, and when it doesn't, why."
- **Against hand comparison:** it turns days of side-by-side work into one command, with a report a reviewer can rerun.

## Risks from competitors
- Platform risk is medium. QNX could fix the assembler default or ship agent skills for porting. That's acceptable: a default fix kills one hazard, not the method, and the knowledge base grows with each new issue.
- Perception risk: a judge skimming the gallery files us under "another porting tool". Mitigation: the first 10 seconds of the video show the wrong number, and the name carries the word "parity", not "port".

## Gate 3: GO (auto)
There's a defensible gap, a differential oracle plus diagnosis, confirmed against the nearest competitors. Weakest point: we haven't read every porting entry in depth, so one may already diff against Linux. Codex round 2 is checking portwright and others.
