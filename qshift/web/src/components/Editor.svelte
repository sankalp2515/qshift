<script lang="ts">
  let {
    value = $bindable(""),
    label,
    id,
    readonly = false,
    invalid = false,
    describedby,
  }: { value: string; label: string; id: string; readonly?: boolean; invalid?: boolean; describedby?: string } = $props();

  let ta: HTMLTextAreaElement | undefined = $state();
  let gutter: HTMLDivElement | undefined = $state();
  const count = $derived(Math.max(1, value.split("\n").length));
  function sync() {
    if (ta && gutter) gutter.scrollTop = ta.scrollTop;
  }
  function onKey(e: KeyboardEvent) {
    if (e.key === "Tab" && !e.shiftKey && !readonly && ta) {
      e.preventDefault();
      const { selectionStart: s, selectionEnd: t } = ta;
      value = value.slice(0, s) + "    " + value.slice(t);
      requestAnimationFrame(() => ta && (ta.selectionStart = ta.selectionEnd = s + 4));
    }
  }
</script>

<div class="editor" class:invalid class:readonly>
  <div class="gutter" bind:this={gutter} aria-hidden="true">
    {#each { length: count } as _, i}<span>{i + 1}</span>{/each}
  </div>
  <textarea
    {id}
    bind:this={ta}
    bind:value
    {readonly}
    spellcheck="false"
    autocomplete="off"
    aria-label={label}
    aria-invalid={invalid}
    aria-describedby={describedby}
    onscroll={sync}
    onkeydown={onKey}
  ></textarea>
</div>

<style>
  .editor {
    display: grid;
    grid-template-columns: 44px 1fr;
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    border-radius: var(--radius);
    height: 100%;
    min-height: 320px;
    overflow: hidden;
  }
  .editor:focus-within {
    border-color: var(--focus);
    box-shadow: 0 0 0 1px var(--focus);
  }
  .editor.invalid {
    border-color: var(--fail);
  }
  .gutter {
    overflow: hidden;
    padding: 8px 10px 8px 0;
    text-align: right;
    font: 12.5px/1.65 var(--font-data);
    color: var(--ink-3);
    background: var(--paper-2);
    border-right: 1px solid var(--rule);
    user-select: none;
  }
  .gutter span {
    display: block;
  }
  textarea {
    border: 0;
    border-radius: 0;
    resize: none;
    padding: 8px 12px;
    font: 12.5px/1.65 var(--font-data);
    white-space: pre;
    overflow: auto;
    background: transparent;
    min-height: 0;
    height: 100%;
    tab-size: 4;
  }
  textarea:focus-visible {
    outline: none;
  }
  .readonly textarea {
    color: var(--ink-2);
  }
</style>
