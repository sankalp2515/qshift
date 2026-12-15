// Mirrors qshift/model.py (schema 1). The Python side is the source of truth.

export type Side = "slm" | "plms";
export type Status = "PASS" | "FAIL" | "MISSING";
export type LedgerStatus = "EXACT" | "CHANGED" | "UNSUPPORTED";

export interface LedgerRow {
  rule: string;
  status: LedgerStatus;
  component: string | null;
  slm_line: number | null;
  plms_line: number | null;
  slm: string;
  plms: string | null;
  why: string;
  docs: string[];
}

export interface Obligation {
  id: string;
  kind: "started_before" | "term_before" | "relaunched" | "start_after" | "untouched" | string;
  subject: string;
  other: string | null;
  phase: string;
  from_slm_line: number;
  text: string;
}

export interface Detail {
  observed: string;
  events: number[];
}

export interface Verdict {
  slm: Record<string, Status>;
  plms: Record<string, Status>;
  equivalent: boolean | null;
  reasons: string[];
  details?: Partial<Record<Side, Record<string, Detail>>>;
}

export interface TraceEvent {
  line: number;
  kind: "START" | "TERM" | "MARKER";
  op: string | null;
  component: string | null;
  pid: string | null;
  t: number | null;
}

export interface Trace {
  side: Side;
  name: string;
  events: TraceEvent[];
  timed: boolean;
  /** ms from the operation marker to the last START after it; information only */
  recovery_ms?: number | null;
  liveness: Record<string, { pid: string; alive: boolean }>;
  files: Record<string, string>;
  truncated: string[];
}

export interface Run {
  run_id?: string;
  created?: string;
  synthetic?: boolean;
  replay?: boolean;
  operation?: { op: string; target: string };
  guest?: { uname?: string; sdp?: string | null; tools?: Record<string, string> };
  host?: { sdp_path?: string; qconfig?: string; packages?: Record<string, string> };
  files?: Record<string, string>;
}

export interface Integrity {
  recorded: boolean;
  ok: boolean | null;
  checked: number;
  mismatched: string[];
  missing: string[];
}

export interface Headline {
  state: "equivalent" | "not_equivalent" | "unverified";
  title: string;
  sentence: string;
  failing: { id: string; side: Side }[];
}

export interface Model {
  schema: number;
  mode: "report" | "studio";
  version: string;
  generated: string;
  source: { name: string; slm: string; plms: string; plms_generated: string; plms_edited: boolean };
  components: string[];
  ledger: LedgerRow[];
  counts: Record<LedgerStatus, number>;
  lint: { text: string; slm_line: number }[];
  operation: { op: string; target: string };
  obligations: Obligation[];
  verdict: Verdict | null;
  headline: Headline;
  run: Run | null;
  traces: Partial<Record<Side, Trace | null>> | null;
  integrity: Integrity | null;
  evidence: string | null;
  /** Present when an AI agent proposed the QPLMS config through `qshift mcp`. */
  provenance?: { author: string; via: string; client?: string; rationale?: string; submitted?: string } | null;
}

export interface RunSummary {
  id: string;
  path: string;
  created: string | null;
  source: string | null;
  label: string | null;
  equivalent: boolean | null;
  synthetic: boolean;
  failing: string[];
}

export interface Example {
  id: string;
  name: string;
  description: string;
  slm: string;
  mutation: string | null;
}

export interface Boot {
  mode: "report" | "studio";
  token?: string;
  guest?: string;
  model?: Model;
  links?: { label: string; href: string; current?: boolean; note?: string }[];
}
