# Stage 9: Pitch, QShift (draft 14 Dec 2026, before the build)

## In plain words
The video is under 3 minutes. It tells one story: QNX is moving everyone to its new safety-certified launcher. A one-word mistake in that move doesn't break startup; it breaks recovery, silently. QShift translates the config, then proves on real QNX that recovery didn't change, and catches the mistake.

## Story (video, 2:50 target)
| Time | Beat | Words (draft) | On screen |
|---|---|---|---|
| 0:00–0:15 | Hook | "This QNX system boots fine. Watch what happens when its server restarts." | Two timelines; the client keeps its old PID, then the text "booted fine · recovered wrong" |
| 0:15–0:40 | Why now | "QNX has deprecated HAF and HAM, its old high-availability framework, in favour of QPLMS, its safety-certified process launcher. QNX's own migration guide says launch must move from boot scripts and SLM to plms. But there's no SLM mapping, and nothing tests recovery." | Quotes from QNX docs with URLs |
| 0:40–1:00 | Why it's hard | "SLM and QPLMS both say session and stateless, but defaults, repair policies and some waits differ. Every mistake still boots. You only find out when something fails in the field." | Ledger rows: EXACT / CHANGED / UNSUPPORTED |
| 1:00–2:00 | **Live demo** | convert → verify (both supervisors on QNX 8.0, `uname`) → one-word edit → NOT EQUIVALENT → report | Terminal plus HTML report |
| 2:00–2:20 | How it works | "The old config is the specification. QShift derives recovery obligations from SLM, runs fixture services under both supervisors on a QNX 8.0 guest, and compares the observed TERM/START order and PIDs." | Architecture diagram |
| 2:20–2:40 | Impact + AI | "Every QNX team moving to QPLMS can attach this report to their migration review. The AI assistant drafts the hard mappings, citing QNX docs, but only the run on QNX can say equivalent." | Report footer, assistant output |
| 2:40–2:50 | Close | "QShift. Move to the certified launcher without changing how your system heals. Open source, try it without a licence in replay mode." | Repo URL, licence |

Rubric mapping: Tech (both supervisors driven on QNX 8.0, 1:00–2:00), Design (three commands, one report, replay mode), Impact (0:15–0:40, 2:20), Innovation & AI (the config as spec, a differential check across supervisors, AI that proposes but never approves, 2:00–2:40).

## Numbers ledger (fill from real runs; never type a number that hasn't been printed by the tool)
| Number | Source | Status |
|---|---|---|
| Ledger counts (EXACT/CHANGED/UNSUPPORTED) | `qshift convert` output on the demo config | to be measured |
| Obligations per config | `qshift obligations` | to be measured |
| PIDs in the wow shot | `evidence/<run>/plms/events.tsv` | to be measured on the guest |
| "3 of 3 reruns agree" | three evidence dirs | to be measured |
| QPLMS "safety-certified" | [QPLMS overview](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_overview.html) | public, verified 14 Dec |
| HAF/HAM deprecated | [discontinuation notice](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.discontinuation_notice/topic/general.html) | public, verified 13 Dec |
| "launch… boot script, shell script, slm … to plms" | [migration guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) | public, verified 13 Dec |
| Royalty backlog > $1.2B | finviz copy of the BlackBerry release, 20 Oct 2026 | public; use only if needed |

Banned claims: anything about SLM's certification; latency guarantees or performance comparisons; customer adoption; "found a bug in QNX". Allowed (15 Dec): the measured recovery times from `events.tsv`, always labelled "VirtualBox guest, information only" (kill: SLM 1386.3 ms, QPLMS 1306.6 ms to client back; repair backoff: 2218.7 ms and 2078.3 ms to server back).

## Deck
`hack/deck/QShift-pitch.pptx` (8 slides), built from this file.

## Q&A prep (to run judge-panel in mock mode after the build)
- Oracle? The obligations come from SLM semantics, independent of the translator.
- What's faked? Fixture services stand in for real ones; the supervisors and QNX are real.
- Why not the migration guide? It covers HAF only, maps by hand and executes nothing.
- Who pays? QNX platform teams per migration project; open source for the community.
- Next month? Crash obligations, HAF `ham_*` input, aarch64 hardware, a CI action, custom rules.
- Validation? Public docs and QNX's own deprecation. No interviews; we say so.
