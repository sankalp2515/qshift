<script lang="ts">
  import type { ReportState } from "../lib/state.svelte";
  import type { LedgerStatus } from "../lib/types";
  import CodePane from "./CodePane.svelte";
  import Icon from "./Icon.svelte";

  let { rs, focusSlm = $bindable(null) }: { rs: ReportState; focusSlm?: number | null } = $props();
  const m = rs.model;
  const STATUSES: LedgerStatus[] = ["EXACT", "CHANGED", "UNSUPPORTED"];
  let filter = $state<Set<LedgerStatus>>(new Set(STATUSES));

  const rows = $derived(m.ledger.map((r, i) => ({ ...r, i })).filter((r) => filter.has(r.status)));
  const sel = $derived(rs.ledgerRow != null ? m.ledger[rs.ledgerRow] : null);

  const slmMarks = $derived(new Map(m.ledger.filter((r) => r.slm_line).map((r) => [r.slm_line!, r.status])));
  const plmsMarks = $derived(new Map(m.ledger.filter((r) => r.plms_line).map((r) => [r.plms_line!, r.status])));
  const slmFocus = $derived(sel?.slm_line ?? focusSlm);
  const plmsFocus = $derived(sel?.plms_line ?? null);

  function toggle(s: LedgerStatus) {
    const next = new Set(filter);
    if (next.has(s) && next.size > 1) next.delete(s);
    else next.add(s);
    filter = next;
  }
  function pick(i: number) {
    focusSlm = null;
    rs.ledgerRow = rs.ledgerRow === i ? null : i;
  }
</script>

<div class="ledger">
  <div class="filters" role="group" aria-label="Filter mappings by status">
    {#each STATUSES as s}
      <button class="chip {s}" aria-pressed={filter.has(s)} onclick={() => toggle(s)}>
        <span class="mono">{m.counts[s]}</span> {s.toLowerCase()}
      </button>
    {/each}
    <p class="hint">Select a mapping to see both lines. {#if m.source.plms_edited}The QPLMS config was edited by hand; line numbers refer to the generated config.{/if}</p>
  </div>

  {#if m.lint.length}
    <ul class="lint">
      {#each m.lint as w}
        <li><Icon name="alert" size={14} /><span>{w.text} <span class="mono muted">SLM line {w.slm_line}</span></span></li>
      {/each}
    </ul>
  {/if}

  <div class="grid">
    <CodePane id="slm-src" label="SLM source · {m.source.name}" lang="xml" text={m.source.slm} marks={slmMarks} focus={slmFocus} />

    <div class="rows" role="listbox" aria-label="Mappings">
      {#each rows as r (r.i)}
        <button role="option" aria-selected={rs.ledgerRow === r.i} class="row {r.status}" class:on={rs.ledgerRow === r.i} onclick={() => pick(r.i)}>
          <span class="st">{r.status}</span>
          <span class="where mono">{r.component ?? "system"} · {r.slm_line ?? "-"} → {r.plms_line ?? "-"}</span>
          <span class="why">{r.why}</span>
          {#if rs.ledgerRow === r.i && r.docs.length}
            <span class="docs">
              {#each r.docs as d, k}<a href={d} target="_blank" rel="noopener noreferrer">QNX doc {k + 1}<Icon name="external" size={11} /></a>{/each}
            </span>
          {/if}
        </button>
      {/each}
    </div>

    <CodePane id="plms-src" label={m.source.plms_edited ? "QPLMS config · as generated (the run used an edited copy: see Evidence)" : "QPLMS config · generated"} lang="cfg" text={m.source.plms_edited ? m.source.plms_generated : m.source.plms} marks={plmsMarks} focus={plmsFocus} />
  </div>
</div>

<style>
  .ledger {
    display: grid;
    gap: var(--s3);
  }
  .filters {
    display: flex;
    flex-wrap: wrap;
    gap: var(--s2);
    align-items: center;
  }
  .chip {
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    border-radius: 0;
    padding: 4px 12px;
    font-size: var(--t-xs);
    font-weight: 600;
    cursor: pointer;
  }
  .chip[aria-pressed="false"] {
    opacity: 0.55;
    text-decoration: line-through;
  }
  .chip.EXACT .mono {
    color: var(--pass);
  }
  .chip.CHANGED .mono {
    color: var(--warn);
  }
  .chip.UNSUPPORTED .mono {
    color: var(--fail);
  }
  .hint {
    color: var(--ink-3);
    font-size: var(--t-xs);
    margin-left: var(--s2);
  }
  .lint {
    list-style: none;
    margin: 0;
    padding: 10px 12px;
    border: 1px solid var(--warn);
    background: var(--warn-soft);
    display: grid;
    gap: 6px;
    font-size: var(--t-sm);
  }
  .lint li {
    display: flex;
    gap: 8px;
    align-items: flex-start;
  }
  .lint :global(svg) {
    color: var(--warn);
    margin-top: 3px;
    flex: none;
  }
  .muted {
    color: var(--ink-3);
  }
  .grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(260px, 0.9fr) minmax(0, 1fr);
    gap: var(--s3);
    align-items: stretch;
  }
  .rows {
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    max-height: 478px;
    overflow: auto;
  }
  .row {
    display: grid;
    gap: 2px;
    width: 100%;
    text-align: left;
    border: 0;
    border-bottom: 1px solid var(--rule);
    background: transparent;
    padding: 8px 12px;
    cursor: pointer;
    font-size: var(--t-sm);
  }
  .row:hover {
    background: var(--tint);
  }
  .row.on {
    background: color-mix(in srgb, var(--focus) 14%, var(--sheet));
  }
  .st {
    font: 700 0.6875rem var(--font-data);
    letter-spacing: 0.04em;
  }
  .row.EXACT .st {
    color: var(--pass);
  }
  .row.CHANGED .st {
    color: var(--warn);
  }
  .row.UNSUPPORTED .st {
    color: var(--fail);
  }
  .where {
    font-size: 0.75rem;
    color: var(--ink-3);
  }
  .why {
    color: var(--ink-2);
    line-height: 1.4;
  }
  .docs {
    display: flex;
    gap: var(--s3);
    font-size: 0.75rem;
    padding-top: 4px;
  }
  .docs a {
    display: inline-flex;
    gap: 3px;
    align-items: center;
  }
  @media (max-width: 1180px) {
    .grid {
      grid-template-columns: 1fr 1fr;
    }
    .rows {
      grid-column: 1 / -1;
      grid-row: 1;
      max-height: 260px;
    }
  }
  @media (max-width: 720px) {
    .grid {
      grid-template-columns: 1fr;
    }
  }
</style>
