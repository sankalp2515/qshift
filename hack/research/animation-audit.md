# Animation audit (15 Dec 2026, improve-animations, standard effort)

Scope: the landing page's own CSS (`qshift/site/index.html`; kit files under `site/assets` were not touched) and the report and Studio UI (`qshift/web/src`).

| # | Severity | Category | Location | Finding | Fix applied |
|---|---|---|---|---|---|
| 1 | MEDIUM | Physicality, interruptibility | `web/src/styles/theme.css` `.btn:active` | The press was a 1px `translateY` with no transform transition, so it snapped. These buttons (replay step, play) are pressed many times a session | `transform: scale(0.97)` with `transform 160ms cubic-bezier(0.23, 1, 0.32, 1)`; colour changes moved to plain `ease` |
| 2 | MEDIUM | Easing and duration, frequency | `web/src/components/Timetable.svelte` `.gap.pulse .ring` | 600ms keyframe from `scale(1.8)` on every replay step, including arrow-key stepping; over the 300ms UI budget and restarts from zero | 240ms, from `scale(1.3)`, strong ease-out |
| 3 | LOW | Performance | `web/src/components/Studio.svelte` `.indet span` | Progress bar animated `width` (layout) | `transform: scaleX()` from the left edge, same 250ms linear |
| 4 | LOW | Duration | `web/src/components/Stamp.svelte` | Verdict entrance 420ms plus 80ms delay | 280ms plus 60ms, strong ease-out; reduced motion keeps it off |
| A | Missed opportunity | Purpose | `site/index.html` hero trace | The two events QPLMS never made appeared like every other dot, though they are the story | One 240ms settle (`scale(1.35)` to 1) when they appear; step fades shortened to 240ms; both only under `prefers-reduced-motion: no-preference` |

Cleared: hover styles change colour only (no ungated hover motion); the report's global reduced-motion rule keeps state changes but removes movement; replay under reduced motion jumps to the end; Studio's spinner and skeleton shimmer are constant motion with `linear`, which is correct.

## Review (`/review-animations`, 15 Dec)

First verdict: **Block**. The replay ring's keyframe also fired on arrow-key stepping (keyboard-initiated, rapid, restarts from zero). Fixed: it now plays only during Play (`Timetable.svelte`, `class:pulse={rs.playing && ...}`). Also fixed: both settle effects start from `scale(1.15)` instead of 1.3 and 1.35, and reduced motion in the report now keeps colour and opacity fades while dropping movement (`theme.css`). After the fixes: **Approve**.
