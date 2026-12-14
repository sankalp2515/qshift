# Stage 5: Value proposition and model, QShift (14 Dec 2026, autopilot)

The earlier version (for H) is archived at `research/05-value-H-superseded.md`.

## In plain words
QNX has a new process launcher, QPLMS, which starts, watches and restarts the programs in a QNX system. It's safety-certified, and QNX is telling customers to move to it. Moving means rewriting startup files by hand. A mistake doesn't stop the system from starting: it only shows up the day something crashes and the system recovers the wrong way. **QShift converts the old SLM startup file to QPLMS, explains every line it changed, and then proves on a real QNX system that both versions recover the same way.**

## Value proposition
> **For QNX platform integrators** moving startup and recovery from SLM to QPLMS, QNX's safety-certified launcher, **QShift** converts the configuration, marks every mapping as exact, changed or unsupported with the QNX doc behind it, and **proves on a QNX 8.0 target that the old and new configurations meet the same recovery obligations**. **Unlike** the manual migration guide, which covers HAF scenarios only, **and unlike boot testing**, which never exercises recovery, QShift catches the configuration that boots fine and recovers wrong.

## Kept pains → relievers
| Pain | Reliever |
|---|---|
| Hand translation of SLM XML into QPLMS syntax (two formats, many elements) | `qshift convert`: deterministic SLM→QPLMS translation with a line-by-line mapping ledger (SLM line ↔ QPLMS line) |
| Semantic traps that don't fail at boot (dependency type, defaults, recovery policy, `waitfor blocks`, prerequisite-restart rule) | Mapping rules marked EXACT / CHANGED / UNSUPPORTED, each citing the QNX doc that defines both behaviours, and a QPLMS-specific trap linter |
| No proof that recovery behaviour survived the migration | `qshift verify`: obligations are derived automatically from the SLM config (the old config *is* the spec), executed under both supervisors on a QNX target, and compared on observed events (TERM/START order, PIDs, liveness) |

## Kept gains → creators
| Gain | Creator |
|---|---|
| Sign-off evidence for a migration review | A migration report (HTML + JSON) with side-by-side timelines per supervisor, an obligation verdict table, raw `slmctl`/`plmsctrl listall` snapshots, guest `uname` and SDP version, and a rerun command |
| Confidence in each later edit of the QPLMS config | `qshift verify` reruns as a regression check after every change. The mutation demo shows it catching a one-word edit |

## Model (raw-idea depth)
- **Key resources:** the mapping rule set (data with doc citations), the obligation deriver, the target harness (QEMU guest, probe fixture, trace collector), the report generator.
- **Transactions:** an open-source CLI (free). Commercial tier for teams: CI integration on their own targets and hypervisor guests, evidence bundles formatted for safety-case work products, and custom rules for proprietary launch patterns. A services partner route fits too: QNX professional services already exists for migrations, and QShift can make that work faster.
- **Value:** integrators save review days and catch recovery regressions before vehicle-level test. QNX gets faster adoption of its safety-certified launcher and fewer customers stuck on deprecated HAF/HAM.
- **Story:** "Move to the certified launcher without changing how your system heals."

## Unit of sale and pricing (illustrative, labelled an assumption)
- Unit: per subsystem migration (project licence), or per CI target per month for regression use.
- Assumed price: $2,000 per project, against an estimated 1–3 engineer-days of review saved per subsystem (at an assumed $800 a day, that's $800–$2,400 per subsystem, before the cost of a missed recovery bug in the field). We don't present unit economics on stage beyond one line, because viability isn't scored.

## Metrics
- **North star:** recovery obligations verified equivalent per migrated subsystem.
- **Inputs:** share of SLM elements mapped EXACT or with an explained CHANGED (a coverage %); number of obligations auto-derived per config.
- **Guardrail:** zero "equivalent" verdicts without a target trace. The tool never claims equivalence from static analysis alone; a static-only result is labelled "unverified".
- **Pilot success:** 3 real-world-style SLM configs (an echo of QNX's own documented SLM sample, a networking chain, a session client-server) converted with full ledgers, all obligations verified on QEMU, and the mutation caught every time (3 of 3 reruns).

## Answers to judge questions we expect
1. *"The two supervisors differ by design. What is your oracle?"* The obligations come from the source config's declared semantics (`session` means the dependent is stopped first and relaunched; `stateless` means it is untouched; `repair` gives an attempt count and spacing). Each is checked against observed events on target under both supervisors. Where the two are documented to differ, the ledger says CHANGED and the obligation is marked "expected to differ", so it isn't silently passed.
2. *"Why not just read QNX's migration guide?"* The guide maps HAF scenarios. It doesn't map SLM elements, and it doesn't execute anything. QShift does both, and the run is the evidence.
3. *"Is this only the session/stateless demo?"* No. Version 1 rules cover depend (type and default), waitfor (pathname/delay/exits/blocks), repair (none/stop/restart/backoff), stop (signal/child/timeout), envvar, user, priority and command args. The demo shows one; the report shows all.
4. *"Where is the AI?"* (Should scope) For UNSUPPORTED or CHANGED mappings, a grounded assistant drafts the closest QPLMS construct and cites the QNX doc page it relied on, then `qshift verify` decides. AI never marks anything as equivalent.

## Responsible-by-design
- **Interpretability:** every mapping shows both source lines and the doc link; every verdict shows the raw events.
- **Safety honesty:** QShift produces migration regression evidence on a development guest. It is **not** a safety certification artefact, and the report says so in its footer.
- **Privacy:** runs locally. If AI is enabled, only the unsupported element and its doc context are sent, never the whole config.
- **Security:** fixtures run in a disposable QEMU guest. `plmsctrl` is documented as "not intended for production use", so we only use it on the test guest.

## Gate 5: GO (auto)
The value proposition is clear and differentiated (convert + explain + prove on target). Weakest point: demand is inferred from QNX's own deprecation and migration guidance, not from customer interviews. The pitch says exactly that.
