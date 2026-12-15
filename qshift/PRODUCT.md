# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Framework, chosen by the user (14 Dec 2026): Svelte 5 + Vite + TypeScript (the framework pick between React and Svelte was delegated; Svelte chosen because its compiled output is small enough to inline into a single-file report). The build emits one self-contained HTML app (JS and CSS inlined, no network). The Python tool ships that built file, so users without Node can run everything; Node is needed only to change the UI. Studio's server is Python standard library only.

## Users

1. **QNX platform / integration engineers** migrating a QNX SDP 8.0 system from SLM (System Launch and Monitor) to QPLMS (the safety-certified Process Launch and Monitor Service). They own the boot and recovery configuration of a product (automotive, medical, industrial, robotics). The job: convert the config, understand every mapping, and get evidence that restart/recovery behaviour did not change before they ship.
2. **Reviewers** of that migration (safety, architecture leads) who read the HTML report, not the tool.
3. **QNX Global Hackathon 2026 judges** (BlackBerry QNX engineers, developer relations, academics, marketing) who mostly experience the product through a sub-3-minute video, the Devpost description and, if they choose, the report on GitHub Pages.

## Product Purpose

QShift converts an SLM XML config into a QPLMS config with a ledger that ties every generated line to its SLM source (EXACT / CHANGED / UNSUPPORTED, with doc links), then proves on a real QNX 8.0 target that recovery behaves the same: it runs identical probe processes under `slm` and under `plms`, performs the same operation (restart of a component), records what each supervisor did, and checks obligations derived only from SLM semantics. Result: EQUIVALENT, NOT EQUIVALENT (naming the failing obligations) or UNVERIFIED (no trace, no verdict). Success: an engineer catches a recovery regression before it ships, and a reviewer can see why.

## Positioning

Converters translate syntax. QShift's oracle is independent of its translator (obligations come from SLM semantics, not from the emitted config) and its verdict comes from traces captured on a real QNX target, not from static analysis. It refuses to claim equivalence without a trace.

## Operating Context

- CLI on Windows/macOS/Linux host; QNX 8.0 x86_64 guest over SSH (VirtualBox, QEMU, VMware or hardware).
- A verify run takes roughly 60 to 90 s on the guest.
- Evidence bundles (`evidence/<run>/`) are replayable without QNX or a licence.
- Reports get attached to reviews, committed next to configs, and shown on screen in the hackathon video.

## Capabilities and Constraints

- Commands: `convert`, `obligations`, `verify --guest | --replay`, `--report`; exit codes 0 / 2 / 3.
- Operations: restart and crash (`kill -9`). Kinds: started_before, term_before, relaunched, start_after, untouched.
- Traces: event order, PIDs, liveness, QNX monotonic timestamps. The verdict uses order, PIDs and liveness; times are reported, never claimed as real-time guarantees.
- Not a safety-certification artefact; fixture processes stand in for real services.
- Terminology: SLM, QPLMS (`plms`, `plmsctrl`), session vs stateless dependency, component, obligation, trace, evidence bundle, ledger.

## Brand Commitments

- Independent identity: QShift names QNX in text only. No QNX or BlackBerry logo, no QNX brand colours (user decision, 14 Dec 2026; also the hackathon rule on other companies' marks).
- Voice: plain, exact, engineer-to-engineer. Says limits out loud.

## Evidence on Hand

- Real QNX 8.0 evidence: `evidence/real-baseline/` (EQUIVALENT 3/3), `evidence/real-mutated/` (NOT EQUIVALENT 3/3; O4, O5, O6 fail under QPLMS). Guest: `QNX qshift 8.0.0 ... x86pc x86_64`.
- Example: `examples/session-client/slm.xml` and its mutation.
- No users, customers, testimonials or benchmarks exist; none may be invented.

## Product Principles

1. No verdict without a trace: UNVERIFIED is a first-class, honest state.
2. Every claim points at evidence: a line number, an event, a file.
3. The divergence must be visible, not just stated.
4. Works offline and from a single file; nothing to install to read a report.

## Accessibility & Inclusion

WCAG 2.2 AA: keyboard operable, visible focus, reduced-motion respected, status never conveyed by colour alone, readable in light and dark.
