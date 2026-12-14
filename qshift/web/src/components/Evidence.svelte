<script lang="ts">
  import type { Model, Side } from "../lib/types";
  import Icon from "./Icon.svelte";

  let { model }: { model: Model } = $props();
  const SIDES: Side[] = ["slm", "plms"];
  const LABEL = { slm: "SLM", plms: "QPLMS" } as const;
  const DESC: Record<string, string> = {
    "events.tsv": "probe events, one per line",
    "liveness.txt": "which pid was alive at the end",
    "before.txt": "supervisor listing before the operation",
    "after.txt": "supervisor listing after the operation",
    "ctl.log": "slmctl / plmsctrl output",
    "slog2.txt": "system log (slog2info)",
    "config.xml": "SLM config as run",
    "config.cfg": "QPLMS config as run",
  };

  let side = $state<Side>("slm");
  const trace = $derived(model.traces?.[side] ?? null);
  const ORDER = ["events.tsv", "liveness.txt", "before.txt", "after.txt", "ctl.log", "config.xml", "config.cfg", "slog2.txt"];
  const names = $derived(trace ? Object.keys(trace.files).sort((a, b) => (ORDER.indexOf(a) + 99 * +(ORDER.indexOf(a) < 0)) - (ORDER.indexOf(b) + 99 * +(ORDER.indexOf(b) < 0))) : []);
  let file = $state("events.tsv");
  $effect(() => {
    if (names.length && !names.includes(file)) file = names[0];
  });
  const body = $derived(trace?.files[file] ?? "");
  const digest = (s: Side, n: string) => model.run?.files?.[`${s}/${n}`] ?? null;
  const integ = model.integrity;
  const run = model.run;
  const host = run?.host;
  let copied = $state(false);
  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
      setTimeout(() => (copied = false), 1400);
    } catch {
      copied = false;
    }
  }
</script>

