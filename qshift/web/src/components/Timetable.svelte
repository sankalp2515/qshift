<script lang="ts">
  import type { ReportState } from "../lib/state.svelte";
  import { prefersReducedMotion } from "../lib/state.svelte";
  import type { Column } from "../lib/align";
  import type { Side, TraceEvent } from "../lib/types";
  import Icon from "./Icon.svelte";

  let { rs }: { rs: ReportState } = $props();

  const m = rs.model;
  const comps = m.components;
  const cols = rs.columns;
  const SIDES: Side[] = ["slm", "plms"];
  const LABEL = { slm: "SLM", plms: "QPLMS" } as const;

  // geometry
  const left = 150;
  const top = 46;
  const stationGap = 84;
  const track = 9;
  const colW = 64;
  const right = 28;
  const width = left + Math.max(cols.length, 6) * colW + right;
  const height = top + comps.length * stationGap + 8;
  const y0 = (c: string) => top + 30 + comps.indexOf(c) * stationGap;
  const ty = (c: string, side: Side) => y0(c) + (side === "slm" ? -track : track);

  const markerIdx = cols.findIndex((c) => c.kind === "MARKER");
  // events are numbered 1..n; the operation marker column has no number
  const evNo = (() => {
    let n = 0;
    return cols.map((c) => (c.kind === "MARKER" ? 0 : ++n));
  })();
  const nEvents = evNo.reduce((a, b) => Math.max(a, b), 0);
  const markerT: Record<Side, number | null> = {
    slm: cols[markerIdx]?.slm?.t ?? null,
    plms: cols[markerIdx]?.plms?.t ?? null,
  };
  // time mode: x relative to each side's own operation marker, on one shared scale
  const span = (() => {
    let lo = 0;
    let hi = 1;
    for (const c of cols)
      for (const s of SIDES) {
        const e = c[s];
        const mt = markerT[s];
        if (e?.t != null && mt != null) {
          lo = Math.min(lo, e.t - mt);
          hi = Math.max(hi, e.t - mt);
        }
      }
    return { lo, hi };
  })();

  function xOf(col: Column, side: Side): number {
    const e = col[side];
    if (rs.xMode === "time" && rs.timed && e?.t != null && markerT[side] != null) {
      const f = (e.t - markerT[side]! - span.lo) / (span.hi - span.lo || 1);
      return left + colW / 2 + f * (cols.length - 1) * colW;
    }
    return left + colW / 2 + col.index * colW;
  }
  const colX = (i: number) => left + colW / 2 + i * colW;

  // lifelines: each pid alive from its START column until its TERM column (or the end)
  interface Life {
    comp: string;
    pid: string;
    from: number;
    to: number;
    open: boolean;
  }
  function lives(side: Side): Life[] {
    const out: Life[] = [];
    const openBy = new Map<string, Life>();
    for (const c of cols) {
      const e = c[side];
      if (!e || e.kind === "MARKER" || !e.component) continue;
      if (e.kind === "START") {
        const l: Life = { comp: e.component, pid: e.pid ?? "", from: c.index, to: cols.length - 1, open: true };
        openBy.set(e.component, l);
        out.push(l);
      } else if (e.kind === "TERM") {
        const l = openBy.get(e.component);
        if (l && l.pid === e.pid) {
          l.to = c.index;
          l.open = false;
          openBy.delete(e.component);
        }
      }
    }
    return out;
  }
  const lifeBy = { slm: lives("slm"), plms: lives("plms") };

  function path(side: Side): { x: number; y: number; i: number }[] {
    return cols
      .filter((c) => c[side] && c[side]!.kind !== "MARKER" && c[side]!.component)
      .map((c) => ({ x: xOf(c, side), y: ty(c[side]!.component!, side), i: c.index }));
  }

  const reduced = prefersReducedMotion();
  const shown = (i: number) => i < rs.step;
  const hi = $derived({ slm: rs.highlighted("slm"), plms: rs.highlighted("plms") });
  const anySel = $derived(rs.selected !== null && (hi.slm.size > 0 || hi.plms.size > 0));

  function eventTitle(side: Side, e: TraceEvent): string {
    return `${LABEL[side]} line ${e.line}: ${e.kind} ${e.component ?? ""} pid ${e.pid ?? ""}${e.t != null ? ` at ${e.t.toFixed(1)} ms` : ""}`;
  }

  function onKey(ev: KeyboardEvent) {
    if (ev.key === "ArrowRight") rs.go(rs.step + 1);
    else if (ev.key === "ArrowLeft") rs.go(rs.step - 1);
    else if (ev.key === "Home") rs.go(0);
    else if (ev.key === "End") rs.go(rs.total);
    else if (ev.key === " " || ev.key === "k") rs.play(reduced);
    else return;
    ev.preventDefault();
  }

  const current = $derived(rs.step > 0 ? cols[rs.step - 1] : null);
  function describe(c: Column | null): string {
    if (!c) return "Before the first event";
    if (c.kind === "MARKER") return `${m.operation.op}(${m.operation.target}) issued to both supervisors`;
    const who = c.slm && c.plms ? "both" : c.slm ? "SLM only" : "QPLMS only";
    const extra = c.blame.length
      ? ` · missing under ${c.gap === "plms" ? "QPLMS" : "SLM"}: ${c.blame.join(", ")}`
      : c.moved
        ? " · the other supervisor did this at a different position"
        : "";
    return `${c.kind} ${c.component} (${who})${extra}`;
  }
  let showTable = $state(false);
