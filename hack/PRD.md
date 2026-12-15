# QShift: product requirements and backlog

Version 1.0 · 14 Dec 2026 · Owner: Sankalp (product), Claude and Codex (build)
Status: **Approved by the user on 14 Dec** (concept and scope). The QNX licence request is in progress.
Detailed sources: [06-scope.md](06-scope.md) (scope and traceability), [07-design.md](07-design.md) (architecture), [05-value.md](05-value.md) (value and model), [09-pitch.md](09-pitch.md) (story).

---

## In plain words
QNX is asking its customers to move from their old process launcher (SLM) to a new, safety-certified one (QPLMS). Moving means rewriting startup files by hand. A mistake in that rewrite doesn't stop the system from booting. It only shows up later, when a program crashes and the system recovers the wrong way.

QShift does three things:
1. It converts the old file to the new format.
2. It explains every change it made.
3. It runs both versions on a real QNX system, breaks one service on purpose, and checks that both recover the same way.

This document lists what we build, what "done" means for each item, who builds it and in what order.

---

## 1. Problem
| | |
|---|---|
| **Who has it** | QNX platform integrators whose products start and supervise their services with SLM, and who now need to move to QPLMS. |
| **What hurts** | There are two config formats with different defaults and different dependency behaviour. QNX's migration guide only covers HAF scenarios. Boot tests don't exercise recovery, so a wrong migration passes every check until something fails in the field. |
| **Why now** | QPLMS first ships in SDP 8.0.5, and QNX is deprecating HAF/HAM in favour of it. Every team that stays on QNX 8 will face this migration. |
| **Evidence level** | Inferred from QNX's own documentation and roadmap. We have **no direct user quote yet**. Backlog item B14 attempts to get one. |

## 2. Users
- **Primary: Priya, platform integrator** at an automotive or industrial supplier. She owns the startup config, has to sign off the migration, and needs evidence that recovery behaviour didn't change.
- **Secondary: safety or review lead.** Reads the report, not the config. Needs a verdict and the raw logs behind it.
- **Hackathon judges.** Must be able to run it without a QNX licence, using `--replay` on the committed evidence.

## 3. Goals and non-goals
**Goals (this hackathon)**
- G1 Convert a real-style SLM config to a QPLMS config that `plms` accepts on QNX 8.0.
- G2 Explain every mapping as EXACT, CHANGED or UNSUPPORTED, citing the QNX doc behind it.
- G3 Prove recovery equivalence on a QNX 8.0 guest under both supervisors, and catch a one-word migration mistake.
- G4 Produce a report a reviewer can read offline.

**Non-goals.** No GUI. No aarch64 or real hardware. No hypervisor guests. No multi-file configs. No timing or latency claims. No claim that our output is safety-certified.

## 4. Success metrics
| Metric | Target for submission | How we measure |
|---|---|---|
| Baseline verdict on the guest | EQUIVALENT, 3 of 3 runs | `qshift verify` on the session-client example |
| Mutation caught | NOT EQUIVALENT, 3 of 3 runs, naming the client obligation | `mutate.sh` then `verify` |
| Ledger citations | 100% of rows cite a QNX doc | `ledger.json` check in tests |
| Generated config accepted | `plms` starts all 3 components | `plmsctrl listall` on the guest |
| Judge can try it | `--replay` works from a fresh clone, no licence needed | Clean-clone test |
| **Guardrail** | Zero EQUIVALENT verdicts without a real trace | Synthetic or static-only runs print SYNTHETIC or UNVERIFIED |

## 5. Functional requirements
| ID | Requirement | Scope ref |
|---|---|---|
| FR1 | Parse SLM XML into an intermediate model, keeping line numbers and recording whether each dependency type was explicit or defaulted | M2 |
| FR2 | Emit a deterministic QPLMS config and a mapping ledger in which every rule is data, with a status and doc links | M3 |
| FR3 | Warn about QPLMS-only traps, such as a dependent's start restarting a failed prerequisite | M3 (lint) |
| FR4 | Derive recovery obligations from the **SLM config only**, so the check doesn't depend on our own translator | M4 |
| FR5 | Deploy the fixture to a QNX guest over SSH, run SLM and then QPLMS, perform a restart, and collect events, snapshots, `uname` and the SDP version | M5 |
| FR6 | Evaluate obligations against both traces and print PASS, FAIL, EXPECTED-DIFF or UNVERIFIED per supervisor, plus an overall verdict | M6 |
| FR7 | Write a self-contained HTML report and JSON with side-by-side timelines, the ledger, obligations and raw logs | M7 |
| FR8 | `--replay` re-evaluates recorded evidence without a guest | M5/M6 |
| FR9 | Exit codes: 0 equivalent, 2 not equivalent, 3 unverified | M6 |

