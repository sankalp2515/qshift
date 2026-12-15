<script lang="ts">
  import Icon from "./Icon.svelte";
  type Mode = "auto" | "light" | "dark";
  const KEY = "qshift-theme";
  let mode = $state<Mode>(read());
  let dark = $state(false);

  function read(): Mode {
    const h = location.hash.match(/theme=(light|dark)/);
    if (h) return h[1] as Mode;
    try {
      const v = localStorage.getItem(KEY);
      return v === "auto" || v === "dark" ? v : "light";
    } catch {
      return "light";
    }
  }

  $effect(() => {
    const mq = matchMedia("(prefers-color-scheme: dark)");
    const apply = () => {
      dark = mode === "dark" || (mode === "auto" && mq.matches);
      document.documentElement.dataset.theme = dark ? "dark" : "light";
    };
    apply();
    mq.addEventListener("change", apply);
    try {
      if (mode === "light") localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, mode);
    } catch {
      /* storage may be unavailable for file:// pages */
    }
    return () => mq.removeEventListener("change", apply);
  });

  const next: Record<Mode, Mode> = { light: "dark", dark: "auto", auto: "light" };
  const label: Record<Mode, string> = { auto: "Theme: system", light: "Theme: light", dark: "Theme: dark" };
</script>

<button class="toggle" onclick={() => (mode = next[mode])} aria-label="{label[mode]}. Click to change.">
  <Icon name={mode === "auto" ? "auto" : mode === "light" ? "sun" : "moon"} />
  <span>{label[mode]}</span>
</button>

<style>
  .toggle {
    display: inline-flex;
    gap: 8px;
    align-items: center;
    border: 1px solid color-mix(in srgb, var(--on-teal) 25%, transparent);
    background: transparent;
    color: var(--on-teal);
    border-radius: var(--radius);
    padding: 6px 10px;
    font-size: var(--t-xs);
    font-weight: 600;
    cursor: pointer;
  }
  .toggle:hover {
    background: color-mix(in srgb, var(--on-teal) 10%, transparent);
  }
  .toggle:focus-visible {
    outline-color: var(--on-teal);
  }
</style>
