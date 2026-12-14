<script lang="ts">
  import type { Snippet } from "svelte";
  import Icon from "./Icon.svelte";
  import ThemeToggle from "./ThemeToggle.svelte";

  let {
    sections = [],
    subtitle,
    version,
    children,
  }: {
    sections?: { id: string; label: string; icon: "verdict" | "trace" | "ledger" | "evidence" }[];
    subtitle: string;
    version: string;
    children?: Snippet;
  } = $props();

  let active = $state(sections[0]?.id ?? "");
  $effect(() => {
    if (!sections.length) return;
    const els = sections.map((s) => document.getElementById(s.id)).filter(Boolean) as HTMLElement[];
    const io = new IntersectionObserver(
      (entries) => {
        const vis = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (vis[0]) active = vis[0].target.id;
      },
      { rootMargin: "-10% 0px -60% 0px" },
    );
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  });
</script>

<nav class="rail no-print" aria-label="QShift">
  <div class="brand">
    <svg class="mark" viewBox="0 0 32 32" aria-hidden="true">
      <path d="M4 9h24M4 16h24M4 23h24" class="m-rule" />
      <path d="M6 9l8 7 4-7 8 14" class="m-path" />
    </svg>
    <div>
      <span class="name">QShift</span>
      <span class="sub">{subtitle}</span>
    </div>
  </div>

  {#if children}{@render children()}{/if}

  {#if sections.length}
    <div class="group">
      <span class="label">This report</span>
      <ul>
        {#each sections as s}
          <li>
            <a href="#{s.id}" class:on={active === s.id} aria-current={active === s.id ? "location" : undefined}>
              <Icon name={s.icon} />{s.label}
            </a>
          </li>
        {/each}
      </ul>
    </div>
  {/if}

  <div class="foot">
    <ThemeToggle />
    <span class="ver mono">v{version}</span>
  </div>
</nav>

<style>
  .rail {
    position: sticky;
    top: 0;
    height: 100vh;
    overflow-y: auto;
    background: var(--teal);
    color: var(--on-teal);
    display: flex;
    flex-direction: column;
    gap: var(--s5);
    padding: var(--s5) var(--s4);
    scrollbar-color: color-mix(in srgb, var(--on-teal) 30%, transparent) transparent;
  }
  .brand {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .mark {
    width: 32px;
    height: 32px;
    flex: none;
  }
  .m-rule {
    stroke: color-mix(in srgb, var(--on-teal) 35%, transparent);
    stroke-width: 1.5;
    fill: none;
  }
  .m-path {
    stroke: var(--on-teal);
    stroke-width: 2.5;
    fill: none;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .name {
    display: block;
    font-size: 1.1875rem;
    font-weight: 800;
    letter-spacing: 0.01em;
    line-height: 1.1;
  }
  .sub {
    display: block;
    font-size: 0.75rem;
    color: var(--on-teal-2);
    line-height: 1.3;
  }
  .group {
    display: grid;
    gap: 6px;
  }
  .label {
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--on-teal-2);
    padding: 0 8px;
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 1px;
  }
  a {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 8px;
    border-radius: var(--radius);
    color: var(--on-teal);
    text-decoration: none;
    font-size: var(--t-sm);
    font-weight: 500;
  }
  :global(:root[data-theme="dark"]) a {
    color: var(--on-teal);
  }
  a:hover {
    background: color-mix(in srgb, var(--on-teal) 9%, transparent);
  }
  a.on {
    background: color-mix(in srgb, var(--on-teal) 16%, transparent);
    font-weight: 700;
  }
  a:focus-visible {
    outline-color: var(--on-teal);
  }
  .foot {
    margin-top: auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: var(--s2);
  }
  .ver {
    font-size: 0.6875rem;
    color: var(--on-teal-2);
  }
</style>
