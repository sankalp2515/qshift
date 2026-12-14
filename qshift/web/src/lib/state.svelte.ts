// Shared view state for one report: which check is selected, the replay position,
// and which ledger row is highlighted. One instance per rendered model.

import { align, columnsForLines, type Column } from "./align";
import type { Model, Side } from "./types";

export class ReportState {
  model: Model;
  columns: Column[];
  selected = $state<string | null>(null);
  step = $state(0);
  playing = $state(false);
  ledgerRow = $state<number | null>(null);
  xMode = $state<"order" | "time">("order");
  strike = $state(0); // bumps when a replay reaches the last event: the stamp lands again
  private timer: ReturnType<typeof setInterval> | null = null;

  constructor(model: Model) {
    this.model = model;
    this.columns = align(model);
    this.step = this.columns.length; // full trace visible by default; nothing preselected
  }

  get total() {
    return this.columns.length;
  }

  get timed() {
    return Boolean(this.model.traces?.slm?.timed && this.model.traces?.plms?.timed);
  }

  highlighted(side: Side): Set<number> {
    if (!this.selected) return new Set();
    const lines = this.model.verdict?.details?.[side]?.[this.selected]?.events ?? [];
    return new Set(columnsForLines(this.columns, side, lines));
  }

  select(id: string | null) {
    this.selected = this.selected === id ? null : id;
  }

  go(n: number) {
    this.stop();
    this.step = Math.max(0, Math.min(this.total, n));
  }

  play(reduced: boolean) {
    if (this.playing) return this.stop();
    if (this.step >= this.total) this.step = 0;
    if (reduced) {
      this.step = this.total;
      return;
    }
    this.playing = true;
    this.timer = setInterval(() => {
      if (this.step >= this.total) return this.stop();
      this.step += 1;
      if (this.step >= this.total) {
        this.strike += 1;
        this.stop();
      }
    }, 520);
  }

  stop() {
    this.playing = false;
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }
}

export function prefersReducedMotion(): boolean {
  return typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
}