</script>

<div class="timetable">
  <div class="bar no-print" role="toolbar" aria-label="Replay">
    <div class="controls">
      <button class="btn quiet" onclick={() => rs.go(0)} aria-label="Go to start"><Icon name="first" /></button>
      <button class="btn quiet" onclick={() => rs.go(rs.step - 1)} aria-label="Previous event"><Icon name="prev" /></button>
      <button class="btn primary play" onclick={() => rs.play(reduced)} aria-pressed={rs.playing}>
        <Icon name={rs.playing ? "pause" : "play"} />{rs.playing ? "Pause" : rs.step >= rs.total ? "Replay" : "Play"}
      </button>
      <button class="btn quiet" onclick={() => rs.go(rs.step + 1)} aria-label="Next event"><Icon name="next" /></button>
      <button class="btn quiet" onclick={() => rs.go(rs.total)} aria-label="Go to end"><Icon name="last" /></button>
    </div>
    <p class="now" aria-live="polite">
      <span class="mono">{current && current.kind !== "MARKER" ? `event ${evNo[current.index]} of ${nEvents}` : current ? "operation" : `0 of ${nEvents}`}</span>
      <span class="desc" title={describe(current)}>{describe(current)}</span>
    </p>
    {#if rs.timed}
      <div class="seg" role="group" aria-label="Horizontal axis">
        <button class:on={rs.xMode === "order"} aria-pressed={rs.xMode === "order"} onclick={() => (rs.xMode = "order")}>Event order</button>
        <button class:on={rs.xMode === "time"} aria-pressed={rs.xMode === "time"} onclick={() => (rs.xMode = "time")}>Time</button>
      </div>
    {/if}
  </div>

  <!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions (focusable, keyboard-operable chart) -->
  <div class="scroll" tabindex="0" role="group" aria-label="Recovery timetable. Arrow keys step through events, space plays." onkeydown={onKey}>
    <svg viewBox="0 0 {width} {height}" class="chart" style="min-width: {Math.min(width, 640)}px" role="img" aria-labelledby="tt-title tt-desc">
      <title id="tt-title">Recovery timetable: SLM and QPLMS on one axis</title>
      <desc id="tt-desc">{m.headline.sentence}</desc>
      <defs>
        <pattern id="after" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" class="hatch" />
        </pattern>
      </defs>

      <!-- after-operation band -->
      {#if markerIdx >= 0}
        <rect x={colX(markerIdx)} y={top} width={width - right - colX(markerIdx)} height={height - top - 8} fill="url(#after)" class="band" />
      {/if}

      <!-- column grid and numbers -->
      {#each cols as c (c.index)}
        <line x1={colX(c.index)} x2={colX(c.index)} y1={top} y2={height - 8} class="grid" class:cur={rs.step - 1 === c.index} />
        <text x={colX(c.index)} y={top - 10} class="colno" class:cur={rs.step - 1 === c.index}>{c.kind === "MARKER" ? "" : evNo[c.index]}</text>
      {/each}

      <!-- stations -->
      {#each comps as comp}
        <line x1={left - 10} x2={width - right} y1={y0(comp)} y2={y0(comp)} class="station" />
        <text x={left - 54} y={y0(comp) + 4} class="stname">{comp}</text>
        <text x={left - 18} y={ty(comp, "slm") + 3} class="trk slm">SLM</text>
        <text x={left - 18} y={ty(comp, "plms") + 3} class="trk plms">QPLMS</text>
      {/each}

      <!-- lifelines (process alive) -->
      {#each SIDES as side}
        {#each lifeBy[side] as l}
          {@const x1 = colX(l.from)}
          {@const x2 = l.open ? width - right - 4 : colX(l.to)}
          {@const vis = Math.min(rs.step - 1, l.to)}
          {#if rs.step - 1 >= l.from}
            <line
              x1={x1}
              x2={l.open && rs.step >= rs.total ? x2 : Math.max(x1, colX(vis))}
              y1={ty(l.comp, side)}
              y2={ty(l.comp, side)}
              class="life {side}"
            />
            {#if (!l.open || rs.step >= rs.total) && x2 - x1 > 110}
              <!-- the pid sits mid-lifeline, away from the event columns where the routes cross -->
              <text x={(x1 + x2) / 2} y={ty(l.comp, side) + (side === "slm" ? -6 : 14)} text-anchor="middle" class="pid {side}">{l.pid}</text>
            {/if}
          {/if}
        {/each}
      {/each}

      <!-- operation marker -->
      {#if markerIdx >= 0 && shown(markerIdx)}
        <line x1={colX(markerIdx)} x2={colX(markerIdx)} y1={top - 2} y2={height - 8} class="marker" />
        <g transform="translate({colX(markerIdx)},{top - 24})">
          <rect x="-58" y="-12" width="116" height="20" rx="2" class="markerbox" />
          <text y="2" class="markertext">{m.operation.op}({m.operation.target})</text>
        </g>
      {/if}

      <!-- sequence paths -->
      {#each SIDES as side}
        {@const pts = path(side).filter((p) => shown(p.i))}
        {#if pts.length > 1}
          <polyline points={pts.map((p) => `${p.x},${p.y}`).join(" ")} class="route {side}" class:dim={anySel} />
        {/if}
      {/each}

      <!-- events -->
      {#each cols as c (c.index)}
        {#if c.kind !== "MARKER" && c.component}
          {#each SIDES as side}
            {@const e = c[side]}
            {#if e && shown(c.index)}
              {@const x = xOf(c, side)}
              {@const y = ty(c.component, side)}
              <g class="ev {side}" class:hl={hi[side].has(c.index)} class:fade={anySel && !hi[side].has(c.index)}>
                <title>{eventTitle(side, e)}</title>
                {#if hi[side].has(c.index)}<circle cx={x} cy={y} r="11" class="halo" />{/if}
                {#if e.kind === "START"}
                  <circle cx={x} cy={y} r="5.5" class="start" />
                {:else}
                  <rect x={x - 5} y={y - 5} width="10" height="10" class="term" transform="rotate(45 {x} {y})" />
                {/if}
              </g>
            {/if}
          {/each}
          {#if c.gap && shown(c.index)}
            {@const x = colX(c.index)}
            {@const y = ty(c.component, c.gap)}
            <g class="gap" class:moved={!c.blame.length} class:pulse={rs.playing && rs.step - 1 === c.index}>
              <title>{c.blame.length ? `${c.gap === "plms" ? "QPLMS" : "SLM"} made no ${c.kind} for ${c.component} here (${c.blame.join(", ")})` : `${c.gap === "plms" ? "QPLMS" : "SLM"} made this ${c.kind} for ${c.component} at a different position. No check depends on this order.`}</title>
              <circle cx={x} cy={y} r={c.blame.length ? 9 : 6} class="ring" />
              {#if c.blame.length}
                <line x1={x - 4} y1={y - 4} x2={x + 4} y2={y + 4} class="ringx" />
                <line x1={x + 4} y1={y - 4} x2={x - 4} y2={y + 4} class="ringx" />
              {/if}
              {#if c.blame.length}
                <g transform="translate({x},{y + (c.gap === "plms" ? 26 : -22)})">
                  <rect x={-(c.blame.join(" ").length * 3.6 + 30)} y="-10" width={c.blame.join(" ").length * 7.2 + 60} height="17" rx="2" class="gaptag" />
                  <text y="2" class="gaptext">{c.blame.join(" ")} no {c.kind}</text>
                </g>
              {/if}
            </g>
          {/if}
        {/if}
      {/each}

      <!-- playhead -->
      {#if rs.step > 0 && rs.step < rs.total}
        <rect x={colX(rs.step - 1) - colW / 2} y={top} width={colW} height={height - top - 8} class="playhead" />
      {/if}
    </svg>
  </div>

  {#if rs.timed}
    {@const rec = { slm: m.traces?.slm?.recovery_ms ?? null, plms: m.traces?.plms?.recovery_ms ?? null }}
    <p class="timing">
      <span class="k">Last START after {m.operation.op}({m.operation.target})</span>
      {#each SIDES as s}
        <span class="v {s}"><span class="mono">{LABEL[s]}</span> {rec[s] != null ? `${rec[s]!.toFixed(1)} ms` : "no START after the operation"}</span>
      {/each}
      <span class="note">QNX monotonic clock on the capture target. Information only: the verdict rests on order, PIDs and liveness.</span>
    </p>
  {/if}

  <div class="foot">
    <ul class="legend" aria-label="Legend">
      <li><svg width="28" height="10" aria-hidden="true"><line x1="0" x2="28" y1="5" y2="5" class="route slm" /></svg>SLM path (original)</li>
      <li><svg width="28" height="10" aria-hidden="true"><line x1="0" x2="28" y1="5" y2="5" class="route plms" /></svg>QPLMS path (migrated)</li>
      <li><svg width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4.5" class="start legend-dot" /></svg>START</li>
      <li><svg width="12" height="12" aria-hidden="true"><rect x="2" y="2" width="8" height="8" transform="rotate(45 6 6)" class="term legend-dot" /></svg>TERM</li>
      <li><svg width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" class="ring" /></svg>Event one supervisor did not make (failed check)</li>
      {#if cols.some((c) => c.moved)}<li class="moved"><svg width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="5" class="ring" /></svg>Same event, different order (no check depends on it)</li>{/if}
      <li><svg width="28" height="10" aria-hidden="true"><line x1="0" x2="28" y1="5" y2="5" class="life slm" /></svg>Process alive (pid)</li>
    </ul>
    <button class="btn quiet no-print" aria-expanded={showTable} onclick={() => (showTable = !showTable)}>
      <Icon name="list" />{showTable ? "Hide" : "Show"} the trace as a table
    </button>
  </div>

  {#if showTable}
    <div class="tablewrap">
      <table>
        <caption class="visually-hidden">Both traces, aligned event by event</caption>
        <thead>
          <tr><th scope="col">#</th><th scope="col">Event</th><th scope="col">SLM (events.tsv line, pid)</th><th scope="col">QPLMS (events.tsv line, pid)</th><th scope="col">Explained by</th></tr>
        </thead>
        <tbody>
          {#each cols as c}
            <tr class:gaprow={c.gap}>
              <td class="mono">{c.kind === "MARKER" ? "" : evNo[c.index]}</td>
              <td>{c.kind === "MARKER" ? `${m.operation.op}(${m.operation.target})` : `${c.kind} ${c.component}`}</td>
              <td class="mono">{c.slm ? `line ${c.slm.line}${c.slm.pid ? ` · ${c.slm.pid}` : ""}` : "missing"}</td>
              <td class="mono">{c.plms ? `line ${c.plms.line}${c.plms.pid ? ` · ${c.plms.pid}` : ""}` : "missing"}</td>
              <td>{c.blame.length ? c.blame.join(", ") : c.moved ? "order only" : ""}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</div>

<style>
  .timetable {
    display: grid;
    gap: var(--s3);
    min-width: 0;
  }
  .bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: var(--s3) var(--s4);
  }
  .controls {
    display: flex;
    align-items: center;
    gap: 2px;
  }
  .play {
    min-width: 92px;
    justify-content: center;
  }
  .timing {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: var(--s1) var(--s4);
    margin: 0;
    font-size: var(--t-sm);
    color: var(--ink-2);
  }
  .timing .k {
    color: var(--ink);
    font-weight: 600;
  }
  .timing .v .mono {
    font-weight: 600;
    color: var(--ink);
  }
  .timing .note {
    flex-basis: 100%;
  }
  .now {
    display: flex;
    gap: var(--s2);
    align-items: baseline;
    color: var(--ink-2);
    font-size: var(--t-sm);
    flex: 1 1 280px;
    min-width: 0;
  }
  .now .desc {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .now .mono {
    color: var(--ink);
    font-weight: 600;
    white-space: nowrap;
  }
  .seg {
    display: inline-flex;
    border: 1px solid var(--rule-strong);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .seg button {
    border: 0;
    background: var(--sheet);
    padding: 5px 10px;
    font-size: var(--t-xs);
    font-weight: 600;
    cursor: pointer;
  }
  .seg button + button {
    border-left: 1px solid var(--rule-strong);
  }
  .seg button.on {
    background: var(--teal);
    color: var(--on-teal);
  }
  .scroll {
    overflow-x: auto;
    border: 1px solid var(--rule);
    background: var(--sheet);
    border-radius: var(--radius);
  }
  .chart {
    display: block;
    width: 100%;
    height: auto;
    font-family: var(--font-ui);
  }
  .hatch {
    stroke: var(--grid);
    stroke-width: 2;
  }
  .band {
    opacity: 0.9;
  }
  .grid {
    stroke: var(--grid);
    stroke-width: 1;
  }
  .grid.cur {
    stroke: var(--rule-strong);
  }
  .colno {
    font: 500 11px var(--font-data);
    fill: var(--ink-3);
    text-anchor: middle;
  }
  .colno.cur {
    fill: var(--ink);
    font-weight: 700;
  }
  .station {
    stroke: var(--rule);
    stroke-width: 1;
    stroke-dasharray: 2 3;
  }
  .stname {
    font-size: 14px;
    font-weight: 700;
    fill: var(--ink);
    text-anchor: end;
    dominant-baseline: auto;
  }
  .trk {
    font: 600 8.5px var(--font-data);
    text-anchor: end;
    letter-spacing: 0.04em;
  }
  .trk.slm {
    fill: var(--slm);
  }
  .trk.plms {
    fill: var(--plms);
  }
  .life {
    stroke-width: 5;
    stroke-linecap: round;
  }
  .life.slm {
    stroke: color-mix(in srgb, var(--slm) 30%, transparent);
  }
  .life.plms {
    stroke: color-mix(in srgb, var(--plms) 30%, transparent);
  }
  .pid {
    font: 500 10px var(--font-data);
    paint-order: stroke;
    stroke: var(--sheet);
    stroke-width: 5px;
    stroke-linejoin: round;
  }
  .pid.slm {
    fill: var(--slm);
  }
  .pid.plms {
    fill: var(--plms);
  }
  .marker {
    stroke: var(--ink);
    stroke-width: 1.5;
    stroke-dasharray: 5 4;
  }
  .markerbox {
    fill: var(--ink);
  }
  .markertext {
    fill: var(--paper);
    font: 600 11px var(--font-data);
    text-anchor: middle;
  }
  .route {
    fill: none;
    stroke-width: 2.25;
    stroke-linejoin: round;
    stroke-linecap: round;
    transition: opacity 200ms var(--ease);
  }
  .route.slm {
    stroke: var(--slm);
  }
  .route.plms {
    stroke: var(--plms);
    stroke-dasharray: 7 4;
  }
  .route.dim {
    opacity: 0.35;
  }
  .ev {
    transition: opacity 200ms var(--ease);
  }
  .ev.fade {
    opacity: 0.4;
  }
  .start {
    stroke: var(--sheet);
    stroke-width: 2;
  }
  .ev.slm .start,
  .ev.slm .term,
  .legend-dot {
    fill: var(--slm);
  }
  .ev.plms .start,
  .ev.plms .term {
    fill: var(--plms);
  }
  .term {
    stroke: var(--sheet);
    stroke-width: 1.5;
  }
  .legend-dot {
    fill: var(--ink-2);
    stroke: none;
  }
  .halo {
    fill: none;
    stroke: var(--ink);
    stroke-width: 1.5;
  }
  .ring {
    fill: var(--fail-soft);
    stroke: var(--fail);
    stroke-width: 1.75;
    stroke-dasharray: 3 2.5;
  }
  .gap.moved .ring {
    fill: none;
    stroke: var(--ink-3);
    stroke-dasharray: 2 2;
  }
  .ringx {
    stroke: var(--fail);
    stroke-width: 1.75;
    stroke-linecap: round;
  }
  .gap.pulse .ring {
    animation: press 240ms var(--ease-out) both;
    transform-box: fill-box;
    transform-origin: center;
  }
  @keyframes press {
    from {
      transform: scale(1.15);
      opacity: 0;
    }
    to {
      transform: scale(1);
      opacity: 1;
    }
  }
  .gaptag {
    fill: var(--sheet);
    stroke: var(--fail);
    stroke-width: 1;
  }
  .gaptext {
    fill: var(--fail);
    font: 700 11px var(--font-ui);
    text-anchor: middle;
  }
  .playhead {
    fill: var(--ink);
    opacity: 0.05;
  }
  .foot {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: var(--s3);
    align-items: center;
  }
  .legend {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: var(--s2) var(--s4);
    font-size: var(--t-xs);
    color: var(--ink-2);
  }
  .legend li.moved .ring {
    fill: none;
    stroke: var(--ink-3);
    stroke-dasharray: 2 2;
  }
  .legend li {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .tablewrap {
    overflow-x: auto;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--t-sm);
  }
  th {
    text-align: left;
    font-size: var(--t-xs);
    color: var(--ink-3);
    font-weight: 600;
    border-bottom: 1px solid var(--rule-strong);
    padding: 6px 8px;
  }
  td {
    padding: 5px 8px;
    border-bottom: 1px solid var(--rule);
  }
  tr.gaprow td {
    background: var(--fail-soft);
  }
</style>
