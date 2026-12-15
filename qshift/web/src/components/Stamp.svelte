<script lang="ts">
  import type { Model } from "../lib/types";
  import { failingCount } from "../lib/format";

  // The verdict as a rubber stamp. `strike` re-runs the landing each time it changes.
  let { model, strike = 0, size = "full" }: { model: Model; strike?: number; size?: "full" | "mini" } = $props();

  const state = $derived(model.headline.state);
  const total = $derived(model.obligations.length);
  const plmsFail = $derived(failingCount(model, "plms"));
  const slmFail = $derived(failingCount(model, "slm"));
  const miniSub = $derived(
    state === "equivalent" ? `${total} of ${total} pass` : state === "not_equivalent" ? `${plmsFail + slmFail} of ${total} fail` : "no trace",
  );
  const sub = $derived(
    state === "equivalent"
      ? `${total} of ${total} checks pass under both`
      : state === "not_equivalent"
        ? `${plmsFail + slmFail} of ${total} checks fail${slmFail && !plmsFail ? " under SLM" : !slmFail ? " under QPLMS" : ""}`
        : "no target trace, no verdict",
  );
</script>

{#key strike}
  <div class="stamp {state} {size}" role="img" aria-label="Verdict: {model.headline.title}. {sub}.">
    <span class="main">{model.headline.title}</span>
    <span class="sub">{size === "mini" ? miniSub : sub}</span>
  </div>
{/key}

<style>
  /* The verdict as a flat instrument readout: a fault-orange block when recovery changed, a plain
     ink block when it did not. No rotation, no double border, sentence case. */
  .stamp {
    display: grid;
    gap: 4px;
    text-align: left;
    padding: 14px 18px 14px 16px;
    border: 1px solid currentColor;
    border-left-width: 6px;
    background: var(--sheet);
    max-width: 300px;
    animation: land 280ms var(--ease-out) 60ms backwards;
  }
  .main {
    font-size: 1.5rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.1;
  }
  .sub {
    font-size: 0.8125rem;
    font-weight: 500;
    color: var(--ink-2);
  }
  .mini {
    padding: 8px 10px 8px 10px;
    gap: 2px;
    border-left-width: 4px;
    max-width: none;
    animation: none;
  }
  .mini .main {
    font-size: 0.9375rem;
  }
  .mini .sub {
    font-size: 0.75rem;
  }
  .not_equivalent {
    color: var(--fail);
    background: var(--fail-soft);
  }
  .equivalent {
    color: var(--pass);
    background: var(--pass-soft);
  }
  .unverified {
    color: var(--none);
    border-style: dashed;
  }
  @keyframes land {
    from {
      opacity: 0;
      transform: translateY(4px);
    }
    to {
      opacity: 1;
      transform: none;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .stamp {
      animation: none;
    }
  }
</style>
