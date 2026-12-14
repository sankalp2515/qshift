import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { viteSingleFile } from "vite-plugin-singlefile";

// One self-contained HTML file: report.py injects the data, Studio serves it as is.
export default defineConfig({
  plugins: [svelte(), viteSingleFile({ removeViteModuleLoader: true })],
  build: {
    outDir: "../qshift/ui",
    emptyOutDir: false,
    assetsInlineLimit: 100_000_000,
    cssCodeSplit: false,
    target: "es2022",
    reportCompressedSize: false,
  },
  server: { port: 5178, proxy: { "/api": "http://127.0.0.1:8765" } },
});
