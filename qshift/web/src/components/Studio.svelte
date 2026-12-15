<script lang="ts">
  import { onMount } from "svelte";
  import { Api, ApiError, type JobEvent, type Mistake } from "../lib/api";
  import type { Boot, Example, Model, RunSummary } from "../lib/types";
  import Rail from "./Rail.svelte";
  import Report from "./Report.svelte";
  import Editor from "./Editor.svelte";
  import Icon from "./Icon.svelte";
  import Stamp from "./Stamp.svelte";

  let { boot, sections }: { boot: Boot; sections: { id: string; label: string; icon: "verdict" | "trace" | "ledger" | "evidence" }[] } = $props();
  const api = new Api(boot.token ?? "");

  // ---- data
  let runs = $state<RunSummary[]>([]);
  let examples = $state<Example[]>([]);
  let stages = $state<string[]>([]);
  let version = $state("");
  let loadError = $state("");

  // ---- view
  type View = { kind: "work" } | { kind: "run"; id: string; model: Model | null; error?: string };
  let view = $state<View>({ kind: "work" });

  // ---- workbench
  let slm = $state("");
  let name = $state("slm.xml");
  let plms = $state("");
  let plmsGenerated = $state("");
  let plmsEdited = $derived(plms !== plmsGenerated);
  let conv = $state<(Model & { mistakes: Mistake[] }) | null>(null);
  let convError = $state("");
  let converting = $state(false);
  let guest = $state(boot.guest ?? "");
  let op = $state("restart");
  let target = $state("server");
  let label = $state("");
  let mistakeNote = $state("");

  // ---- job
  type Job = { id: string; events: JobEvent[]; started: number; done: boolean; error?: string; run?: string };
  let job = $state<Job | null>(null);
  let now = $state(Date.now());

  onMount(() => {
    (async () => {
      try {
        const [info, ex, rs] = await Promise.all([api.info(), api.examples(), api.runs()]);
        version = info.version;
        stages = info.stages;
        guest ||= info.guest;
        examples = ex;
        runs = rs;
        if (ex[0]) loadExample(ex[0]);
      } catch (e) {
        loadError = e instanceof Error ? e.message : String(e);
      }
    })();
    const t = setInterval(() => (now = Date.now()), 250);
    return () => clearInterval(t);
  });

  function loadExample(ex: Example) {
    name = `${ex.id}/slm.xml`;
    slm = ex.slm;
    label = "";
    mistakeNote = "";
    plms = "";
    plmsGenerated = "";
  }

  async function onFile(e: Event) {
    const f = (e.currentTarget as HTMLInputElement).files?.[0];
    if (!f) return;
    slm = await f.text();
    name = f.name;
    plms = "";
    plmsGenerated = "";
    mistakeNote = "";
  }

  // convert on change (debounced); keep a hand-edited QPLMS config
  let timer: ReturnType<typeof setTimeout> | undefined;
  $effect(() => {
    const text = slm;
    const t = target;
    const o = op;
    clearTimeout(timer);
    if (!text.trim()) return;
    timer = setTimeout(async () => {
      converting = true;
      try {
        const keep = plmsEdited ? plms : null;
        const m = await api.convert({ slm: text, name, plms: keep, op: o, target: t });
        conv = m;
        convError = "";
        plmsGenerated = m.source.plms_generated;
        if (!keep) plms = m.source.plms_generated;
        if (!m.components.includes(target)) target = m.components[0] ?? "server";
      } catch (e) {
        convError = e instanceof ApiError ? e.message : String(e);
      } finally {
        converting = false;
      }
    }, 350);
  });

  async function applyMistake(mk: Mistake) {
    try {
      const r = await api.mistake(plms, mk.id);
      plms = r.plms;
      mistakeNote = mk.why;
      label = label || "with a migration mistake";
    } catch (e) {
      mistakeNote = e instanceof Error ? e.message : String(e);
    }
  }

  async function verify() {
    if (!conv || job?.done === false) return;
    const started = Date.now();
    try {
      const r = await api.verify({ slm, plms, name, guest, op, target, label: label || (plmsEdited ? "edited" : "generated") });
      job = { id: r.job, events: [], started, done: false };
      api.events(r.job, (ev) => {
        if (!job) return;
        job.events = [...job.events, ev];
        if (ev.kind === "result") {
          job.done = true;
          job.run = ev.run;
          refreshRuns().then(() => {
            if (ev.run) openRun(ev.run);
          });
        } else if (ev.kind === "error") {
          job.done = true;
          job.error = ev.message;
        }
      });
    } catch (e) {
      job = { id: "", events: [], started, done: true, error: e instanceof Error ? e.message : String(e) };
    }
  }

  async function refreshRuns() {
    try {
      runs = await api.runs();
    } catch {
      /* keep the old list */
    }
  }

  async function openRun(id: string) {
    view = { kind: "run", id, model: null };
    try {
      const m = await api.run(id);
      view = { kind: "run", id, model: m };
      window.scrollTo({ top: 0 });
    } catch (e) {
      view = { kind: "run", id, model: null, error: e instanceof Error ? e.message : String(e) };
    }
  }

  const reached = $derived(new Set(job?.events.filter((e) => e.kind === "stage").map((e) => e.stage!) ?? []));
  const lastStage = $derived(job?.events.filter((e) => e.kind === "stage").at(-1));
  const streamed = $derived(stages.some((s) => s !== "done" && reached.has(s)));
  let doneAt = $state(0);
  $effect(() => {
    if (job?.done && !doneAt) doneAt = Date.now();
    if (job && !job.done) doneAt = 0;
  });
  const elapsed = $derived(job ? Math.max(0, ((job.done ? doneAt || now : now) - job.started) / 1000) : 0);
  const STAGE_LABEL: Record<string, string> = {
    connect: "Connect to the guest",
    upload: "Upload probe and both configs",
    "slm.start": "Start SLM",
    "slm.ready": "SLM: components up",
    "slm.op": "SLM: perform the operation",
    "slm.collect": "SLM: collect trace",
    "slm.stop": "SLM: shut down",
    "plms.start": "Start QPLMS",
    "plms.ready": "QPLMS: components up",
    "plms.op": "QPLMS: perform the operation",
    "plms.collect": "QPLMS: collect trace",
    "plms.stop": "QPLMS: shut down",
    download: "Download evidence",
    done: "Judge the traces",
  };
  const verdictWord = (eq: boolean | null) => (eq === true ? "Equivalent" : eq === false ? "Not equivalent" : "Unverified");
