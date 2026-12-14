import type { Model, Status } from "./types";

export const SIDE_LABEL = { slm: "SLM", plms: "QPLMS" } as const;

export function statusOf(model: Model, side: "slm" | "plms", id: string): Status {
  return (model.verdict?.[side]?.[id] as Status) ?? "MISSING";
}

export function runNumber(model: Model): string {
  return model.run?.run_id ?? "not run";
}

export function created(model: Model): string {
  const raw = model.run?.created;
  if (!raw) return "";
  const d = new Date(raw);
  if (Number.isNaN(d.getTime())) return raw;
  return d.toISOString().replace("T", " ").slice(0, 16) + " UTC";
}

export function shortTarget(uname?: string): string {
  if (!uname) return "no target";
  const m = uname.match(/QNX\s+\S+\s+(\S+).*?(x86_64|aarch64\w*|armv7\w*)/);
  return m ? `QNX ${m[1]} ${m[2]}` : uname.split(" ").slice(0, 3).join(" ");
}

export function plural(n: number, one: string, many = one + "s"): string {
  return `${n} ${n === 1 ? one : many}`;
}

export function failingCount(model: Model, side: "slm" | "plms"): number {
  return Object.values(model.verdict?.[side] ?? {}).filter((s) => s !== "PASS").length;
}

export function lines(text: string): string[] {
  const out = text.replace(/\r\n/g, "\n").split("\n");
  if (out.length > 1 && out[out.length - 1] === "") out.pop();
  return out;
}
