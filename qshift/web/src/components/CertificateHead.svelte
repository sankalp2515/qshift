<script lang="ts">
  import type { Model } from "../lib/types";
  import { created, runNumber, shortTarget } from "../lib/format";
  import Icon from "./Icon.svelte";
  import Stamp from "./Stamp.svelte";

  let { model, strike = 0 }: { model: Model; strike?: number } = $props();

  const state = $derived(model.headline.state);
  const tools = $derived(model.run?.guest?.tools ?? {});
  const supervisors = $derived(
    model.run ? ["slm", "plms"].filter((t) => tools[t]).join(" · ") || "slm · plms" : "not run",
  );
  const integ = $derived(model.integrity);
</script>

<header class="cert" aria-labelledby="cert-title">
  <div class="title">
    <h1 id="cert-title">{model.source.name} <span class="arrow" aria-hidden="true">→</span> QPLMS</h1>
  </div>
  <div class="fields">
    <div class="f">
      <span class="field-label">Certificate no.</span>
      <span class="v mono">{runNumber(model)}</span>
    </div>
    <div class="f">
      <span class="field-label">Operation</span>
      <span class="v mono">{model.operation.op}({model.operation.target})</span>
    </div>
    <div class="f">
      <span class="field-label">Target</span>
      <span class="v mono" title={model.run?.guest?.uname ?? ""}>{shortTarget(model.run?.guest?.uname)}</span>
    </div>
    <div class="f">
      <span class="field-label">Supervisors</span>
      <span class="v mono">{supervisors}</span>
    </div>
    <div class="f wide">
      <span class="field-label">Captured</span>
      <span class="v">{created(model) || "no capture"}{model.run?.synthetic ? " · synthetic test data" : ""}{model.source.plms_edited ? " · QPLMS config edited by hand" : ""}</span>
    </div>
    <div class="f wide2">
      <span class="field-label">Evidence</span>
      <span class="v seal-line">
        {#if integ?.recorded && integ.ok}
          <Icon name="seal" />{integ.checked} files match their SHA-256 digests
        {:else if integ?.recorded}
          <Icon name="alert" />{integ.mismatched.length + integ.missing.length} files differ from their recorded digests
        {:else if model.run}
          <Icon name="file" />Raw traces included below; digests not recorded for this run
        {:else}
          <Icon name="minus" />No evidence: conversion only
        {/if}
      </span>
    </div>
    {#if model.provenance}
      <div class="f full">
        <span class="field-label">Config author</span>
        <span class="v">
          AI agent via {model.provenance.via}{model.provenance.client ? ` (${model.provenance.client})` : ""}:
          <q>{(model.provenance.rationale ?? "").replace(/[.\s]+$/, "")}</q>. The agent proposed this config; the verdict above comes only from the traces captured on QNX.
        </span>
      </div>
    {/if}
  </div>

  <div class="seal {state}">
    <Stamp {model} {strike} />
  </div>
</header>

<style>
  .cert {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 300px;
    grid-template-areas: "title seal" "fields seal";
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    box-shadow: var(--shadow);
  }
  .title {
    grid-area: title;
    padding: 16px 14px 14px;
    border-right: 1px solid var(--rule-strong);
    border-bottom: 1px solid var(--rule);
  }
  .fields {
    grid-area: fields;
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    border-right: 1px solid var(--rule-strong);
  }
  .f {
    padding: 10px 14px 11px;
    border-bottom: 1px solid var(--rule);
    border-right: 1px solid var(--rule);
    display: grid;
    gap: 3px;
    min-width: 0;
  }
  .f:nth-child(4),
  .f.wide2 {
    border-right: 0;
  }
  .f.wide,
  .f.wide2 {
    grid-column: span 2;
    border-bottom: 0;
  }
  .f.full {
    grid-column: 1 / -1;
    border-right: 0;
    border-bottom: 0;
    border-top: 1px solid var(--rule);
  }
  .f.full .v {
    white-space: normal;
    font-weight: 500;
  }
  h1 {
    font-size: var(--t-2xl);
    font-weight: 700;
    line-height: 1.15;
    overflow-wrap: anywhere;
  }
  .arrow {
    color: var(--ink-3);
    font-weight: 400;
  }
  .v {
    font-size: var(--t-md);
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .f.wide .v,
  .f.wide2 .v {
    white-space: normal;
  }
  .v.mono {
    font-size: 0.875rem;
  }
  .seal-line {
    display: inline-flex;
    gap: 6px;
    align-items: center;
    font-weight: 500;
    color: var(--ink-2);
  }
  .seal {
    grid-area: seal;
    display: grid;
    place-items: center;
    padding: var(--s5) var(--s4);
    position: relative;
    background: var(--sheet);
    isolation: isolate;
  }
  .seal::before {
    /* security tint: a guilloche band, as on a printed certificate */
    content: "";
    position: absolute;
    inset: 0;
    z-index: -1;
    background-color: var(--teal-2);
    -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22120%22%20height%3D%2240%22%3E%3Cpolyline%20points%3D%220.0%2C20.00%203.0%2C21.41%206.0%2C22.78%209.0%2C24.09%2012.0%2C25.29%2015.0%2C26.36%2018.0%2C27.28%2021.0%2C28.02%2024.0%2C28.56%2027.0%2C28.89%2030.0%2C29.00%2033.0%2C28.89%2036.0%2C28.56%2039.0%2C28.02%2042.0%2C27.28%2045.0%2C26.36%2048.0%2C25.29%2051.0%2C24.09%2054.0%2C22.78%2057.0%2C21.41%2060.0%2C20.00%2063.0%2C18.59%2066.0%2C17.22%2069.0%2C15.91%2072.0%2C14.71%2075.0%2C13.64%2078.0%2C12.72%2081.0%2C11.98%2084.0%2C11.44%2087.0%2C11.11%2090.0%2C11.00%2093.0%2C11.11%2096.0%2C11.44%2099.0%2C11.98%20102.0%2C12.72%20105.0%2C13.64%20108.0%2C14.71%20111.0%2C15.91%20114.0%2C17.22%20117.0%2C18.59%20120.0%2C20.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C20.00%203.0%2C18.59%206.0%2C17.22%209.0%2C15.91%2012.0%2C14.71%2015.0%2C13.64%2018.0%2C12.72%2021.0%2C11.98%2024.0%2C11.44%2027.0%2C11.11%2030.0%2C11.00%2033.0%2C11.11%2036.0%2C11.44%2039.0%2C11.98%2042.0%2C12.72%2045.0%2C13.64%2048.0%2C14.71%2051.0%2C15.91%2054.0%2C17.22%2057.0%2C18.59%2060.0%2C20.00%2063.0%2C21.41%2066.0%2C22.78%2069.0%2C24.09%2072.0%2C25.29%2075.0%2C26.36%2078.0%2C27.28%2081.0%2C28.02%2084.0%2C28.56%2087.0%2C28.89%2090.0%2C29.00%2093.0%2C28.89%2096.0%2C28.56%2099.0%2C28.02%20102.0%2C27.28%20105.0%2C26.36%20108.0%2C25.29%20111.0%2C24.09%20114.0%2C22.78%20117.0%2C21.41%20120.0%2C20.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C25.00%203.0%2C24.94%206.0%2C24.76%209.0%2C24.46%2012.0%2C24.05%2015.0%2C23.54%2018.0%2C22.94%2021.0%2C22.27%2024.0%2C21.55%2027.0%2C20.78%2030.0%2C20.00%2033.0%2C19.22%2036.0%2C18.45%2039.0%2C17.73%2042.0%2C17.06%2045.0%2C16.46%2048.0%2C15.95%2051.0%2C15.54%2054.0%2C15.24%2057.0%2C15.06%2060.0%2C15.00%2063.0%2C15.06%2066.0%2C15.24%2069.0%2C15.54%2072.0%2C15.95%2075.0%2C16.46%2078.0%2C17.06%2081.0%2C17.73%2084.0%2C18.45%2087.0%2C19.22%2090.0%2C20.00%2093.0%2C20.78%2096.0%2C21.55%2099.0%2C22.27%20102.0%2C22.94%20105.0%2C23.54%20108.0%2C24.05%20111.0%2C24.46%20114.0%2C24.76%20117.0%2C24.94%20120.0%2C25.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C15.00%203.0%2C15.06%206.0%2C15.24%209.0%2C15.54%2012.0%2C15.95%2015.0%2C16.46%2018.0%2C17.06%2021.0%2C17.73%2024.0%2C18.45%2027.0%2C19.22%2030.0%2C20.00%2033.0%2C20.78%2036.0%2C21.55%2039.0%2C22.27%2042.0%2C22.94%2045.0%2C23.54%2048.0%2C24.05%2051.0%2C24.46%2054.0%2C24.76%2057.0%2C24.94%2060.0%2C25.00%2063.0%2C24.94%2066.0%2C24.76%2069.0%2C24.46%2072.0%2C24.05%2075.0%2C23.54%2078.0%2C22.94%2081.0%2C22.27%2084.0%2C21.55%2087.0%2C20.78%2090.0%2C20.00%2093.0%2C19.22%2096.0%2C18.45%2099.0%2C17.73%20102.0%2C17.06%20105.0%2C16.46%20108.0%2C15.95%20111.0%2C15.54%20114.0%2C15.24%20117.0%2C15.06%20120.0%2C15.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3C/svg%3E") 0 0 / 120px 20px repeat;
    mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22120%22%20height%3D%2240%22%3E%3Cpolyline%20points%3D%220.0%2C20.00%203.0%2C21.41%206.0%2C22.78%209.0%2C24.09%2012.0%2C25.29%2015.0%2C26.36%2018.0%2C27.28%2021.0%2C28.02%2024.0%2C28.56%2027.0%2C28.89%2030.0%2C29.00%2033.0%2C28.89%2036.0%2C28.56%2039.0%2C28.02%2042.0%2C27.28%2045.0%2C26.36%2048.0%2C25.29%2051.0%2C24.09%2054.0%2C22.78%2057.0%2C21.41%2060.0%2C20.00%2063.0%2C18.59%2066.0%2C17.22%2069.0%2C15.91%2072.0%2C14.71%2075.0%2C13.64%2078.0%2C12.72%2081.0%2C11.98%2084.0%2C11.44%2087.0%2C11.11%2090.0%2C11.00%2093.0%2C11.11%2096.0%2C11.44%2099.0%2C11.98%20102.0%2C12.72%20105.0%2C13.64%20108.0%2C14.71%20111.0%2C15.91%20114.0%2C17.22%20117.0%2C18.59%20120.0%2C20.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C20.00%203.0%2C18.59%206.0%2C17.22%209.0%2C15.91%2012.0%2C14.71%2015.0%2C13.64%2018.0%2C12.72%2021.0%2C11.98%2024.0%2C11.44%2027.0%2C11.11%2030.0%2C11.00%2033.0%2C11.11%2036.0%2C11.44%2039.0%2C11.98%2042.0%2C12.72%2045.0%2C13.64%2048.0%2C14.71%2051.0%2C15.91%2054.0%2C17.22%2057.0%2C18.59%2060.0%2C20.00%2063.0%2C21.41%2066.0%2C22.78%2069.0%2C24.09%2072.0%2C25.29%2075.0%2C26.36%2078.0%2C27.28%2081.0%2C28.02%2084.0%2C28.56%2087.0%2C28.89%2090.0%2C29.00%2093.0%2C28.89%2096.0%2C28.56%2099.0%2C28.02%20102.0%2C27.28%20105.0%2C26.36%20108.0%2C25.29%20111.0%2C24.09%20114.0%2C22.78%20117.0%2C21.41%20120.0%2C20.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C25.00%203.0%2C24.94%206.0%2C24.76%209.0%2C24.46%2012.0%2C24.05%2015.0%2C23.54%2018.0%2C22.94%2021.0%2C22.27%2024.0%2C21.55%2027.0%2C20.78%2030.0%2C20.00%2033.0%2C19.22%2036.0%2C18.45%2039.0%2C17.73%2042.0%2C17.06%2045.0%2C16.46%2048.0%2C15.95%2051.0%2C15.54%2054.0%2C15.24%2057.0%2C15.06%2060.0%2C15.00%2063.0%2C15.06%2066.0%2C15.24%2069.0%2C15.54%2072.0%2C15.95%2075.0%2C16.46%2078.0%2C17.06%2081.0%2C17.73%2084.0%2C18.45%2087.0%2C19.22%2090.0%2C20.00%2093.0%2C20.78%2096.0%2C21.55%2099.0%2C22.27%20102.0%2C22.94%20105.0%2C23.54%20108.0%2C24.05%20111.0%2C24.46%20114.0%2C24.76%20117.0%2C24.94%20120.0%2C25.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3Cpolyline%20points%3D%220.0%2C15.00%203.0%2C15.06%206.0%2C15.24%209.0%2C15.54%2012.0%2C15.95%2015.0%2C16.46%2018.0%2C17.06%2021.0%2C17.73%2024.0%2C18.45%2027.0%2C19.22%2030.0%2C20.00%2033.0%2C20.78%2036.0%2C21.55%2039.0%2C22.27%2042.0%2C22.94%2045.0%2C23.54%2048.0%2C24.05%2051.0%2C24.46%2054.0%2C24.76%2057.0%2C24.94%2060.0%2C25.00%2063.0%2C24.94%2066.0%2C24.76%2069.0%2C24.46%2072.0%2C24.05%2075.0%2C23.54%2078.0%2C22.94%2081.0%2C22.27%2084.0%2C21.55%2087.0%2C20.78%2090.0%2C20.00%2093.0%2C19.22%2096.0%2C18.45%2099.0%2C17.73%20102.0%2C17.06%20105.0%2C16.46%20108.0%2C15.95%20111.0%2C15.54%20114.0%2C15.24%20117.0%2C15.06%20120.0%2C15.00%22%20fill%3D%22none%22%20stroke%3D%22%23000%22%20stroke-width%3D%220.6%22/%3E%3C/svg%3E") 0 0 / 120px 20px repeat;
    opacity: 0.32;
  }
  @media (max-width: 980px) {
    .cert {
      grid-template-columns: 1fr;
      grid-template-areas: "title" "seal" "fields";
    }
    .title,
    .fields {
      border-right: 0;
    }
    .seal {
      border-bottom: 1px solid var(--rule-strong);
    }
  }
  @media (max-width: 640px) {
    .fields {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .f.wide,
    .f.wide2 {
      grid-column: 1 / -1;
      border-bottom: 1px solid var(--rule);
    }
  }
</style>
