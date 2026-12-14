<script lang="ts">
  import type { ReportState } from "../lib/state.svelte";
  import type { Side, Status } from "../lib/types";
  import { statusOf } from "../lib/format";
  import Icon from "./Icon.svelte";
  import Lamp from "./Lamp.svelte";

  let { rs, onSource }: { rs: ReportState; onSource?: (line: number) => void } = $props();
  const SIDES: Side[] = ["slm", "plms"];
  const LABEL = { slm: "SLM", plms: "QPLMS" } as const;
  const o = $derived(rs.model.obligations.find((x) => x.id === rs.selected) ?? null);
</script>

<div id="check-detail" class="detail" aria-live="polite">
  {#if o}
    <div class="top">
      <strong>{o.id}</strong>
      <span class="text">{o.text}</span>
      <button class="btn quiet sm" onclick={() => rs.select(null)} aria-label="Close check detail"><Icon name="x" /></button>
    </div>
    <div class="sides">
      {#each SIDES as side}
        {@const d = rs.model.verdict?.details?.[side]?.[o.id]}
        <div class="side">
          <span class="who {side}">{LABEL[side]}</span>
          <Lamp status={statusOf(rs.model, side, o.id) as Status} side={LABEL[side]} />
          <p>{d?.observed ?? "no trace"}</p>
          {#if d?.events?.length}<p class="lines mono">events.tsv {d.events.length > 1 ? "lines" : "line"} {d.events.join(", ")}</p>{/if}
        </div>
      {/each}
    </div>
    <p class="from">
      Derived from SLM line
      {#if onSource}<button class="linkish mono" onclick={() => onSource?.(o.from_slm_line)}>{o.from_slm_line}<Icon name="link" size={12} /></button>{:else}<span class="mono">{o.from_slm_line}</span>{/if}
      · kind <span class="mono">{o.kind}</span> · the circled events on the chart are the lines this check read.
    </p>
  {:else}
    <p class="empty">{rs.model.headline.failing.length ? `Select a check (for example ${rs.model.headline.failing[0].id}) to see which trace lines decided it.` : "Select a check to see which trace lines decided it."}</p>
  {/if}
</div>

<style>
  .detail {
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    padding: 10px 14px;
    display: grid;
    gap: 8px;
    font-size: var(--t-sm);
  }
  .top {
    display: flex;
    gap: 10px;
    align-items: baseline;
  }
  .top .text {
    flex: 1;
  }
  .sm {
    min-height: 26px;
    padding: 0 6px;
  }
  .sides {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px 20px;
  }
  .side {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 2px 10px;
    align-content: start;
  }
  .side p {
    grid-column: 1 / -1;
  }
  .who {
    font: 700 0.6875rem var(--font-data);
  }
  .who.slm {
    color: var(--slm);
  }
  .who.plms {
    color: var(--plms);
  }
  .lines,
  .from,
  .empty {
    color: var(--ink-3);
    font-size: 0.75rem;
  }
  .linkish {
    border: 0;
    background: none;
    padding: 0;
    color: var(--teal-2);
    text-decoration: underline;
    text-underline-offset: 0.2em;
    cursor: pointer;
    display: inline-flex;
    gap: 2px;
    align-items: center;
  }
  @media (max-width: 640px) {
    .sides {
      grid-template-columns: 1fr;
    }
  }
</style>
