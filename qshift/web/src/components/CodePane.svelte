<script lang="ts">
  import { lines as split } from "../lib/format";
  import { tick } from "svelte";

  let {
    text,
    label,
    lang,
    marks = new Map(),
    focus = null,
    id,
  }: {
    text: string;
    label: string;
    lang: "xml" | "cfg" | "text";
    marks?: Map<number, string>;
    focus?: number | null;
    id: string;
  } = $props();

  const rows = $derived(split(text));
  let box: HTMLDivElement | undefined = $state();

  $effect(() => {
    const n = focus;
    if (n == null || !box) return;
    tick().then(() => {
      const el = box?.querySelector<HTMLElement>(`[data-line="${n}"]`);
      if (el && box) box.scrollTo({ top: el.offsetTop - box.clientHeight / 3, behavior: "smooth" });
    });
  });

  // tiny highlighter: tags/attributes for XML, keys/strings/comments for QPLMS config
  function esc(s: string) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function hl(s: string): string {
    if (lang === "xml") {
      // one pass over tags, attributes and strings, escaping as we go
      let out = "";
      const re = /(<\/?)([\w:.-]+)|([\w:-]+)(=)("[^"]*")|("[^"]*")/g;
      let last = 0;
      for (const mt of s.matchAll(re)) {
        out += esc(s.slice(last, mt.index));
        if (mt[2]) out += `${esc(mt[1])}<span class="tk-tag">${esc(mt[2])}</span>`;
        else if (mt[3]) out += `<span class="tk-attr">${esc(mt[3])}</span>=<span class="tk-str">${esc(mt[5])}</span>`;
        else out += `<span class="tk-str">${esc(mt[6])}</span>`;
        last = mt.index! + mt[0].length;
      }
      return out + esc(s.slice(last));
    }
    if (lang === "cfg") {
      if (/^\s*\/\//.test(s)) return `<span class="tk-com">${esc(s)}</span>`;
      let out = "";
      const re = /("[^"]*")|^(\s*)(component|task)(?=\s)|^(\s*)([a-z_]+)(?=\s*=)/g;
      let last = 0;
      for (const mt of s.matchAll(re)) {
        out += esc(s.slice(last, mt.index));
        if (mt[1]) out += `<span class="tk-str">${esc(mt[1])}</span>`;
        else if (mt[3]) out += `${mt[2]}<span class="tk-tag">${mt[3]}</span>`;
        else out += `${mt[4]}<span class="tk-attr">${mt[5]}</span>`;
        last = mt.index! + mt[0].length;
      }
      return out + esc(s.slice(last));
    }
    return esc(s);
  }
</script>

<figure class="pane">
  <figcaption>{label}</figcaption>
  <!-- svelte-ignore a11y_no_noninteractive_tabindex -->
  <div class="code" bind:this={box} tabindex="0" role="region" aria-label={label} {id}>
    <ol>
      {#each rows as row, i}
        {@const n = i + 1}
        <li data-line={n} class={marks.get(n) ?? ""} class:focus={focus === n}>
          <span class="ln" aria-hidden="true">{n}</span><code>{@html hl(row) || " "}</code>
        </li>
      {/each}
    </ol>
  </div>
</figure>

<style>
  .pane {
    margin: 0;
    display: grid;
    grid-template-rows: auto 1fr;
    min-width: 0;
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
  }
  figcaption {
    padding: 8px 12px;
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ink-3);
    border-bottom: 1px solid var(--rule-strong);
  }
  .code {
    overflow: auto;
    max-height: 440px;
    position: relative;
  }
  ol {
    list-style: none;
    margin: 0;
    padding: 6px 0;
    min-width: max-content;
  }
  li {
    display: grid;
    grid-template-columns: 44px 1fr;
    font: 400 12.5px/1.65 var(--font-data);
    padding-right: 16px;
  }
  .ln {
    text-align: right;
    padding-right: 12px;
    color: var(--ink-3);
    user-select: none;
  }
  code {
    white-space: pre;
    font-size: inherit;
  }
  li.EXACT {
    background: color-mix(in srgb, var(--pass) 6%, transparent);
  }
  li.CHANGED {
    background: var(--warn-soft);
  }
  li.UNSUPPORTED {
    background: var(--fail-soft);
  }
  li.focus {
    background: color-mix(in srgb, var(--focus) 22%, transparent);
    outline: 1px solid var(--focus);
    outline-offset: -1px;
  }
  li.focus .ln {
    color: var(--ink);
    font-weight: 700;
  }
  :global(.tk-tag) {
    color: var(--link);
    font-weight: 600;
  }
  :global(.tk-attr) {
    color: var(--plms);
  }
  :global(.tk-str) {
    color: var(--slm);
  }
  :global(.tk-com) {
    color: var(--ink-3);
    font-style: italic;
  }
</style>
