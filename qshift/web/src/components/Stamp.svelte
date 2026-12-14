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
  .stamp {
    display: grid;
    gap: 6px;
    text-align: center;
    padding: 12px 16px 10px;
    border: 3px solid currentColor;
    outline: 1px solid currentColor;
    outline-offset: 3px;
    background: var(--sheet);
    transform: rotate(-3.5deg);
    max-width: 260px;
    animation: land 650ms var(--ease) 120ms backwards;
  }
  .main {
    font-size: 1.375rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    line-height: 1.05;
  }
  .sub {
    font-size: 0.6875rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
  .mini {
    padding: 6px 8px 5px;
    gap: 3px;
    border-width: 2px;
    outline-offset: 2px;
    transform: rotate(-2deg);
    max-width: none;
    animation: none;
  }
  .mini .main {
    font-size: 0.875rem;
  }
  .mini .sub {
    font-size: 0.5625rem;
  }
  .not_equivalent {
    color: var(--fail);
  }
  .equivalent {
    color: var(--pass);
  }
  .unverified {
    color: var(--none);
    border-style: dashed;
    outline-style: dashed;
  }
  @keyframes land {
    0% {
      transform: rotate(-3.5deg) scale(1.18);
      filter: blur(1.5px);
    }
    60% {
      transform: rotate(-3.5deg) scale(0.97);
      filter: blur(0);
    }
    100% {
      transform: rotate(-3.5deg) scale(1);
    }
  }
</style>