</script>

<div class="shell">
  <Rail sections={view.kind === "run" ? sections : []} subtitle="Studio · SLM → QPLMS" version={version || "…"}>
    {#if view.kind === "run" && view.model}
      <a class="ministamp" href="#verdict" aria-label="Back to the verdict"><Stamp model={view.model} size="mini" /></a>
    {/if}
    <div class="group">
      <button class="newbtn" class:on={view.kind === "work"} onclick={() => (view = { kind: "work" })}>
        <Icon name="plus" />New migration
      </button>
    </div>
    <div class="group runs">
      <div class="runs-head">
        <span class="label">Runs</span>
        <button class="iconbtn" onclick={refreshRuns} aria-label="Refresh runs"><Icon name="refresh" size={14} /></button>
      </div>
      {#if runs.length}
        <ul>
          {#each runs as r (r.id)}
            <li>
              <button class="run" class:on={view.kind === "run" && view.id === r.id} onclick={() => openRun(r.id)}>
                <span class="sq {r.equivalent === true ? 'ok' : r.equivalent === false ? 'bad' : 'none'}" aria-hidden="true"></span>
                <span class="rmain">
                  <span class="rname">{r.label}</span>
                  <span class="rsub">{verdictWord(r.equivalent)}{r.failing.length ? ` · ${r.failing.join(" ")}` : ""}{r.synthetic ? " · synthetic" : ""}</span>
                </span>
              </button>
            </li>
          {/each}
        </ul>
      {:else}
        <p class="norun">No runs yet. Verify a config on your guest and it appears here.</p>
      {/if}
    </div>
  </Rail>

  <main id="main">
    {#if loadError}
      <div class="page"><p class="err" role="alert"><Icon name="alert" /> Studio could not load: {loadError}</p></div>
    {:else if view.kind === "run"}
      {#if view.model}
        <div class="runbar no-print">
          <button class="btn quiet" onclick={() => (view = { kind: "work" })}><Icon name="prev" />Workbench</button>
          <a class="btn" href={api.reportUrl(view.id)} download><Icon name="download" />Download report</a>
        </div>
        {#key view.id}<Report model={view.model} />{/key}
      {:else if view.error}
        <div class="page"><p class="err" role="alert"><Icon name="alert" /> {view.error}</p></div>
      {:else}
        <div class="page"><div class="skeleton" aria-busy="true" aria-label="Loading run"></div></div>
      {/if}
    {:else}
      <div class="page work">
        <header class="workhead">
          <h1>New migration</h1>
          <p>Start from your SLM config. QShift writes the QPLMS config beside it; edit either side, then verify both on your QNX guest.</p>
        </header>

        <div class="source">
          <label class="lbl" for="example">Start from</label>
          <select id="example" onchange={(e) => { const ex = examples.find((x) => x.id === (e.currentTarget as HTMLSelectElement).value); if (ex) loadExample(ex); }}>
            {#each examples as ex}<option value={ex.id}>{ex.name}</option>{/each}
          </select>
          <label class="btn file"><Icon name="folder" />Open SLM file…<input type="file" accept=".xml,text/xml" onchange={onFile} /></label>
          <span class="srcname mono">{name}</span>
        </div>

        <section class="verify" aria-labelledby="v-h">
          <div class="edhead"><h2 id="v-h">Verify on a QNX target</h2><span class="state">runs both configs on the guest</span></div>
          <div class="vform">
            <div class="fld"><label class="lbl" for="guest">Guest</label><input id="guest" type="text" bind:value={guest} placeholder="qshift-qnx or root@host" autocomplete="off" spellcheck="false" /></div>
            <div class="fld"><label class="lbl" for="op">Operation</label>
              <select id="op" bind:value={op}><option value="restart">restart</option><option value="kill">kill (crash)</option></select></div>
            <div class="fld"><label class="lbl" for="tgt">Component</label>
              <select id="tgt" bind:value={target}>{#each conv?.components ?? [target] as c}<option value={c}>{c}</option>{/each}</select></div>
            <div class="fld grow"><label class="lbl" for="lab">Label</label><input id="lab" type="text" bind:value={label} placeholder={plmsEdited ? "edited" : "generated"} /></div>
            <button class="btn primary go" onclick={verify} disabled={!conv || !guest || Boolean(convError) || (job !== null && !job.done)}>
              <Icon name="run" />{job && !job.done ? "Running on guest…" : "Verify on guest"}
            </button>
          </div>
          <p class="hint">Runs the same probe processes under <span class="mono">slm</span> and then <span class="mono">plms</span> on <span class="mono">{guest || "your guest"}</span>, performs <span class="mono">{op}({target})</span>, and compares what each supervisor did. Takes about a minute.</p>

          {#if job}
            <div class="job" class:failed={job.error} aria-live="polite">
              <div class="jobhead">
                <strong>{job.error ? "Run failed" : job.done ? "Run complete" : "Running on " + guest}</strong>
                <span class="mono">{elapsed.toFixed(1)} s</span>
              </div>
              {#if streamed}
                <ol class="stages">
                  {#each stages as s}
                    {@const doneS = reached.has(s) && (lastStage?.stage !== s || job.done)}
                    {@const cur = !job.done && lastStage?.stage === s}
                    <li class:done={doneS} class:cur>
                      <span class="dot" aria-hidden="true">{#if doneS}<Icon name="check" size={12} />{/if}</span>
                      {STAGE_LABEL[s] ?? s}
                    </li>
                  {/each}
                </ol>
              {:else if !job.done}
                <div class="indet" role="progressbar" aria-label="Running on guest" aria-valuemin="0" aria-valuemax="60" aria-valuenow={Math.min(60, Math.round(elapsed))} aria-valuetext="{elapsed.toFixed(0)} seconds of about 60"><span style="transform: scaleX({Math.min(0.95, elapsed / 60)})"></span></div>
                <p class="muted">{lastStage?.detail ?? "Starting…"}</p>
              {/if}
              {#if job.error}
                <p class="err" role="alert"><Icon name="alert" /> {job.error}</p>
                <p class="muted">No trace was collected, so there is no verdict. Check that the guest is running (<span class="mono">ssh {guest} true</span>), or open a saved run from the list.</p>
              {/if}
            </div>
          {/if}
        </section>

        <div class="editors">
          <section class="ed">
            <div class="edhead">
              <h2>SLM config</h2>
              <span class="state">{converting ? "Converting…" : convError ? "Not valid" : conv ? `${conv.components.length} components` : ""}</span>
            </div>
            <Editor id="slm-ed" label="SLM config (XML)" bind:value={slm} invalid={Boolean(convError)} describedby={convError ? "slm-err" : undefined} />
            {#if convError}<p class="err" id="slm-err" role="alert"><Icon name="alert" /> {convError}</p>{/if}
          </section>
          <section class="ed">
            <div class="edhead">
              <h2>QPLMS config</h2>
              <span class="state" class:edited={plmsEdited}>{plmsEdited ? "Edited by hand" : "Generated"}</span>
              {#if plmsEdited}<button class="btn quiet sm" onclick={() => { plms = plmsGenerated; mistakeNote = ""; if (label === "with a migration mistake") label = ""; }}><Icon name="refresh" />Reset to generated</button>{/if}
            </div>
            <Editor id="plms-ed" label="QPLMS config" bind:value={plms} />
            {#if conv?.mistakes?.length}
              <div class="mistakes">
                <span class="lbl">Try a typical migration mistake</span>
                {#each conv.mistakes as mk}
                  <button class="btn sm" onclick={() => applyMistake(mk)}><Icon name="bolt" />{mk.title}</button>
                {/each}
                {#if mistakeNote}<p class="note">{mistakeNote}</p>{/if}
              </div>
            {/if}
          </section>
        </div>

        {#if conv}
          <section class="preview" aria-labelledby="ob-h">
            <div class="edhead"><h2 id="ob-h">What the target run will check</h2><span class="state">derived from the SLM config only</span></div>
            <ol class="obs">
              {#each conv.obligations as o}
                <li><span class="id">{o.id}</span><span>{o.text}</span><span class="mono muted">SLM line {o.from_slm_line}</span></li>
              {/each}
            </ol>
            <p class="counts">
              Mapping: <strong class="ok">{conv.counts.EXACT} exact</strong> · <strong class="chg">{conv.counts.CHANGED} changed</strong> · <strong class:bad={conv.counts.UNSUPPORTED > 0}>{conv.counts.UNSUPPORTED} unsupported</strong>
              {#if conv.lint.length} · {conv.lint.length} QPLMS behaviour {conv.lint.length === 1 ? "note" : "notes"}{/if}
            </p>
          </section>
        {/if}

      </div>
    {/if}
  </main>
</div>

<style>
  .shell {
    display: grid;
    grid-template-columns: 248px minmax(0, 1fr);
    min-height: 100vh;
    background: linear-gradient(to right, var(--teal) 248px, transparent 248px);
  }
  main {
    min-width: 0;
  }
  .group {
    display: grid;
    gap: 6px;
  }
  .ministamp {
    display: block;
    background: var(--sheet);
    padding: 10px 12px;
    border-radius: var(--radius);
    text-decoration: none;
  }
  .label,
  .lbl {
    font-size: 0.8125rem;
    font-weight: 500;
  }
  .label {
    color: var(--on-teal-2);
    padding: 0 8px;
  }
  .lbl {
    color: var(--ink-3);
  }
  .newbtn {
    display: flex;
    align-items: center;
    gap: 10px;
    border: 1px solid color-mix(in srgb, var(--on-teal) 30%, transparent);
    background: transparent;
    color: var(--on-teal);
    padding: 8px 10px;
    border-radius: var(--radius);
    font-weight: 700;
    font-size: var(--t-sm);
    cursor: pointer;
  }
  .newbtn:hover,
  .newbtn.on {
    background: color-mix(in srgb, var(--on-teal) 14%, transparent);
  }
  .runs-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .iconbtn {
    border: 0;
    background: transparent;
    color: var(--on-teal-2);
    padding: 4px;
    border-radius: var(--radius);
    cursor: pointer;
    display: inline-flex;
  }
  .iconbtn:hover {
    color: var(--on-teal);
    background: color-mix(in srgb, var(--on-teal) 10%, transparent);
  }
  .runs ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 1px;
  }
  .run {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    width: 100%;
    text-align: left;
    border: 0;
    background: transparent;
    color: var(--on-teal);
    padding: 7px 8px;
    border-radius: var(--radius);
    cursor: pointer;
  }
  .run:hover {
    background: color-mix(in srgb, var(--on-teal) 9%, transparent);
  }
  .run.on {
    background: color-mix(in srgb, var(--on-teal) 16%, transparent);
  }
  .sq {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    margin-top: 5px;
    flex: none;
    border: 1.5px solid var(--on-teal);
  }
  .sq.ok {
    background: var(--on-teal-ok);
    border-color: var(--on-teal-ok);
  }
  .sq.bad {
    background: var(--on-teal-bad);
    border-color: var(--on-teal-bad);
  }
  .rmain {
    display: grid;
    min-width: 0;
  }
  .rname {
    font-size: var(--t-sm);
    font-weight: 600;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .rsub {
    font-size: 0.75rem;
    color: var(--on-teal-2);
  }
  .norun {
    font-size: 0.75rem;
    color: var(--on-teal-2);
    padding: 0 8px;
  }
  .page {
    padding: var(--s6);
    max-width: 1480px;
  }
  .work {
    display: grid;
    gap: var(--s5);
  }
  .workhead {
    display: grid;
    gap: 6px;
  }
  .workhead h1 {
    font-size: var(--t-2xl);
  }
  .workhead p {
    color: var(--ink-2);
    max-width: 75ch;
  }
  .source {
    display: flex;
    flex-wrap: wrap;
    gap: var(--s3);
    align-items: center;
  }
  .file {
    position: relative;
    overflow: hidden;
  }
  .file input {
    position: absolute;
    inset: 0;
    opacity: 0;
    cursor: pointer;
  }
  .file:focus-within {
    outline: 2px solid var(--focus);
    outline-offset: 2px;
  }
  .srcname {
    color: var(--ink-3);
    font-size: var(--t-xs);
  }
  .editors {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--s4);
  }
  .ed {
    display: grid;
    grid-template-rows: auto minmax(360px, 52vh) auto;
    align-content: start;
    gap: var(--s2);
    min-width: 0;
  }
  .edhead {
    display: flex;
    align-items: baseline;
    gap: var(--s3);
    flex-wrap: wrap;
    border-top: 2px solid var(--ink);
    padding-top: var(--s2);
  }
  h2 {
    font-size: var(--t-lg);
  }
  .state {
    font-size: var(--t-xs);
    color: var(--ink-3);
  }
  .state.edited {
    color: var(--warn);
    font-weight: 700;
  }
  .sm {
    min-height: 26px;
    font-size: var(--t-xs);
  }
  .edhead .sm {
    margin-left: auto;
  }
  .mistakes {
    display: flex;
    flex-wrap: wrap;
    gap: var(--s2);
    align-items: center;
  }
  .mistakes .lbl {
    flex-basis: 100%;
  }
  .note {
    flex-basis: 100%;
    font-size: var(--t-sm);
    color: var(--warn);
  }
  .err {
    display: flex;
    gap: 6px;
    align-items: flex-start;
    color: var(--fail);
    font-size: var(--t-sm);
    font-weight: 600;
  }
  .err :global(svg) {
    margin-top: 2px;
    flex: none;
  }
  .preview,
  .verify {
    display: grid;
    gap: var(--s3);
  }
  .obs {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
  }
  .obs li {
    display: grid;
    grid-template-columns: 36px 1fr auto;
    gap: var(--s2);
    padding: 7px 12px;
    font-size: var(--t-sm);
  }
  .obs li + li {
    border-top: 1px solid var(--rule);
  }
  .id {
    font-weight: 700;
  }
  .muted {
    color: var(--ink-3);
    font-size: var(--t-xs);
  }
  .counts {
    font-size: var(--t-sm);
    color: var(--ink-2);
  }
  .ok {
    color: var(--pass);
  }
  .chg {
    color: var(--warn);
  }
  .bad {
    color: var(--fail);
  }
  .vform {
    display: flex;
    flex-wrap: wrap;
    gap: var(--s3);
    align-items: flex-end;
  }
  .fld {
    display: grid;
    gap: 4px;
  }
  .fld input {
    width: 200px;
  }
  .fld input,
  .fld select {
    height: 34px;
  }
  .fld .lbl {
    line-height: 1.2;
  }
  .fld.grow input {
    width: 100%;
  }
  .fld.grow {
    flex: 1 1 180px;
  }
  .go {
    min-height: 34px;
  }
  .hint {
    font-size: var(--t-sm);
    color: var(--ink-2);
    max-width: 90ch;
  }
  .job {
    border: 1px solid var(--rule-strong);
    background: var(--sheet);
    padding: var(--s4);
    display: grid;
    gap: var(--s3);
  }
  .job.failed {
    border-color: var(--fail);
  }
  .jobhead {
    display: flex;
    justify-content: space-between;
  }
  .stages {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
    gap: 6px var(--s4);
    font-size: var(--t-sm);
    color: var(--ink-3);
  }
  .stages li {
    display: flex;
    gap: 8px;
    align-items: center;
  }
  .stages li.done {
    color: var(--ink);
  }
  .stages li.cur {
    color: var(--ink);
    font-weight: 700;
  }
  .dot {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    border: 1.5px solid var(--rule-strong);
    display: grid;
    place-items: center;
    flex: none;
  }
  .done .dot {
    background: var(--pass);
    border-color: var(--pass);
    color: var(--sheet);
  }
  .cur .dot {
    border-color: var(--focus);
    border-top-color: transparent;
    animation: spin 900ms linear infinite;
  }
  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }
  .indet {
    height: 4px;
    background: var(--tint);
    overflow: hidden;
    border-radius: 2px;
  }
  .indet span {
    display: block;
    height: 100%;
    background: var(--teal-2);
    transform-origin: left center;
    transition: transform 250ms linear;
  }
  .runbar {
    display: flex;
    justify-content: space-between;
    padding: var(--s4) var(--s6) 0;
    max-width: 1480px;
  }
  .skeleton {
    height: 220px;
    background: linear-gradient(90deg, var(--tint), var(--paper-2), var(--tint));
    background-size: 200% 100%;
    animation: shimmer 1.2s linear infinite;
  }
  @keyframes shimmer {
    to {
      background-position: -200% 0;
    }
  }
  @media (max-width: 1100px) {
    .editors {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 900px) {
    .ministamp {
      display: none !important;
    }
    .shell {
      grid-template-columns: 1fr;
      background: none;
    }
    .page {
      padding: var(--s4) var(--s3);
    }
  }
</style>
