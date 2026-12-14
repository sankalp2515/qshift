---
name: QShift
description: Every verify run issued as a certificate of recovery equivalence, proven by a graphical timetable.
colors:
  paper: "#f5f7f6"
  paper-2: "#eaefed"
  sheet: "#fbfcfb"
  ink: "#12171e"
  ink-2: "#3a4648"
  ink-3: "#5b6a6b"
  rule: "#c7d3d1"
  rule-strong: "#8fa5a2"
  grid: "#dfe7e5"
  tint: "#e2ecea"
  registrar-teal: "#12525a"
  registrar-teal-2: "#1b6a73"
  on-teal: "#e6f1f0"
  on-teal-2: "#a9cbc8"
  signal-green: "#23804f"
  signal-amber: "#9c5a00"
  verdict-red: "#c42b2b"
  verdict-red-soft: "rgba(196, 43, 43, 0.1)"
  pass-green: "#1f7a4a"
  caution-amber: "#9a5b00"
  caution-amber-soft: "rgba(184, 107, 0, 0.12)"
  no-verdict: "#5b6a6b"
  focus-blue: "#0e6c8a"
typography:
  display:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "\"tnum\" 1"
  body-sm:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 600
    letterSpacing: "0.08em"
  data:
    fontFamily: "JetBrains Mono, ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "0.875rem"
    fontWeight: 600
    lineHeight: 1.5
  code:
    fontFamily: "JetBrains Mono, ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.65
  stamp:
    fontFamily: "Public Sans, Segoe UI, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "0.06em"
rounded:
  none: "0px"
  sm: "2px"
  md: "4px"
spacing:
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "48px"
  s8: "64px"
components:
  button:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "32px"
  button-hover:
    backgroundColor: "{colors.tint}"
  button-primary:
    backgroundColor: "{colors.registrar-teal}"
    textColor: "{colors.on-teal}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "32px"
  button-primary-hover:
    backgroundColor: "{colors.registrar-teal-2}"
  button-quiet-hover:
    backgroundColor: "{colors.tint}"
  segmented-on:
    backgroundColor: "{colors.registrar-teal}"
    textColor: "{colors.on-teal}"
    padding: "5px 10px"
  filter-chip:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "4px 12px"
  input:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "6px 8px"
    height: "32px"
  rail:
    backgroundColor: "{colors.registrar-teal}"
    textColor: "{colors.on-teal}"
    padding: "24px 16px"
    width: "248px"
  rail-link:
    textColor: "{colors.on-teal}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.md}"
    padding: "7px 8px"
  certificate-field:
    backgroundColor: "{colors.sheet}"
    padding: "10px 14px 11px"
  stamp-fail:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.verdict-red}"
    typography: "{typography.stamp}"
    padding: "12px 16px 10px"
    width: "260px"
  stamp-pass:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.pass-green}"
    typography: "{typography.stamp}"
  stamp-unverified:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.no-verdict}"
    typography: "{typography.stamp}"
  check-row-failing:
    backgroundColor: "{colors.verdict-red-soft}"
    typography: "{typography.body-sm}"
  check-row-open:
    backgroundColor: "{colors.tint}"
---

# Design System: QShift

## Overview

**Creative North Star: "The Certificate and its Timetable"**

QShift issues every verify run as a printed test certificate, and proves it with a railway graphical timetable. The certificate supplies the paper: cool off-white ground, ruled hairline fields, tabular monospace values, a guilloche security tint behind the seal, and a rectangular rubber-stamp verdict that never leaves the page. The timetable supplies the evidence: components are stations, each supervisor's recovery is a train path across shared event time, and a missed event is drawn as a ringed gap on the path that should have made it.

Structure belongs to registrar teal. It owns the left rail, the selected state of segmented controls, the primary button and the seal's security tint. Colour carries meaning everywhere else and nowhere decoratively: signal green is the SLM path, signal amber is the QPLMS path, verdict red and pass green appear only for results. Density is that of an engineering document: 12 to 16px cell padding, hairline rules between every field, and numbers set in JetBrains Mono with tabular figures so columns of PIDs and digests align.

