<script lang="ts">
  // One stroke icon family (24px grid, 1.75 stroke, round joins), authored for QShift.
  type Name =
    | "play" | "pause" | "prev" | "next" | "first" | "last" | "download" | "sun" | "moon" | "auto"
    | "check" | "x" | "minus" | "alert" | "file" | "link" | "seal" | "list" | "trace" | "ledger"
    | "evidence" | "verdict" | "plus" | "refresh" | "run" | "folder" | "bolt" | "copy" | "chevron" | "external";
  let { name, size = 16, label = "" }: { name: Name; size?: number; label?: string } = $props();
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 24 24"
  fill="none"
  stroke="currentColor"
  stroke-width="1.75"
  stroke-linecap="round"
  stroke-linejoin="round"
  role={label ? "img" : undefined}
  aria-label={label || undefined}
  aria-hidden={label ? undefined : "true"}
  focusable="false"
>
  {#if name === "play"}<path d="M7 5.5v13l11-6.5z" />
  {:else if name === "pause"}<path d="M8 5v14M16 5v14" />
  {:else if name === "prev"}<path d="M15 6l-6 6 6 6" />
  {:else if name === "next"}<path d="M9 6l6 6-6 6" />
  {:else if name === "first"}<path d="M17 6l-6 6 6 6M7 6v12" />
  {:else if name === "last"}<path d="M7 6l6 6-6 6M17 6v12" />
  {:else if name === "download"}<path d="M12 4v11m-4.5-4.5L12 15l4.5-4.5M5 19.5h14" />
  {:else if name === "sun"}<circle cx="12" cy="12" r="3.5" /><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4" />
  {:else if name === "moon"}<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z" />
  {:else if name === "auto"}<circle cx="12" cy="12" r="8" /><path d="M12 4v16" /><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor" stroke="none" />
  {:else if name === "check"}<path d="M5 12.5l4.5 4.5L19 7.5" />
  {:else if name === "x"}<path d="M6.5 6.5l11 11M17.5 6.5l-11 11" />
  {:else if name === "minus"}<path d="M6 12h12" />
  {:else if name === "alert"}<path d="M12 4l9 16H3z" /><path d="M12 10v4M12 17.2v.1" />
  {:else if name === "file"}<path d="M6 3.5h8l4 4V20.5H6z" /><path d="M14 3.5v4h4M9 12h6M9 15.5h6" />
  {:else if name === "link"}<path d="M10 14l4-4M9 7.5l1.5-1.5a3.5 3.5 0 0 1 5 5L14 12.5M10 11.5L8.5 13a3.5 3.5 0 0 0 5 5L15 16.5" />
  {:else if name === "seal"}<circle cx="12" cy="10" r="5.5" /><path d="M9 14.8L8 21l4-2 4 2-1-6.2" /><path d="M9.8 10l1.6 1.6 3-3.2" />
  {:else if name === "list"}<path d="M9 6.5h11M9 12h11M9 17.5h11M4.5 6.5h.01M4.5 12h.01M4.5 17.5h.01" />
  {:else if name === "trace"}<path d="M3 7h18M3 12h18M3 17h18" stroke-opacity=".35" /><path d="M5 7l5 5 4-5 5 10" />
  {:else if name === "ledger"}<path d="M4 5h7v14H4zM13 5h7v14h-7z" /><path d="M11 9h2M11 15h2" />
  {:else if name === "evidence"}<path d="M4 6.5h16v13H4z" /><path d="M8 4v5M16 4v5M8 13h8M8 16.5h5" />
  {:else if name === "verdict"}<rect x="4" y="5" width="16" height="11" rx="1" transform="rotate(-4 12 10.5)" /><path d="M8 10.5h8M8 13.5h5" transform="rotate(-4 12 10.5)" /><path d="M6 20.5h12" />
  {:else if name === "plus"}<path d="M12 5v14M5 12h14" />
  {:else if name === "refresh"}<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4.5v4h-4" />
  {:else if name === "run"}<path d="M5 12h11M12 7l5 5-5 5" /><path d="M20 5v14" />
  {:else if name === "folder"}<path d="M3.5 7.5V18.5h17V9H12L10 6.5H3.5z" />
  {:else if name === "bolt"}<path d="M13 3L5 13.5h6L10 21l8-10.5h-6z" />
  {:else if name === "copy"}<rect x="8.5" y="8.5" width="11" height="11" rx="1" /><path d="M5.5 15.5h-1v-11h11v1" />
  {:else if name === "chevron"}<path d="M7 10l5 5 5-5" />
  {:else if name === "external"}<path d="M14 4.5h5.5V10M19.5 4.5l-8 8M17 14v5.5H4.5V7H10" />
  {/if}
</svg>
