import type { Boot, Example, Model, RunSummary } from "./types";

export function readBoot(): Boot {
  const el = document.getElementById("qshift-boot");
  if (el?.textContent) return JSON.parse(el.textContent) as Boot;
  return { mode: "report" };
}

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
  }
}

export class Api {
  constructor(private token: string) {}

  private async call<T>(method: "GET" | "POST", path: string, body?: unknown): Promise<T> {
    const res = await fetch(path, {
      method,
      headers: {
        "X-QShift-Token": this.token,
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    const text = await res.text();
    let data: any = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch {
      throw new ApiError(`Studio returned an unreadable response (${res.status}).`, res.status);
    }
    if (!res.ok) throw new ApiError(data?.error ?? `Request failed (${res.status}).`, res.status);
    return data as T;
  }

  info() {
    return this.call<{ guest: string; evidence_root: string; stages: string[]; version: string }>("GET", "/api/info");
  }
  examples() {
    return this.call<Example[]>("GET", "/api/examples");
  }
  runs() {
    return this.call<RunSummary[]>("GET", "/api/runs");
  }
  run(id: string) {
    return this.call<Model>("GET", `/api/runs/${encodeURIComponent(id)}`);
  }
  convert(body: { slm: string; plms?: string | null; name?: string; op?: string; target?: string }) {
    return this.call<Model & { mistakes: Mistake[] }>("POST", "/api/convert", body);
  }
  mistake(plms: string, id: string) {
    return this.call<{ plms: string }>("POST", "/api/mistake", { plms, id });
  }
  verify(body: { slm: string; plms: string; name: string; guest: string; op: string; target: string; label: string }) {
    return this.call<{ job: string }>("POST", "/api/verify", body);
  }
  reportUrl(id: string) {
    return `/api/report/${encodeURIComponent(id)}?token=${encodeURIComponent(this.token)}`;
  }
  events(job: string, onEvent: (ev: JobEvent) => void): () => void {
    const src = new EventSource(`/api/jobs/${encodeURIComponent(job)}?token=${encodeURIComponent(this.token)}`);
    src.onmessage = (m) => {
      const ev = JSON.parse(m.data) as JobEvent;
      onEvent(ev);
      if (ev.kind === "result" || ev.kind === "error") src.close();
    };
    src.onerror = () => {
      if (src.readyState === EventSource.CLOSED) return;
    };
    return () => src.close();
  }
}

export interface Mistake {
  id: string;
  title: string;
  why: string;
}

export interface JobEvent {
  seq: number;
  kind: "stage" | "result" | "error";
  at: number;
  stage?: string;
  detail?: string;
  evidence?: string;
  run?: string;
  seconds?: number;
  equivalent?: boolean | null;
  message?: string;
}
