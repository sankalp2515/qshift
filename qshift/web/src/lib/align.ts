// Register the two traces on one axis: an LCS alignment of event signatures
// (kind + component), split at the operation marker, so a missing event shows as a
// gap at a fixed column on one side.

import type { Model, Obligation, Side, TraceEvent } from "./types";

export interface Column {
  index: number;
  phase: "before" | "marker" | "after";
  sig: string;
  kind: "START" | "TERM" | "MARKER";
  component: string | null;
  slm: TraceEvent | null;
  plms: TraceEvent | null;
  gap: Side | null; // side that lacks this event at this position
  blame: string[]; // obligation ids that explain the gap
  moved: boolean; // the other side has the same event elsewhere in this phase: an order difference no check covers
}

const sig = (e: TraceEvent) => (e.kind === "MARKER" ? "MARKER" : `${e.kind}:${e.component}`);

function lcs(a: TraceEvent[], b: TraceEvent[]): [number, number][] {
  const n = a.length;
  const m = b.length;
  const dp: number[][] = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--)
    for (let j = m - 1; j >= 0; j--)
      dp[i][j] = sig(a[i]) === sig(b[j]) ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const pairs: [number, number][] = [];
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (sig(a[i]) === sig(b[j])) {
      pairs.push([i, j]);
      i++;
      j++;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) i++;
    else j++;
  }
  return pairs;
}

function merge(a: TraceEvent[], b: TraceEvent[], phase: Column["phase"]): Omit<Column, "index" | "gap" | "blame" | "moved">[] {
  const pairs = lcs(a, b);
  const out: Omit<Column, "index" | "gap" | "blame" | "moved">[] = [];
  let i = 0;
  let j = 0;
  const push = (x: TraceEvent | null, y: TraceEvent | null) => {
    const e = (x ?? y)!;
    out.push({ phase, sig: sig(e), kind: e.kind, component: e.component, slm: x, plms: y });
  };
  for (const [pi, pj] of [...pairs, [a.length, b.length] as [number, number]]) {
    while (i < pi) push(a[i++], null);
    while (j < pj) push(null, b[j++]);
    if (pi < a.length && pj < b.length) push(a[i++], b[j++]);
  }
  return out;
}

function split(events: TraceEvent[]) {
  const k = events.findIndex((e) => e.kind === "MARKER");
  if (k < 0) return { before: events, marker: null as TraceEvent | null, after: [] as TraceEvent[] };
  return { before: events.slice(0, k), marker: events[k], after: events.slice(k + 1) };
}

export function align(model: Model): Column[] {
  const a = model.traces?.slm?.events ?? [];
  const b = model.traces?.plms?.events ?? [];
  const sa = split(a);
  const sb = split(b);
  const cols: Omit<Column, "index" | "gap" | "blame" | "moved">[] = [...merge(sa.before, sb.before, "before")];
  if (sa.marker || sb.marker) {
    const e = (sa.marker ?? sb.marker)!;
    cols.push({ phase: "marker", sig: "MARKER", kind: "MARKER", component: null, slm: sa.marker, plms: sb.marker });
    void e;
  }
  cols.push(...merge(sa.after, sb.after, "after"));
  const failing = failingBySide(model);
  return cols.map((c, index) => {
    const gap: Side | null = c.kind === "MARKER" ? null : c.slm && !c.plms ? "plms" : !c.slm && c.plms ? "slm" : null;
    const blame = gap ? blameFor(c, gap, model.obligations, failing) : [];
    return { ...c, index, gap, blame, moved: false };
  }).map((c, _i, all) => {
    if (!c.gap || c.blame.length) return c;
    const twin = all.some((o) => o !== c && o.phase === c.phase && o.sig === c.sig && o.gap && o.gap !== c.gap);
    return { ...c, moved: twin };
  });
}

function failingBySide(model: Model): Record<Side, Set<string>> {
  const v = model.verdict;
  const pick = (side: Side) =>
    new Set(Object.entries(v?.[side] ?? {}).filter(([, s]) => s !== "PASS").map(([id]) => id));
  return { slm: pick("slm"), plms: pick("plms") };
}

function blameFor(c: { kind: string; component: string | null; phase: string }, gap: Side, obs: Obligation[], failing: Record<Side, Set<string>>): string[] {
  // A gap on one side, or an extra event on the other, explained by that side's failing obligations.
  const sides: Side[] = [gap, gap === "slm" ? "plms" : "slm"];
  const out: string[] = [];
  for (const side of sides) {
    for (const o of obs) {
      if (!failing[side].has(o.id) || o.subject !== c.component || c.phase !== "after") continue;
      const fits =
        (o.kind === "term_before" && c.kind === "TERM") ||
        ((o.kind === "relaunched" || o.kind === "start_after") && c.kind === "START") ||
        o.kind === "untouched";
      if (fits && !out.includes(o.id)) out.push(o.id);
    }
  }
  return out;
}

/** Map an obligation's evidence line numbers to column indexes on one side. */
export function columnsForLines(cols: Column[], side: Side, lines: number[]): number[] {
  const set = new Set(lines);
  return cols.filter((c) => c[side] && set.has(c[side]!.line)).map((c) => c.index);
}
