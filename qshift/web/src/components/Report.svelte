<script lang="ts">
  import type { Model } from "../lib/types";
  import { ReportState } from "../lib/state.svelte";
  import CertificateHead from "./CertificateHead.svelte";
  import Timetable from "./Timetable.svelte";
  import Checks from "./Checks.svelte";
  import CheckDetail from "./CheckDetail.svelte";
  import { onMount } from "svelte";
  import { prefersReducedMotion } from "../lib/state.svelte";
  import Ledger from "./Ledger.svelte";
  import Evidence from "./Evidence.svelte";

  let { model }: { model: Model } = $props();
  const rs = $derived(new ReportState(model));
  let focusSlm = $state<number | null>(null);

  function toSource(line: number) {
    rs.ledgerRow = null;
    focusSlm = line;
    document.getElementById("ledger")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  const hasTrace = $derived(Boolean(model.traces?.slm || model.traces?.plms));
  // Play the recovery once on open; the stamp lands again when the last event is drawn.
  onMount(() => {
    const still = document.documentElement.classList.contains("still");
    if (!hasTrace || still || prefersReducedMotion()) return;
    rs.go(0);
    const t = setTimeout(() => rs.play(false), 500);
    return () => {
      clearTimeout(t);
      rs.stop();
    };
  });
</script>

<article class="report">
  <section id="verdict" aria-label="Verdict">
    <CertificateHead {model} strike={rs.strike} />
    <p class="sentence {model.headline.state}">{model.headline.sentence}</p>
  </section>

  <section id="trace" aria-labelledby="trace-h">
    <div class="sechead inline">
      <h2 id="trace-h">Recovery trace</h2>
      <p>One axis for both supervisors. A red ring is an event one of them did not make.</p>
    </div>
    {#if hasTrace}
      <div class="tracegrid">
        <div class="left">
          <Timetable {rs} />
          <CheckDetail {rs} onSource={toSource} />
        </div>
        <Checks {rs} />
      </div>
    {:else}
      <div class="empty">
        <p><strong>No trace yet.</strong> Conversion alone does not show how recovery behaves. Run <code>qshift verify --guest &lt;host&gt;</code> against a QNX 8.0 target, or replay a recorded bundle with <code>--replay</code>.</p>
      </div>
      <Checks {rs} />
      <CheckDetail {rs} onSource={toSource} />
    {/if}
  </section>

  <section id="ledger" aria-labelledby="ledger-h">
    <div class="sechead">
      <h2 id="ledger-h">Conversion ledger</h2>
      <p>Every QPLMS line QShift wrote, tied to the SLM line it came from: exact, changed in meaning, or not expressible.</p>
    </div>
    <Ledger {rs} bind:focusSlm />
  </section>

  <section id="evidence" aria-labelledby="evidence-h">
    <div class="sechead">
      <h2 id="evidence-h">Evidence</h2>
      <p>What the target recorded, file by file, as captured.</p>
    </div>
    <Evidence {model} />
  </section>

  <footer class="limits">
    <p>QShift checks order, PIDs and liveness on a development target. It is migration regression evidence, not a safety-certification artefact. Probe processes stand in for real services; the supervisors and QNX are real. Equivalence is claimed only from traces captured on a QNX target.</p>
    <p class="mono">QShift {model.version} · report generated {model.generated}</p>
  </footer>
</article>

<style>
  .report {
    display: grid;
    gap: var(--s6);
    padding: var(--s5) var(--s6) var(--s8);
    max-width: 1480px;
    min-width: 0;
  }
  section {
    display: grid;
    gap: var(--s4);
    min-width: 0;
    scroll-margin-top: var(--s5);
  }
  #verdict {
    gap: var(--s3);
  }
  .sentence {
    font-size: var(--t-lg);
    line-height: 1.5;
    max-width: 75ch;
    color: var(--ink);
  }
  .sechead {
    display: grid;
    gap: 4px;
    padding-top: var(--s3);
    border-top: 2px solid var(--ink);
  }
  h2 {
    font-size: var(--t-xl);
    font-weight: 700;
  }
  .sechead.inline {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 4px var(--s4);
  }
  .left {
    display: grid;
    gap: var(--s3);
    min-width: 0;
  }
  .sechead p {
    color: var(--ink-2);
    font-size: var(--t-sm);
    max-width: 75ch;
  }
  .tracegrid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 400px;
    gap: var(--s4);
    align-items: start;
  }
  .empty {
    border: 1px dashed var(--rule-strong);
    padding: var(--s5);
    background: var(--sheet);
    max-width: 75ch;
  }
  .limits {
    display: grid;
    gap: var(--s2);
    font-size: var(--t-xs);
    color: var(--ink-3);
    border-top: 1px solid var(--rule-strong);
    padding-top: var(--s4);
    max-width: 100ch;
  }
  @media (max-width: 1280px) {
    .tracegrid {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 720px) {
    .report {
      padding: var(--s4) var(--s3) var(--s7);
      gap: var(--s6);
    }
  }
  @media print {
    .report {
      padding: 0;
    }
    section {
      break-inside: avoid-page;
    }
  }
</style>
