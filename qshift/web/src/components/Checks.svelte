<script lang="ts">
  import type { ReportState } from "../lib/state.svelte";
  import type { Status } from "../lib/types";
  import { statusOf } from "../lib/format";
  import Lamp from "./Lamp.svelte";

  let { rs }: { rs: ReportState } = $props();
  const m = $derived(rs.model);
</script>

<div class="checks" role="group" aria-label="Recovery checks">
  <div class="head" aria-hidden="true">
    <span>Check</span><span>SLM</span><span>QPLMS</span>
  </div>
  <ol>
    {#each m.obligations as o (o.id)}
      {@const a = statusOf(m, "slm", o.id) as Status}
      {@const b = statusOf(m, "plms", o.id) as Status}
      {@const bad = a !== "PASS" || b !== "PASS"}
      <li class:bad class:open={rs.selected === o.id}>
        <button class="row" aria-pressed={rs.selected === o.id} aria-controls="check-detail" onclick={() => rs.select(o.id)}>
          <span class="id">{o.id}</span>
          <span class="text">{o.text}</span>
          <span class="cell"><Lamp status={a} side="SLM" /></span>
          <span class="cell"><Lamp status={b} side="QPLMS" /></span>
        </button>
      </li>
    {/each}
  </ol>
  <p class="tip">Select a check to see the trace lines behind it.</p>
</div>

<style>
  .checks {
    display: grid;
    align-content: start;
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    min-width: 0;
  }
  .head,
  .row {
    display: grid;
    grid-template-columns: 30px 1fr 76px 76px;
  }
  .head {
    padding: 0 0 0 12px;
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ink-3);
    border-bottom: 1px solid var(--rule-strong);
  }
  .head span {
    padding: 8px 0;
  }
  .head span:first-child {
    grid-column: span 2;
  }
  .head span:nth-child(n + 2) {
    padding-left: 10px;
    border-left: 1px solid var(--rule);
  }
  ol {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  li + li {
    border-top: 1px solid var(--rule);
  }
  li.bad {
    background: var(--fail-soft);
  }
  .row {
    width: 100%;
    text-align: left;
    padding: 0 0 0 12px;
    border: 0;
    background: transparent;
    cursor: pointer;
    font-size: var(--t-sm);
    line-height: 1.4;
    align-items: stretch;
  }
  .row > span {
    padding: 8px 0;
  }
  .row:hover {
    background: color-mix(in srgb, var(--tint) 70%, transparent);
  }
  li.open .row {
    background: var(--tint);
    outline: 1.5px solid var(--ink);
    outline-offset: -1.5px;
  }
  .id {
    font-weight: 700;
    color: var(--ink-2);
  }
  .text {
    padding-right: 10px !important;
  }
  .cell {
    border-left: 1px solid var(--rule);
    padding-left: 10px !important;
    display: flex;
    align-items: flex-start;
  }
  .tip {
    padding: 8px 12px;
    border-top: 1px solid var(--rule);
    font-size: 0.75rem;
    color: var(--ink-3);
  }
  @media (max-width: 520px) {
    .head {
      display: none;
    }
    .row {
      grid-template-columns: 30px 1fr;
    }
    .cell {
      grid-column: 2;
      border-left: 0;
      padding: 0 0 6px !important;
    }
  }
</style>