The surface is flat paper. Depth comes from ruled borders and tonal fills (sheet on paper, tint on hover), with one soft shadow lifting the certificate head. The system refuses the CI-dashboard default of rounded cards, pills and a red banner: corners stay at 4px or square, status is a drawn signal lamp plus its word, and the verdict is a stamp, not a toast.

**Key Characteristics:**
- Ruled hairline fields (1px `rule`, 1px `rule-strong` at panel edges, 2px `ink` above every section head).
- Registrar-teal rail as the only large colour field; everything else is paper and ink.
- Two signal colours bound to the two supervisors, never swapped, never reused for status.
- Verdict as a rotated double-ruled rubber stamp that lands with the replay and re-strikes when it completes.
- Status always as shape plus word (lamp disc, ring, cross, dashed outline), never colour alone.
- Every value in tabular monospace; every label in small tracked uppercase, as on a printed form.
- Full light and dark themes on one token set, plus `#still` and reduced-motion paths that remove all motion.

## Colors

A cool, near-neutral paper-and-ink palette with one structural teal and four meaning-bound signal colours. Dark theme (`:root[data-theme="dark"]`) remaps every token; dark counterparts are listed in parentheses.

### Primary
- **Registrar Teal** (dark #0f3f45): The structural colour. Fills the 248px rail, the primary button, the selected segment of segmented controls, and the guilloche tint (drawn in Registrar Teal 2 at 32% through the mask). Text on it uses On-Teal.
- **Registrar Teal 2** (dark #1d5a61): Hover state of teal surfaces, link colour in light mode, hover border of buttons and inputs, progress fill in Studio, ledger tag tokens.
- **On-Teal / On-Teal 2** (dark #e2efed / #9cc0bc): Primary and secondary text on the rail. Rail hover and active backgrounds are On-Teal mixed at 9% and 16% over the teal.

### Secondary
- **Signal Green, SLM** (dark #4cc283): The SLM train path (solid 2.25px line), its START dots and STOP diamonds, its track labels and PIDs, and string tokens in code panes.
- **Signal Amber, QPLMS** (dark #f0a63a): The QPLMS train path (dashed 7 4), its events, labels and PIDs, and attribute tokens in code panes.

### Tertiary
- **Verdict Red** (dark #ff6b63): Failing results only: the NOT EQUIVALENT stamp, FAIL lamps, missed-event rings and crosses, gap tags. Its soft form (dark rgba(255,107,99,0.12)) fills failing check rows, gap rows in the event table and UNSUPPORTED ledger lines.
- **Pass Green** (dark #4cc283): Passing results only: the EQUIVALENT stamp, PASS lamps, completed Studio steps, EXACT ledger counts and a 6% wash on EXACT ledger lines.
- **Caution Amber** (dark #f0a63a): CHANGED-in-meaning ledger lines and the lint list border; its soft form is their fill.
- **No Verdict** (dark #8a9d9b): MISSING lamps (hollow disc) and the dashed UNVERIFIED stamp.

### Neutral
- **Paper** (dark #0d1517): Page ground.
- **Paper 2** (dark #121d20): Skeleton shimmer midpoint; secondary ground.
- **Sheet** (dark #101a1c): Every panel, field, button and stamp face. Panels are sheet on paper, never paper on paper.
- **Ink / Ink 2 / Ink 3** (dark #e4ecea / #b9c7c5 / #8a9d9b): Primary text and section rules; secondary prose; labels, line numbers, captions and grid numerals.
- **Rule / Rule Strong** (dark #2b3b3e / #46605f): Hairlines inside panels; panel edges, control borders, table header rules.
- **Grid** (dark #1b2a2d): Timetable column grid and the hatch behind lanes.
- **Tint** (dark #16272a): Hover fill for buttons and rows, open check row, skeleton.
- **Focus Blue** (dark #6cc7e6): The 2px focus outline (offset 2px) and the focused source line in code panes.

### Named Rules
**The Two Trains Rule.** In the timetable and its legend, green is always SLM and amber is always QPLMS: paths, events, track labels and PIDs. Pass green and caution amber sit on the same hues (identical in dark), so a result is never told by hue alone; it always carries its lamp, ring or word.

**The Results-Only Rule.** Verdict red and pass green appear only where a check result is being reported. No decorative red, no green success chrome.

**The Teal Owns Structure Rule.** Registrar teal is the one large colour field (the rail) and the one selected-state fill. It never marks a result.

## Typography

**Display Font:** Public Sans (with Segoe UI, system-ui, sans-serif)
**Body Font:** Public Sans
**Label/Mono Font:** JetBrains Mono (with ui-monospace, Cascadia Mono, Consolas, monospace), ligatures off

**Character:** A plain government-issue sans for the document and a precise monospace for every value it certifies. Both are self-hosted variable WOFF2 files inlined into the single-file report. The body sets `font-feature-settings: "tnum" 1` globally, so all figures align.

### Hierarchy
- **Display** (700, 1.75rem, 1.15): The certificate title, "source → QPLMS", with the arrow in Ink 3 at weight 400. One per page.
- **Headline** (700, 1.375rem): Section heads (Recovery trace, Conversion ledger, Evidence), each sitting under a 2px ink rule with a one-line Ink 2 description beside or below it.
- **Title** (400, 1.125rem, 1.5, max 75ch): The plain-language verdict sentence under the certificate.
- **Body** (400, 0.9375rem, 1.5): Prose and certificate field values (values at weight 600).
- **Body Small** (0.8125rem): Buttons, check rows, nav links, tables, section descriptions.
- **Label** (600, 0.6875rem, 0.08em, uppercase): Certificate field labels, check column heads, code pane captions, rail group labels. Labels name the value directly beneath them; they never sit above a heading.
- **Data** (JetBrains Mono 600, 0.875rem): Certificate number, operation, target, supervisors, digests, the replay readout.
- **Code** (JetBrains Mono 400, 12.5px, 1.65): Config panes with a 44px right-aligned line-number gutter.
- **Stamp** (800, 1.375rem, 0.06em, uppercase): The verdict word; its subline is 700, 0.6875rem, 0.08em uppercase. Mini stamp: 0.875rem and 0.5625rem.

Timetable SVG text runs on its own small scale: station names 700 14px, column numbers 500 11px mono, PIDs 500 9.5px mono, track labels 600 8.5px mono, marker and gap tags 11px.

### Named Rules
**The Form Field Rule.** Every certified value is mono and every label is small tracked uppercase in Ink 3. If a number can be compared, it is tabular.

## Layout

A fixed left rail plus one document column. The shell is a two-column grid (248px rail, `minmax(0, 1fr)` main); the rail is sticky at full viewport height and its teal is also painted as a 248px gradient on the shell so it never ends short. The report column caps at 1480px with padding 24px top, 32px sides, 64px bottom, and stacks sections 32px apart; each section stacks its parts 16px apart.

The first viewport is the certificate head (title row and a 4-column ruled field grid on the left, a 300px seal cell on the right), the verdict sentence, then the trace grid: timetable and check detail on the left, a 400px check column on the right.

Spacing runs on an 8px-based scale (8, 12, 16, 24, 32, 48, 64). Cell padding inside ruled grids is tighter and hand-set (10px 14px for certificate fields, 8px 12px for rows and captions) so hairlines stay close to their content.

Responsive behaviour: at 1280px the trace grid drops to one column (checks below the timetable). At 980px the certificate stacks title, seal, fields. At 720px report padding shrinks to 16px 12px. At 640px certificate fields go to two columns. At 520px check rows lose their column header and stack the lamps under the text. Studio collapses its two-pane workbench at 1100px and 900px. Print hides the rail and controls (`.no-print`), whitens paper and sheet, and keeps sections from splitting.

## Elevation & Depth

Flat paper with ruled edges. Depth is conveyed by fills (sheet panels on paper ground, tint on hover and selection) and by rule weight (hairline inside, strong at the panel edge, 2px ink above sections). One shadow exists, and it lifts only the certificate head, the document being certified.

### Shadow Vocabulary
- **Certificate lift** (`box-shadow: 0 1px 2px rgba(18,23,30,0.06), 0 6px 18px -8px rgba(18,23,30,0.18)`; dark `0 1px 2px rgba(0,0,0,0.3), 0 8px 22px -10px rgba(0,0,0,0.6)`): The certificate head only.

### Named Rules
**The One Sheet Rule.** Only the certificate head floats. Every other panel is a ruled sheet sitting flat on paper.

## Shapes

Square and near-square. The radius scale stops at 4px: controls, inputs, rail links, the timetable frame and mini-stamp container use 4px; SVG tags (operation marker, gap tag) use 2px; ledger filter chips, check panels and certificate cells are square. Nothing is pill-shaped.

The recurring geometry comes from the two source worlds. From the certificate: the rotated rectangular stamp (-3.5deg full, -2deg mini) with a 3px border plus a 1px outline offset 3px, double-ruled like a rubber stamp; the guilloche band, four interleaved sine polylines (0.6px stroke) tiled at 120x20px as a CSS mask over Registrar Teal 2 at 32% opacity. From the timetable: dashed station lines (2 3), the dashed operation marker (5 4) with a solid ink label box, circles for START, 45-degree diamonds for STOP, round-capped 5px life bars at 30% of the supervisor colour, and dashed red rings (3 2.5) with a cross for a missed event.

## Components

### Buttons
Quiet, ruled and small; they belong to a form, not a marketing page.
- **Shape:** gently squared (4px), 32px minimum height, 0 12px padding, 600 weight at 0.8125rem, 16px stroke icon with 8px gap.
- **Default:** sheet face, 1px Rule Strong border, ink text.
- **Primary:** Registrar Teal face and border, On-Teal text; hover moves to Registrar Teal 2.
- **Quiet:** transparent face and border; hover shows tint.
- **Hover / Active / Disabled:** hover fills tint and turns the border Registrar Teal 2 (150ms, `--ease`); active nudges down 1px; disabled drops to 55% opacity with a not-allowed cursor.

### Segmented control
Replay speed and view toggles: one 1px Rule Strong frame at 4px, segments split by hairlines, 0.75rem 600 text, selected segment filled Registrar Teal with On-Teal text.

### Filter chips
Ledger class filters: square, 1px Rule Strong, sheet face, 4px 12px. Count numerals are coloured by class (pass green, caution amber, verdict red). Toggled off, a chip drops to 55% and its label is struck through, so state reads without colour.

### Inputs / Fields
- **Style:** sheet face, 1px Rule Strong, 4px radius, 6px 8px padding, 32px min height, inherited type.
- **Hover:** border to Registrar Teal 2. **Focus:** the global 2px Focus Blue outline at 2px offset.

### Navigation (Rail)
The registrar's spine. Teal column, 24px 16px padding, 24px between groups. Brand mark is a drawn three-rule timetable with a path crossing it, next to "QShift" at 800 1.1875rem. Group labels in On-Teal 2 label style. Links are 7px 8px, 4px radius, 0.8125rem 500 with a 16px icon; hover fills On-Teal at 9%, the current section (tracked by IntersectionObserver, `aria-current="location"`) fills 16% and goes bold; focus outline switches to On-Teal. The footer holds the theme toggle and the version in mono. In the report the rail also carries a mini stamp on a sheet tile.

### Certificate Head (signature)
A ruled form sheet: title cell, then a 4-column grid of label-over-value fields (certificate no., operation, target, supervisors; captured and evidence span two columns), every cell bounded by hairlines, and a 300px seal cell on the right holding the stamp over the guilloche tint. The evidence field leads with a seal, alert, file or minus icon describing digest integrity in words.

### Verdict Stamp (signature)
Rectangular, rotated -3.5deg, 3px border plus offset 1px outline in the verdict colour, sheet face, max 260px. Three states: NOT EQUIVALENT in verdict red, EQUIVALENT in pass green, UNVERIFIED in no-verdict grey with dashed border and outline. A subline counts checks and names the failing supervisor. It is `role="img"` with the full verdict in its label.
- **Land:** 650ms with 120ms delay on `--ease`: scales from 1.18 with 1.5px blur, overshoots to 0.97, settles at 1.
- **Re-strike:** the stamp is keyed to a `strike` counter that increments when a replay reaches its last event, so the stamp lands again each time the trace completes.
- **Mini:** 2px border, -2deg, no animation, for the rail.

### Signal Lamp
A drawn signal aspect: 12px SVG with an ink hood ring (r 5.25) and a disc (r 3.4) filled in the result colour, followed by the word (PASS, FAIL, MISSING) in 700 0.6875rem mono. MISSING is a hollow disc. Status is never shown by colour alone.

### Check Column
Checks O1 to O7 as a ruled list: 30px id column, text, then one 76px lamp column per supervisor, separated by hairlines under a label-style header. Failing rows fill verdict red soft; hover fills tint at 70%; the open row fills tint with a 1.5px inset ink outline.

### Graphical Timetable (signature)
A full-width SVG in a 1px ruled, 4px frame on sheet. Stations are dashed horizontal lines with bold names; each station carries an SLM track above and a QPLMS track below. Numbered event columns on a grid; the current column number goes bold ink. Events: START circle (5.5r), STOP diamond, both with a sheet keyline. Paths connect events in order, SLM solid green, QPLMS dashed amber. The restart operation is a dashed ink vertical with a solid ink label. A missed event is a dashed red ring (9r) with a cross and a sheet tag naming the failed checks; an event that only moved position is a smaller hollow grey ring with no tag. Selecting a check dims unrelated paths to 35% and events to 40%, and haloes its events with an 11r ink ring.
- **Replay:** paths and events draw column by column under a 5% ink playhead; on open the report replays once after 500ms.
- **Ring press:** a ring appearing at the playhead scales from 1.8 and fades in over 600ms.
- **Fallback table:** an event table below the chart, gap rows filled verdict red soft.

### Code Pane
Captioned figure (label-style caption over a strong rule), 440px max scroll height, mono 12.5/1.65, 44px line-number gutter. Lines are washed by ledger class (EXACT 6% pass green, CHANGED caution soft, UNSUPPORTED verdict soft); the focused source line gets 22% Focus Blue with a 1px inset outline and bold line number.

### Motion and still mode
Motion is reserved for the evidence: the replay, the ring press and the stamp land. Everything uses one curve, `--ease: cubic-bezier(0.16, 1, 0.3, 1)`, except Studio's linear progress spinner, shimmer and width fill. State transitions are 150ms (buttons) or 200ms (path and event dimming). `prefers-reduced-motion` collapses all animation and transition to 1ms and the report skips the auto-replay; the `#still` URL hash adds a `.still` class that removes all animation and transition outright, for stable screenshots. In both, the stamp is present at rest, never hidden waiting for motion.

## Do's and Don'ts

### Do:
- **Do** set panels as sheet (#fbfcfb) on paper (#f5f7f6), bounded by 1px rules, and head each section with a 2px ink rule.
- **Do** keep green for SLM and amber for QPLMS in every path, label, PID and legend.
- **Do** pair every status colour with a shape and a word: lamp disc plus PASS/FAIL/MISSING, ring plus cross, dashed outline for unverified.
- **Do** set certified values in JetBrains Mono with tabular figures and label them in 0.6875rem tracked uppercase Ink 3.
- **Do** keep the verdict stamp on the page at all times; motion may re-strike it but never hide it.
- **Do** honour `#still` and `prefers-reduced-motion` for every new animation, and use `--ease` for state transitions.
- **Do** define every new colour in both the light and dark token blocks of `theme.css`.

### Don't:
- **Don't** build cards, pills or a red alert banner; the verdict is the stamp and results live in ruled rows.
- **Don't** use radii above 4px or any pill shape.
- **Don't** add shadows to panels other than the certificate head.
- **Don't** use verdict red or pass green for anything that is not a check result, or teal to signal a result.
- **Don't** use colour as the only carrier of status.
- **Don't** use glyph or emoji icons; icons come from the single authored stroke family (24px grid, 1.75 stroke, round joins).
