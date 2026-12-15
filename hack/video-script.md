# QShift video: script and shot list (B21)

Target length 2:45 (hard limit: under 3:00). English. No music, or music you own. Only QShift screens, the terminal and the VirtualBox window (no other company logos on screen). Record at 1440x900 or 1920x1080. Studio and the report open in a normal browser window.

Rule for every claim: it must be visible on screen at the moment it is said.

| Time | On screen | Voice-over (read at a calm pace) |
|---|---|---|
| 0:00–0:18 | Studio, workbench: SLM config on the left, generated QPLMS config on the right | "QNX 8 brings QPLMS, the safety-certified process launcher. Teams moving off SLM rewrite their startup config by hand. If the rewrite changes how the system recovers after a crash or restart, nothing tells you until it fails in the field." |
| 0:18–0:38 | Scroll the QPLMS editor; then the report's Conversion ledger with a row selected (both lines highlighted) | "QShift converts the SLM config and ties every QPLMS line to the SLM line it came from: exact, changed in meaning, or not expressible, with the QNX doc for each rule." |
| 0:38–0:55 | Workbench: "What the target run will check" list | "Then it derives what recovery must look like, from SLM semantics only. Not from the converted file, so the converter can't grade its own homework." |
| 0:55–1:10 | Click "Make client's dependency on server stateless", the editor shows "Edited by hand" | "Here's a one-word slip a human makes during migration: the client's dependency on the server becomes stateless." |
| 1:10–1:35 | Click "Verify on guest"; cut to the VirtualBox window with the QNX 8.0 console for 2 s; back to the progress panel | "QShift runs both configs on a real QNX 8.0 target: the same probe processes under slm, then under plms, restarts the server, and records what each supervisor actually did." |
| 1:35–2:05 | Report opens: stamp NOT EQUIVALENT; the timetable replays and the two paths part at restart(server); red rings O4 and O6 | "Not equivalent. Under SLM the client is stopped before the server and comes back after it. Under QPLMS the client is never stopped: it keeps its old session while the server restarts underneath it." |
| 2:05–2:20 | Click check O4: the detail under the chart shows the exact events.tsv lines and "Derived from SLM line 10" | "Every verdict points at evidence: the trace line, the SLM line, the raw files from the target." |
| 2:20–2:35 | Click "Reset to generated", verify again (cut the wait), stamp EQUIVALENT 7 of 7 | "With the config QShift generated, both supervisors recover the same way. Seven of seven." |
| 2:35–2:45 | Terminal: `qshift verify ... --replay evidence/real-mutated --json` showing exit code 2; then the GitHub Pages report URL | "It runs in CI too, and the real evidence ships in the repo, so anyone can replay it without a QNX licence. QShift: migrate to QPLMS, and prove your system still heals the same way." |

## Before recording
1. Guest running (`VBoxManage startvm qshift --type headless`), `ssh qshift-qnx true` works.
2. `python -m qshift studio --guest qshift-qnx` in a terminal; browser zoom 100%; theme light.
3. Run each verify once as a warm-up, so the recorded runs take about 15 s each.
4. Close other browser tabs and notifications.

## Honesty lines (keep them true)
- "Real QNX 8.0 target": the VirtualBox guest, `QNX qshift 8.0.0 ... x86_64`, shown on screen.
- "Probe processes": say probe, never "your services".
- Do not claim timing guarantees, certification, or users. Measured recovery times may be shown only with the label "VirtualBox guest, information only".
