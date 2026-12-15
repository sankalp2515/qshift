# Recorded evidence from a QNX 8.0 guest

The current session-client captures were recorded on 15 Dec 2026 with
monotonic timestamps and SHA-256 digests. Replay them from the `qshift`
directory.

```sh
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-baseline
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated
```

| Bundle | Operation | QPLMS config | Verdict |
|---|---|---|---|
| [real-baseline](real-baseline) | `restart(server)` | Generated from the session-client SLM XML | EQUIVALENT, exit 0 |
| [real-mutated](real-mutated) | `restart(server)` | Client edge changed to `server:stateless` | NOT EQUIVALENT, exit 2. QPLMS fails O4–O6 |
| [real-kill-baseline](real-kill-baseline) | `kill(server)` | Generated from the session-client SLM XML | Both supervisors replace server and client and preserve the control PID |
| [real-pathname-chain-baseline](real-pathname-chain-baseline) | `restart(driver)` | Generated from the pathname-chain SLM XML | EQUIVALENT, all nine checks pass |
| [real-pathname-chain-mutated](real-pathname-chain-mutated) | `restart(driver)` | Server edge changed to `driver:stateless` | NOT EQUIVALENT, QPLMS keeps the old server and client PIDs |
| [real-repair-backoff-baseline](real-repair-backoff-baseline) | `kill(server)` | Two-second SLM repair backoff mapped to QPLMS | Both supervisors recover server and client on the first attempt |
| [real-repair-backoff-mutated](real-repair-backoff-mutated) | `kill(server)` | Server repair changed to NONE | QPLMS leaves the server dead and the client keeps its old PID |

The accepted agent repair is the pair [agent/20261215T151551Z](agent/20261215T151551Z) (the hand-migrated config, NOT EQUIVALENT: QPLMS fails O4–O7 and keeps client PID 2022662174) and [agent/20261215T151611Z](agent/20261215T151611Z) (the agent's two-line fix, EQUIVALENT 7 of 7). Its transcript is [scripts/agent-demo/transcript-accepted.jsonl](../scripts/agent-demo/transcript-accepted.jsonl). The
[pathname-chain](../examples/pathname-chain/README.md) and
[repair-backoff](../examples/repair-backoff/README.md) examples document their
configurations and mutations.

## Capture environment

- The guest reported `QNX qshift 8.0.0 2026/10/30-09:10:05EDT x86pc x86_64`. The image was built with `mkqnximage --type=vbox` and ran in VirtualBox 7.2.22 on Windows. Timestamps describe these runs on a virtualized guest.
- The host SDP at `D:\qnx800` reports SDK version 8.0.0. The QPLMS and QPLMS utils packages are 2.0.1.00009, and the SLM package is 0.0.1.00135. See `run.json.host` for the recorded values.
- Each `run.json.files` records SHA-256 digests for the files under `slm/` and `plms/`. The guest's `slog2.txt` includes SSH login messages and the test key's public fingerprint.
- `events.tsv` records monotonic milliseconds in its fourth column. For a crash, the KILL marker precedes the fixture's SIGKILL call. The original server PID and the replacement PID are recorded separately in `liveness.txt`.

For the standard restart, both supervisors stop the session client before the
server, start the client after the server returns, and preserve the stateless
control PID. With the stateless client mutation, QPLMS leaves the client
running with its original PID throughout the restart.
