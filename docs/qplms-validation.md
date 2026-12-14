# QNX recovery migration decision

**13 December 2026 · HOLD the pivot. Keep the SLM checker as the submission candidate.**

## In plain language

A team upgrades the software that restarts its services. After the upgrade, the whole system can turn on normally. The first time a stateful server restarts, an old client can keep running even though its session with the server has gone away. Our proposed tool would show the reviewer which setting changed, which client stayed up and which recovery rule the team expected.

## Evidence

| Question | Finding | Decision |
| --- | --- | --- |
| Is there a concrete migration risk? | QNX deprecated HAF/HAM, recommends QPLMS, and published a migration example where preserving a subsystem's restart order matters. QPLMS documents the difference between session and stateless dependencies under an explicit restart. | Documented mechanism and timing. |
| Did we observe it on QNX? | No licensed target or deployed license was available. The host had no accessible `qcc`, `plms`, `plmsctrl`, or QNX image. The official download route requires a myQNX account with an assigned license. The repo now contains a native experiment and its trace checker. | Native gate blocked. |
| Is there an independent customer? | Public searches for exact HAF/HAM and QPLMS migration terms found QNX guidance and adjacent recovery work. No public source checked identified a team in an active migration that needed a separate check, provided a representative config, or measured time spent reviewing such a change. No interviews were conducted. | Demand and business impact unverified. |
| Can another entry demonstrate restarts? | Yes. Recovery Lab exercises a bounded QNX worker restart policy. qnx-resmgr-restart-test captures native resource-manager disappearance and return. Faultline measures recovery. | A restart trace alone is already a competitive baseline. |

[HAF/HAM deprecation](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.discontinuation_notice/topic/general.html) · [QNX 8.0.6 documentation update](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.6_prod_release_notes/8.0.6_doc_rn.html) · [QNX migration guide, scenario 5](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html) · [QNX Everywhere](https://qnx.software/en/developers/get-started/qnx-everywhere) · [Recovery Lab](https://devpost.com/software/qnx-recovery-lab) · [Resource-manager restart test](https://devpost.com/software/qnx-resmgr-restart-test) · [Faultline](https://github.com/zuhairhalawa/faultline)

The differentiator to test is a migration review using a pre-existing recovery obligation, the exact candidate configuration line, and attributable evidence for the baseline, mutation and repair. A search of public entries establishes what we saw and leaves open how competitors will develop their entries. A vendor example is a credible basis for a fixture. A review based on a practitioner-owned obligation or sanitized configuration is a stronger basis for selecting a product.

## Decision gates

- **GO on the pivot** after baseline and restored runs show the session client receiving TERM first, the mutated client remains alive, and the control remains alive in all runs. Require one independent engineer with an active or recent migration to supply a team-owned obligation or sanitized equivalent and use the result to make a review decision. This qualifies the hackathon direction. It is one team of demand evidence.
- **PIVOT the scope** if a native run passes and practitioners name a different recurring review problem. Change the targeted workflow only after seeing the relevant configuration and acceptance criteria.
- **KILL the submission pivot** if either gate remains unmet by the submission decision. The Devpost deadline is 16 December at 12:30 a.m. IST. Keep the completed SLM path available. [Official schedule](https://qnx.devpost.com/details/dates)

## First practitioner interview

Ask a platform integration or embedded verification engineer to walk through their last supervisor change. Establish their exact tool versions, the process behavior someone had to approve, the evidence they used, and what made them repeat a test or block signoff. Ask for a sanitized one-rule example and have them judge it from an ordinary diff and bench log before showing the proposed review. Record the review verdict, elapsed time, setup time and whether they would bring a second subsystem.

The business unit is hours per repeat subsystem review, measured with and without the proposed workflow on the same case. Track bench occupation independently. Estimate reach from teams with an active migration and a qualifying requirement. Fleet installation figures and general adoption of SDP 8 do not enumerate this customer segment.

## Reproduce the technical work

Use the [native experiment](../experiments/qplms-restart/README.md) on an entitled QNX target. The Linux host checks passed shell syntax, the out-of-target guard, actual probe readiness and TERM recording, and eight constructed trace cases covering success and regression paths. A trace becomes native evidence only when generated by the licensed guest and presented with its image version, configs and raw output.