<div class="evidence">
  <dl class="prov">
    <div><dt class="field-label">Target</dt><dd class="mono">{run?.guest?.uname ?? "none"}</dd></div>
    <div><dt class="field-label">Tools on target</dt><dd class="mono">{Object.entries(run?.guest?.tools ?? {}).map(([k, v]) => `${k} ${v}`).join(" · ") || "none"}</dd></div>
    {#if host}
      <div><dt class="field-label">Host SDP</dt><dd class="mono">{host.sdp_path ?? ""}{host.qconfig ? ` (qconfig ${host.qconfig})` : ""}</dd></div>
      {#if host.packages}<div><dt class="field-label">Packages</dt><dd class="mono">{Object.entries(host.packages).map(([k, v]) => `${k} ${v}`).join(" · ")}</dd></div>{/if}
    {/if}
    <div><dt class="field-label">Bundle</dt><dd class="mono">{model.evidence ?? "none"}</dd></div>
    <div>
      <dt class="field-label">Integrity</dt>
      <dd class="integ" class:ok={integ?.ok} class:bad={integ?.recorded && !integ.ok}>
        {#if !integ || !run}No evidence bundle.
        {:else if !integ.recorded}Digests were not recorded when this bundle was captured. The raw files are shown as captured.
        {:else if integ.ok}<Icon name="seal" size={14} />All {integ.checked} captured files match the SHA-256 digests recorded at capture time.
        {:else}<Icon name="alert" size={14} />Changed since capture: {[...integ.mismatched, ...integ.missing].join(", ")}.
        {/if}
      </dd>
    </div>
  </dl>

  {#if model.traces}
    <div class="viewer">
      <div class="tabs" role="tablist" aria-label="Supervisor">
        {#each SIDES as s}
          <button role="tab" aria-selected={side === s} class="tab {s}" onclick={() => (side = s)}>{LABEL[s]}</button>
        {/each}
      </div>
      <div class="files" role="tablist" aria-label="Captured file">
        {#each names as n}
          <button role="tab" aria-selected={file === n} class="file" onclick={() => (file = n)}>
            <span class="mono">{n}</span><span class="d">{DESC[n] ?? ""}</span>
          </button>
        {/each}
      </div>
      <div class="content" role="tabpanel">
        <div class="meta">
          <span class="mono">{side}/{file}</span>
          {#if digest(side, file)}<span class="sha mono" title="SHA-256">sha256 {digest(side, file)?.slice(0, 16)}…</span>{/if}
          {#if trace?.truncated.includes(file)}<span class="trunc">last 60 kB shown</span>{/if}
          <button class="btn quiet no-print" onclick={() => copy(body)}><Icon name="copy" />{copied ? "Copied" : "Copy"}</button>
        </div>
        <!-- svelte-ignore a11y_no_noninteractive_tabindex (scrollable region must be keyboard reachable) -->
        <pre tabindex="0">{body || "(empty file)"}</pre>
      </div>
    </div>
  {/if}
</div>

<style>
  .evidence {
    display: grid;
    gap: var(--s4);
  }
  .prov {
    margin: 0;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
  }
  .prov > div {
    padding: 10px 14px;
    border-bottom: 1px solid var(--rule);
    display: grid;
    gap: 3px;
    min-width: 0;
  }
  .prov > div:nth-child(odd) {
    border-right: 1px solid var(--rule);
  }
  dd {
    margin: 0;
    font-size: var(--t-sm);
    overflow-wrap: anywhere;
  }
  .integ {
    display: flex;
    gap: 6px;
    align-items: flex-start;
  }
  .integ.ok {
    color: var(--pass);
    font-weight: 600;
  }
  .integ.bad {
    color: var(--fail);
    font-weight: 600;
  }
  .integ :global(svg) {
    margin-top: 2px;
    flex: none;
  }
  .viewer {
    display: grid;
    grid-template-columns: 240px minmax(0, 1fr);
    grid-template-rows: auto 1fr;
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
  }
  .tabs {
    grid-column: 1 / -1;
    display: flex;
    border-bottom: 1px solid var(--rule-strong);
  }
  .tab {
    border: 0;
    background: transparent;
    padding: 9px 16px;
    font-weight: 700;
    font-size: var(--t-sm);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    margin-bottom: -1px;
  }
  .tab[aria-selected="true"].slm {
    border-bottom-color: var(--slm);
    color: var(--slm);
  }
  .tab[aria-selected="true"].plms {
    border-bottom-color: var(--plms);
    color: var(--plms);
  }
  .files {
    display: grid;
    align-content: start;
    border-right: 1px solid var(--rule);
  }
  .file {
    display: grid;
    gap: 1px;
    text-align: left;
    border: 0;
    border-bottom: 1px solid var(--rule);
    background: transparent;
    padding: 8px 12px;
    cursor: pointer;
    font-size: var(--t-sm);
  }
  .file:hover {
    background: var(--tint);
  }
  .file[aria-selected="true"] {
    background: var(--tint);
    font-weight: 700;
  }
  .d {
    font-size: 0.75rem;
    color: var(--ink-3);
    font-weight: 400;
  }
  .content {
    min-width: 0;
    display: grid;
    grid-template-rows: auto 1fr;
  }
  .meta {
    display: flex;
    flex-wrap: wrap;
    gap: var(--s3);
    align-items: center;
    padding: 6px 12px;
    border-bottom: 1px solid var(--rule);
    font-size: 0.75rem;
    color: var(--ink-3);
  }
  .meta .btn {
    margin-left: auto;
    min-height: 26px;
  }
  .trunc {
    color: var(--warn);
  }
  pre {
    margin: 0;
    padding: 12px;
    overflow: auto;
    max-height: 380px;
    font-size: 12px;
    line-height: 1.6;
    white-space: pre;
  }
  @media (max-width: 760px) {
    .prov,
    .viewer {
      grid-template-columns: 1fr;
    }
    .prov > div:nth-child(odd) {
      border-right: 0;
    }
    .files {
      border-right: 0;
      border-bottom: 1px solid var(--rule);
    }
  }
</style>
