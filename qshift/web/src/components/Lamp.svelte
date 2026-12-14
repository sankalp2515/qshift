<script lang="ts">
  import type { Status } from "../lib/types";
  // A signal aspect: a drawn lamp disc plus the word, so status never rests on colour alone.
  let { status, side }: { status: Status; side: string } = $props();
</script>

<span class="lamp {status.toLowerCase()}" title="{side}: {status}">
  <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
    <circle cx="6" cy="6" r="5.25" class="hood" />
    <circle cx="6" cy="6" r="3.4" class="disc" />
  </svg>
  <span class="w">{status}</span>
</span>

<style>
  .lamp {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font: 700 0.6875rem var(--font-data);
    letter-spacing: 0.03em;
    line-height: 1.6;
  }
  .hood {
    fill: var(--ink);
  }
  .disc {
    fill: var(--sheet);
  }
  .pass {
    color: var(--pass);
  }
  .pass .disc {
    fill: var(--pass);
  }
  .fail {
    color: var(--fail);
  }
  .fail .disc {
    fill: var(--fail);
  }
  .missing {
    color: var(--none);
  }
  .missing .disc {
    fill: none;
    stroke: var(--none);
    stroke-width: 1;
  }
</style>
