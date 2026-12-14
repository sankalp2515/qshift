import "./styles/theme.css";
import { mount } from "svelte";
import App from "./App.svelte";
import { readBoot } from "./lib/api";
import type { Boot } from "./lib/types";

async function start() {
  // #still: no motion (stable screenshots); also honoured by prefers-reduced-motion
  if (/\bstill\b/.test(location.hash)) document.documentElement.classList.add("still");
  let boot: Boot = readBoot();
  // Dev server only: `npm run dev` then open /?sample=real-mutated (files in web/dev/).
  if (import.meta.env.DEV && !boot.model && boot.mode !== "studio") {
    const name = new URLSearchParams(location.search).get("sample") ?? "real-mutated";
    boot = (await fetch(`/dev/${name}.json`).then((r) => r.json())) as Boot;
  }
  mount(App, { target: document.getElementById("app")!, props: { boot } });
}

start();
