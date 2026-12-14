<script lang="ts">
  import type { Boot } from "./lib/types";
  import Rail from "./components/Rail.svelte";
  import Report from "./components/Report.svelte";
  import Studio from "./components/Studio.svelte";
  import Stamp from "./components/Stamp.svelte";

  let { boot }: { boot: Boot } = $props();
  const SECTIONS = [
    { id: "verdict", label: "Verdict", icon: "verdict" as const },
    { id: "trace", label: "Recovery trace", icon: "trace" as const },
    { id: "ledger", label: "Conversion ledger", icon: "ledger" as const },
    { id: "evidence", label: "Evidence", icon: "evidence" as const },
  ];
</script>

{#if boot.mode === "studio"}
  <Studio {boot} sections={SECTIONS} />
{:else if boot.model}
  <div class="shell">
    <Rail sections={SECTIONS} subtitle="SLM → QPLMS migration report" version={boot.model.version}>
      <a class="ministamp" href="#verdict" aria-label="Back to the verdict"><Stamp model={boot.model} size="mini" /></a>
      {#if boot.links?.length}
        <div class="links">
          <span class="label">Reports</span>
          <ul>
            {#each boot.links as l}
              <li><a href={l.href} aria-current={l.current ? "page" : undefined} class:on={l.current}>{l.label}{#if l.note}<small>{l.note}</small>{/if}</a></li>
            {/each}
          </ul>
        </div>
      {/if}
    </Rail>
    <main id="main"><Report model={boot.model} /></main>
  </div>
{:else}
  <main class="missing">
    <h1>No report data</h1>
    <p>This page is the QShift report template. Generate a report with <code>qshift verify … --report report.html</code> or <code>qshift report &lt;evidence dir&gt;</code>.</p>
  </main>
{/if}

<style>
  :global(.shell) {
    display: grid;
    grid-template-columns: 248px minmax(0, 1fr);
    min-height: 100vh;
    background: linear-gradient(to right, var(--teal) 248px, transparent 248px);
  }
  main {
    min-width: 0;
  }
  .ministamp {
    display: block;
    background: var(--sheet);
    padding: 10px 12px;
    border-radius: var(--radius);
    text-decoration: none;
  }
  .links {
    display: grid;
    gap: 6px;
  }
  .links .label {
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--on-teal-2);
    padding: 0 8px;
  }
  .links ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 1px;
  }
  .links a {
    display: grid;
    padding: 7px 8px;
    border-radius: var(--radius);
    color: var(--on-teal);
    text-decoration: none;
    font-size: var(--t-sm);
    font-weight: 600;
  }
  .links a small {
    font-size: 0.75rem;
    font-weight: 400;
    color: var(--on-teal-2);
  }
  .links a:hover {
    background: color-mix(in srgb, var(--on-teal) 9%, transparent);
  }
  .links a.on {
    background: color-mix(in srgb, var(--on-teal) 16%, transparent);
  }
  .missing {
    max-width: 60ch;
    margin: 15vh auto;
    padding: var(--s5);
    display: grid;
    gap: var(--s3);
  }
  @media (max-width: 900px) {
    .ministamp {
      display: none !important;
    }
    :global(.shell) {
      grid-template-columns: 1fr;
      background: none;
    }
    :global(.shell > .rail) {
      position: static;
      height: auto;
      flex-direction: row;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--s3) var(--s4);
      padding: var(--s3) var(--s4);
    }
    :global(.shell > .rail .group) {
      display: none;
    }
    :global(.shell > .rail .foot) {
      margin: 0 0 0 auto;
    }
  }
  @media print {
    :global(.shell) {
      display: block;
    }
  }
</style>
