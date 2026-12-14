---
version: 1
slug: "web-src-app-svelte"
primary_target: "web/src/App.svelte"
related_targets: ["qshift/ui/app.html"]
---

Scope: QShift UI, one Svelte app with two modes: the self-contained report (Read-leaning Operate) and Studio (Operate). Visitor mode: Operate.
Audience: QNX integration engineers migrating SLM to QPLMS; reviewers; hackathon judges watching a sub-3-minute video.
Job: see in seconds whether recovery changed, then see exactly where and why, down to the trace line, config line and file digest.
Constraints: offline single file for the report; WCAG 2.2 AA; light and dark; reduced motion; no QNX marks.

## Direction contract
THESIS: Every verify run is issued as a certificate of recovery equivalence, and its proof is a timetable: each component is a station, each supervisor's recovery is a train path across event time, and a broken path is the regression. Refuses the category default of a CI dashboard of cards, pills and a red banner.
OWN-WORLD: Cool paper ground #F5F7F6 (dark: deep ink-teal night #0C1416), ink #12171E, registrar teal #12525A owning the rail and structure, SLM path in signal green, QPLMS path in signal amber, verdict red #C42B2B and pass green only for results. Ruled hairline fields, tabular monospace numerals, a security-tint band behind the seal, a rectangular rubber-stamp verdict that never disappears.
STORY: The visitor reads the stamp and one plain sentence, watches the two paths replay and part at the restart, clicks a failing check to see the exact trace lines and the SLM line it came from, and leaves with a report they can attach to a review.
FIRST VIEWPORT: Teal rail left (runs, sections). Main: ruled certificate head (run no., operation, target, supervisors, evidence digest) with the stamp at right; the verdict sentence; the timetable panel filling the rest (stations server/client/control, restart marker, SLM green path, QPLMS amber path, red rings at missed events) with replay controls; checks O1 to O7 as a signal column beside it.
FORM: Combined by the user from the assigned direction (Test Certificate) and the pick (Graphical Timetable). seed:7ed2461e6a828ef3
Signature move: the timetable replay, both paths drawn event by event and diverging at the restart, with the stamp landing once the replay completes.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