## 6. Non-functional requirements
- Python standard library only for the core. The optional AI assistant (S1) may use the Anthropic SDK.
- Runs on Windows and Linux hosts. The guest is QNX 8.0 x86_64 under QEMU or VMware.
- The report works offline: no network calls and no external fonts or scripts.
- Same input gives the same output, byte for byte, so diffs are reviewable.
- All claims are honest: synthetic data is always labelled, and the report footer states the tool doesn't certify anything.

## 7. Risks and fallbacks
| Risk | Likelihood | Response |
|---|---|---|
| The licence takes longer than expected | Medium | Host work continues. The hard gate is **14 Dec 13:00 IST**. |
| `plms` missing from the installed SDP | Low to medium | Check the version is 8.0.5 or newer. If it's missing, switch to H (QParity). |
| QEMU too slow without KVM | Medium | Use VMware, or keep scenarios small. We make no timing claims anyway. |
| SLM behaviour differs from the docs (VERIFY-ON-GUEST items) | Medium | B05 probes each one first, and the rules get fixed from what we observe. |
| "How many users?" in judging | High | Answer with stakes rather than volume (B14, B26). |

## 8. Milestones (IST)
| When | Milestone | Exit criteria |
|---|---|---|
| 14 Dec 13:00 | **M-Guest (hard gate)** | Guest boots; `slm`, `slmctl`, `plms` and `plmsctrl` are all present |
| 14 Dec 20:00 | M-Demo | B07, B08 and B11 pass on the guest, even if rough |
| 15 Dec 12:00 | M-Freeze | All Musts ✓, chosen Shoulds done, codelab published |
| 15 Dec 18:00 | M-Video | Video under 3 minutes uploaded, submission drafted |
| 15 Dec 22:30 | **M-Submit** | Devpost submitted, receipt confirmed |

---

## 9. Backlog
Owners: **U** = you · **C** = Claude · **X** = Codex. Estimates are in hours.
Status: ✅ done · 🟡 in progress · ⬜ to do · ⛔ blocked.
Order = priority. Don't start a Should until every Must is ✅ or blocked only on the guest.

### Epic E0: QNX environment (critical path)
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| B01 | QNX Everywhere licence requested, accepted and deployed | U | 0.5 | — | Licence visible in License Manager | ✅ |
| B02 | SDP 8.0 at **8.0.5 or newer** with x86_64 target, installed at `D:\qnx800` (no spaces) | U | 1.5 | B01 | `qnxsdp-env` runs; `qcc --version` prints | ✅ (`D:\qnx800`) |
| B03 | QEMU for Windows or VMware Workstation installed | U | 0.5 | — | Emulator launches | ✅ VirtualBox 7.2.22 (VMware not installed; VBox 6.1.8 couldn't run with Hyper-V on) |
| B04 | Guest build script: `mkqnximage` image with SSH, `slm` and `plms`, boot script | C | 2.0 | B02, B03 | `ssh` into the guest; `command -v slm slmctl plms plmsctrl` prints 4 paths; a `qcc` hello runs | ✅ guest up; 4 tools on it (`qcc` hello not yet run) |
| B05 | Guest probe: settle every VERIFY-ON-GUEST item (SLM flags, default depend state, `wait_time` units, `plmsctrl` instance handling, SDP version lookup) and update `rules.json` | X | 1.5 | B04 | Each item has an observed answer recorded in `COLLAB.md`; tests updated | 🟡 mostly settled on the guest by Claude: `plmsctrl -i`, `restart` without `-s`, SLM shutdown; `wait_time` units still open |

### Epic E1: Convert (Must)
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| — | SLM parser to the intermediate model (FR1) | C | — | — | Host tests pass | ✅ |
| — | Emitter, ledger and trap linter (FR2, FR3) | C | — | — | Session-client: 15 EXACT, 3 CHANGED, 0 UNSUPPORTED | ✅ host |
| B06 | Housekeeping: tests run from the repository root (add `conftest.py` or `pyproject.toml`); docs say `rules.json`, not `rules.yaml` | C | 0.3 | — | `pytest qshift/tests` passes from the repository root | ✅ |
| B09 | `plms` accepts the generated config on the guest; fix the emitter where it doesn't | C | 0.5 | B05 | `plmsctrl listall` shows all 3 components running | ✅ `plmsctrl listall` showed all 3 STARTED |

### Epic E2: Verify (Must)
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| — | Obligation deriver (FR4) | C | — | — | 7 obligations for session-client | ✅ |
| — | Verdict engine with replay (FR6, FR8, FR9) | X | — | — | Synthetic baseline EQUIVALENT; mutation NOT EQUIVALENT | ✅ synthetic |
| B07 | Real harness run: `qshift verify --guest` collects both supervisors' traces into `evidence/<run>/` | X | 2.0 | B05, B09 | `run.json` has `synthetic: false`, guest `uname` and SDP version | ✅ real traces in `evidence/`; `guest.sdp` empty, filled from host in `evidence/README.md` |
| B08 | Verdicts on real traces, repeated 3 times | X | 1.0 | B07 | Baseline EQUIVALENT 3/3; mutation NOT EQUIVALENT 3/3 | ✅ baseline EQUIVALENT 3/3; mutation NOT EQUIVALENT 3/3 (14 Dec) |
| B10 | Clear error when the guest can't be reached, suggesting `--replay` | C | 0.5 | — | Unit test with a bad host prints the hint and exits 3 | ✅ |

### Epic E3: Report and demo (Must)
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| — | HTML/JSON report with swimlane timelines (FR7) | C | — | — | Renders offline | ✅ synthetic |
| B11 | Demo set reproduces steps 1–5 of the demo path on the guest in under 2 minutes | X | 1.0 | B08 | Timed dry run | ✅ `qshift/scripts/demo.ps1`, 41 s live on the guest (15 Dec) |
| B12 | Regenerate the report from real evidence; SYNTHETIC banner gone | C | 0.3 | B08 | Report shows the guest `uname` and SDP version | ✅ `evidence/real-*/report.html` (no SYNTHETIC banner) |
| B13 | Save the real evidence bundle in `qshift/evidence/` for `--replay` | C | 0.2 | B08 | Fresh-clone `--replay` gives the same verdicts | ✅ `--replay evidence/real-baseline` and `real-mutated` reproduce the verdicts |

**Must total: 11.8 h** (you 2.5 · Claude 3.8 · Codex 5.5).

### Epic E4: Shoulds (in this order, after the Musts)
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| B14 | **Reach evidence:** post a short question in the QNX community or on LinkedIn about SLM→QPLMS migration pain | U | 0.5 | B15 | At least one reply we may quote, with permission | ✅ |
| B15 | Draft that community post for you | C | 0.2 | — | Draft in `hack/research/community-post.md` | ✅ |
| B16 | S2 crash obligation: `kill -9 server` exercises `repair` vs `recovery` | X | 2.0 | B08 | Obligation passes on both supervisors, or shows an explained EXPECTED-DIFF | ⬜ |
| B17 | S1 grounded AI assistant for CHANGED/UNSUPPORTED rows: off by default, citations from an allowlist only, labelled "hypothesis, run verify" | C | 3.0 | B09 | An uncited suggestion is discarded (test); one real suggestion verified on the guest | 🟡 reshaped as `qshift mcp` (15 Dec): 5 tools, 14 tests, real Claude Code agent run on the guest fixed both swapped lines; final EQUIVALENT blocked by the SLM double-TERM fixture race (COLLAB, Codex) |
| B18 | S3 codelab: "Migrate an SLM config to QPLMS on QNX 8.0 and prove recovery" (GitHub Pages) | C | 2.5 | B08 | A fresh reader can follow it to a green verdict | 🟡 drafted 15 Dec in QNX codelab format: `qshift/docs/codelab/qshift-slm-to-qplms.md` (11 steps; replay commands checked against the bundled evidence). Still to do: publish (Pages or PR to qnx/codelabs) and fill the repo URL |
| B19 | S4 two more examples: a networking chain and a repair/backoff case | X | 1.5 | B08 | Both convert and verify on the guest | ⬜ |

### Epic E5: Pitch and submission
| ID | Item | Owner | Est | Depends on | Acceptance check | Status |
|---|---|---|---|---|---|---|
| B20 | Deck: replace the illustrative timeline with the real trace; fill the numbers ledger | C | 1.0 | B12 | Every number on a slide appears in the `09-pitch.md` ledger with its source | ⬜ |
| B21 | Video script and shot list (under 3 minutes; problem in the first 20 s, mistake caught by 90 s) | C | 1.5 | B11 | Read-through takes under 2:50 | ⬜ |
| B22 | Record the video and upload it publicly to YouTube | U | 1.5 | B21 | Public link works while logged out | ⬜ |
| B23 | Prepare the repo for publishing: README with QNX version, target and toolchain; MIT LICENSE (decided 15 Dec); quickstart | C | 1.0 | B13 | Clean clone, `--replay` works by following the README alone | ⬜ |
| B24 | Create the public GitHub repo and push (your account) | U | 0.2 | B23 | Repo is public; licence shows in the About section | ⬜ |
| B25 | Fill in and submit the Devpost form: category, bonus track, video, repo | U | 1.0 | B22, B24 | Receipt email received | ⬜ |
| B26 | Mock judge Q&A, including "how many users need this?" | C | 0.5 | B20 | Answers added to `09-pitch.md` | ⬜ |

**Backlog total: 28.2 h** (you 5.7 · Claude 13.5 · Codex 9.0). The Shoulds can be cut from the bottom up if the guest arrives late.

### Epic E6: Final sprint (15 Dec; audit in `hack/10-final-sprint.md`)
| ID | Item | Owner | Done when | Status |
|---|---|---|---|---|
| B27 | Report v2: certificate head, stamped verdict, aligned timetable with replay, linked checks, line-linked ledger, evidence viewer (Svelte, one self-contained file) | C | Real reports render offline, light/dark, mobile; detector clean | ✅ 15 Dec |
| B28 | `qshift studio`: local workbench (convert, edit, typical mistake, verify on guest with progress, runs, download report), localhost + token | C | Mutated and baseline verified on the guest from Studio; unreachable guest shows a clear failure | ✅ 15 Dec (both verdicts reproduced from Studio) |
| B29 | `verify --json`, `qshift report <evidence>`, `pyproject.toml` (`qshift` command) | C | Tests | ✅ |
| B30 | Timestamps via a `qcc`-built helper (K1), progress stages (K2), host SDP + digests (K3), SSH_EXTRA (K4), kill (K5), examples (K6), CI (K7), fresh evidence (K8) | X | See `hack/research/codex-brief-final.md` | ⬜ waiting for Codex to start |
| B31 | GitHub Pages: the two real reports as the Devpost "Try it out" link | C | Opens without install | ✅ built by `scripts/build_site.py` into `site/`; goes live when the repo is public |
| B32 | Finish review + DESIGN.md for the UI | C | Reviewer verdict; DESIGN.md written | ✅ reviewer: ship (8/8 fixes resolved); `qshift/DESIGN.md` |

### What Claude and Codex do while the licence is pending
These items don't need the guest: B06, B10, B15, and the host-side parts of B17 and B21. Next is B04 (guest script) in draft form against QNX's documented `mkqnximage` options, finished once the SDP is installed.

## 10. Change log
- 15 Dec ~01:00 IST: UI built (B27–B29); Studio verified both real verdicts on the guest; 40 tests pass. Codex brief K1–K8 issued, not started yet.

- **14 Dec ~19:30 IST (Claude): first real verdicts.** `qshift verify --guest qshift-qnx` (an SSH alias in `~/.ssh/config`) gives EQUIVALENT 3/3 on the baseline and NOT EQUIVALENT 3/3 on the mutation. Guest fixes needed on the way: tools linked into `/system/bin` (now done by `put-tools.sh`); `probe.sh` function renamed from `stop` (a QNX sh alias); harness uses `restart server` (not `-s`), stops SLM components by name before SIGTERM, and calls `plmsctrl -i`. Evidence saved in `qshift/evidence/`. CLI: missing `--plms` file now gives a clear error. Tests: 24 pass.

- **14 Dec evening (Claude):** QNX guest running under VirtualBox 7.2.22 (`D:\qshift-vbox`, VM `qshift`, SSH on 127.0.0.1:2222, key `~/.ssh/qshift_qnx`). `put-tools.sh` passes: slm, slmctl, plms and plmsctrl are on the guest. The real `plms -d` rejected two things in the emitter, now fixed and pinned by a test: `term_timeout` must be a bare number and `start_sequence`/`stop_sequence` entries must be quoted. Tests: 23 pass.
- 14 Dec: B06, B10 and B15 done. B04 drafted in `qshift/guest/` (untested until the SDP is installed). Finding: the mkqnximage image lacks QPLMS, so `put-tools.sh` copies it from the SDP; request to Codex logged in COLLAB.md.
- 14 Dec: v1.0. Concept and scope approved by the user. Backlog created from `06-scope.md`.
