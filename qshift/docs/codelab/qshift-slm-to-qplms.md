id: qshift-slm-to-qplms
title: Migrate an SLM Config to QPLMS on QNX 8.0 and Prove It Recovers the Same Way
summary: Convert a System Launch and Monitor (SLM) startup config to the QNX Process Launch and Monitor Service (QPLMS), then run both on a QNX 8.0 target and check, process by process, that a restart is handled the same way.
categories: Developer Tools
tags: intermediate, qplms, slm, migration, testing
platforms: QNX 8.0 x86_64 (VirtualBox, QEMU or VMware guest)
published: 2026-12-15
featured: false
status: draft
authors: QShift team
feedback_link: https://github.com/qnx/codelabs/issues

# Migrate an SLM Config to QPLMS on QNX 8.0 and Prove It Recovers the Same Way

## Overview
Duration: 2:00

QNX SDP 8.0 ships two supervisors that start your processes and bring them back when something goes wrong:

- **SLM** (`slm`, `slmctl`), the System Launch and Monitor, configured in XML.
- **QPLMS** (`plms`, `plmsctrl`), the Process Launch and Monitor Service, configured in its own text format and built for safety-certified systems.

Moving a system from SLM to QPLMS means rewriting every component and every dependency. A config that QPLMS accepts can still behave differently: one wrong word in a dependency and a client keeps talking to a server process that no longer exists. `plms -d` won't catch it, because the config is valid.

In this codelab you will use **QShift**, an open-source host tool, to:

1. convert an SLM config to QPLMS, with every line traced back to its SLM source;
2. list what the SLM config promises about recovery;
3. make the most common migration mistake and watch QShift catch it from real QNX traces;
4. run the same check live on your own QNX 8.0 guest.

### What you'll learn
- How SLM and QPLMS express start order and dependencies, and where they differ.
- What `session` and `stateless` dependencies do when the prerequisite restarts.
- How to read process traces from both supervisors to judge a migration.

### What you'll need
- Python 3.10 or newer (standard library only) and `git`.
- For steps 2 to 7: nothing else. Real traces from a QNX 8.0 guest ship with QShift.
- For step 8: QNX SDP 8.0 with the `qplms` and `qplms.utils` packages (a free non-commercial QNX licence works), and VirtualBox 7, QEMU or VMware to run a QNX 8.0 x86_64 guest.

## Get QShift and replay a real QNX run
Duration: 3:00

Clone the repository and go to the `qshift` folder. Every command in this codelab runs from there.

```sh
git clone https://github.com/sankalp2515/qshift.git
cd qshift/qshift
python -m qshift --help
```

QShift ships evidence recorded on a QNX 8.0 guest. Replay the first bundle:

```sh
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-baseline
```

```
QShift verify  replaying evidence\real-baseline
  target: QNX qshift 8.0.0 2026/10/30-09:10:05EDT x86pc x86_64
       obligation                                                     SLM      QPLMS
  O1   server starts before client                                    PASS     PASS
  O2   server starts before control                                   PASS     PASS
  O3   server comes back with a new process after restart(server)     PASS     PASS
  O4   client receives TERM before server (session dependency)        PASS     PASS
  O5   client comes back with a new process                           PASS     PASS
  O6   client starts again only after server is back                  PASS     PASS
  O7   control keeps its process: stateless dependency on server      PASS     PASS
  EQUIVALENT: the migrated QPLMS config recovers the same way as the SLM original
```

The `target:` line is the `uname -a` of the QNX machine that produced the traces. Each bundle's `run.json` also records the tool paths, the SDP package versions and a SHA-256 for every captured file, so you can check where the evidence came from. The exit code is `0` for EQUIVALENT, `2` for NOT EQUIVALENT and `3` when no trace was captured, so the same command works in CI.

The rest of this codelab explains what those seven lines mean and how QShift got them.

## Read the SLM config
Duration: 4:00

Open `examples/session-client/slm.xml`. It describes three components:

```xml
<SLM:component name="server">
    <SLM:command>/bin/sh</SLM:command>
    <SLM:args>@FIXTURE@ server @TRACE@ @READY@</SLM:args>
    <SLM:waitfor wait="pathname" polltime="100:5000">@FIXTURE_DIR@/server.ready</SLM:waitfor>
    <SLM:stop stop="signal" timeout="3000">15</SLM:stop>
</SLM:component>
<SLM:component name="client">
    <SLM:depend state="session">server</SLM:depend>
    ...
</SLM:component>
<SLM:component name="control">
    <SLM:depend state="stateless">server</SLM:depend>
    ...
</SLM:component>
```

Three things to notice:

- **`waitfor wait="pathname"`**: SLM considers `server` ready only once the file `server.ready` exists, polling every 100 ms for up to 5 s. Components that depend on `server` start only after that.
- **`state="session"`** on `client`: the client holds a session with the server (an open connection, say). If the server restarts, the client must be stopped first and started again after the new server is ready. Otherwise it keeps a dead connection.
- **`state="stateless"`** on `control`: the control process doesn't care which server process it talks to. A server restart must leave it alone.

The `@FIXTURE@`, `@TRACE@` and `@READY@` placeholders are filled in on the target with a small probe script, `fixture/probe.sh`, that stands in for a real service. It records `START` when it begins and `TERM` when its supervisor sends SIGTERM, with its QNX PID each time.

## Convert to QPLMS
Duration: 5:00

Convert the config and write the output to files you choose:

```sh
python -m qshift convert examples/session-client/slm.xml -o session.plms.cfg --ledger session.ledger.json
```

QShift prints one line per mapping, from SLM line to QPLMS line:

```
  EXACT       server       SLM:3    → QPLMS:4    component "server"
  EXACT       server       SLM:6    → QPLMS:9    waitfor_pathname("@FIXTURE_DIR@/server.ready", 100, 5000)
  EXACT       server       SLM:7    → QPLMS:12   signal = 15
  CHANGED     server       SLM:3    → QPLMS:16   repair = "RESTART", max_tries = 2, wait_time = 0
  EXACT       client       SLM:10   → QPLMS:25   "server:session"
  ...
  EXACT 15  CHANGED 3  UNSUPPORTED 0
```

Open `session.plms.cfg`. Each SLM component became a QPLMS component with `task` blocks:

```
component "server" {
    task "main" {
        command = "/bin/sh"
        args = "@FIXTURE@ server @TRACE@ @READY@"
        exec()
        waitfor_pathname("@FIXTURE_DIR@/server.ready", 100, 5000)
    }
    task "stop" {
        signal = 15
        term_timeout = 3000
    }
    task "recovery" {
        repair = "RESTART"
        max_tries = 2
        wait_time = 0
    }
    start_sequence = ["main"]
    stop_sequence = ["stop"]
}

component "client" {
    depend = ["server:session"]
    ...
}
```

Each line is marked one of three ways:

| Status | Meaning |
|---|---|
| EXACT | Same meaning in both supervisors |
| CHANGED | QPLMS can express it, but not identically. The ledger says what changed |
| UNSUPPORTED | QPLMS has no equivalent. QShift leaves a comment and you decide |

Look at the CHANGED rows in `session.ledger.json`. SLM has no `repair` element here: it restarts failed components according to its command-line options (`-r restart`, a rate limit `-R`, a back-off `-b` that grows each attempt). QPLMS needs an explicit `repair = "RESTART"` with `max_tries` and a fixed `wait_time`. QShift fills them in from SLM's defaults and says plainly that the growing back-off is lost. Every ledger row links to the QNX documentation page it follows.

Optional check on a QNX host or guest: `plms -d session.plms.cfg` is QPLMS's own dry run. It confirms the syntax. It can't tell you whether recovery behaves like SLM; the next steps do that.

## List what SLM promises
Duration: 4:00

Before running anything, QShift writes down what the SLM config promises when the server restarts:

```sh
python -m qshift obligations examples/session-client/slm.xml
```

```
  O1   started_before  server starts before client  (SLM line 10)
  O2   started_before  server starts before control  (SLM line 16)
  O3   relaunched      server comes back with a new process after restart(server)  (SLM line 3)
  O4   term_before     client receives TERM before server (session dependency)  (SLM line 10)
  O5   relaunched      client comes back with a new process  (SLM line 10)
  O6   start_after     client starts again only after server is back  (SLM line 10)
  O7   untouched       control keeps its process: stateless dependency on server  (SLM line 15)
```

These are the **obligations**. Each cites the SLM line it comes from.

They are derived from the SLM config and SLM's semantics only, never from the QPLMS config. If the converter made a mistake, the obligations don't inherit it. That is what lets QShift judge its own output.

The obligations are checked against both supervisors' traces. SLM has to pass them too. If SLM itself fails one on your target, QShift shows that, and you know to question the obligation before blaming QPLMS.

## Make the classic mistake
Duration: 6:00

The mistake we see most often when migrating by hand: a `session` dependency becomes `stateless`. The config is still valid, `plms -d` accepts it, and the system boots normally. You only see the difference when the server restarts.

Make that mistake in your converted config (`mutate.sh` is a POSIX shell script; on Windows run it from Git Bash):

```sh
sh examples/session-client/mutate.sh session.plms.cfg
```

The client's line now reads `depend = ["server:stateless"]`.

We ran exactly this config on the QNX 8.0 guest. Replay that run:

```sh
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated
```

```
  O4   client receives TERM before server (session dependency)        PASS     FAIL
  O5   client comes back with a new process                           PASS     FAIL
  O6   client starts again only after server is back                  PASS     FAIL
  O7   control keeps its process: stateless dependency on server      PASS     PASS
  NOT EQUIVALENT
   ✗ O4 term_before(client): FAIL under plms: missing old PID TERM for client
   ✗ O5 relaunched(client): FAIL under plms: kept pid 1964118051
   ✗ O6 start_after(client): FAIL under plms: missing new PID START for client
```

Exit code `2`. Now look at the raw traces QShift judged. Under SLM (`evidence/real-mutated/slm/events.tsv`):

```
START    server   1963298848
START    control  1963327523
START    client   1963327522
RESTART
TERM     client   1963327522
TERM     server   1963298848
START    server   1963560993
START    client   1963606053
```

SLM stopped the client first, then the server, started a new server, then a new client. Under QPLMS with the mistaken config (`evidence/real-mutated/plms/events.tsv`):

```
START    server   1964077089
START    control  1964118050
START    client   1964118051
RESTART
TERM     server   1964077089
START    server   1964339232
```

QPLMS replaced only the server. And `plmsctrl listall` after the restart (`plms/after.txt`) shows the client still running as PID `1964118051`, the process that held a session with a server that is gone:

```
plmsctrl:   server     STARTED   1964339232
plmsctrl:   client     STARTED   1964118051
plmsctrl:   control    STARTED   1964118050
```

(The traces also carry a fourth column with monotonic milliseconds from the QNX clock; we left it out here. The verdict rests on order and PIDs, which are the deterministic part of recovery. The times are reported for information.)

Fix it by changing `server:stateless` back to `server:session` on the client, or by converting again.

## Read the report
Duration: 3:00

The terminal output is enough for CI. For a review, write the HTML report:

```sh
python -m qshift verify examples/session-client/slm.xml --replay evidence/real-mutated --report mutated.html
```

Open `mutated.html` in a browser. It is one self-contained file with no network access, so you can attach it to a ticket. Look for:

- the verdict sentence at the top, naming the component that kept its old process;
- **Recovery scope**: both supervisors' traces on the same time axis, with a step-by-step replay of the restart;
- the **check matrix**: every obligation, PASS or FAIL per supervisor, linked to the trace lines behind it;
- the **mapping**: SLM XML and QPLMS config side by side, linked line to line by the ledger, with the line that disagrees highlighted;
- the **evidence** panel: guest `uname`, tool paths, package versions and file digests.

To browse every bundle and edit configs in a page, run `python -m qshift studio`. It listens on 127.0.0.1 only.

## Run it on your own QNX 8.0 guest
Duration: 20:00

Now produce your own evidence. You need QNX SDP 8.0 installed on the host, with the `qplms` and `qplms.utils` packages (add them in QNX Software Center if they're missing).

**1. Build a guest.** With the SDP environment active, `mkqnximage` builds a QNX 8.0 image. For VirtualBox 7 on Windows, in `cmd.exe`:

```bat
call D:\qnx800\qnxsdp-env.bat
mkdir D:\qshift-vbox && cd /d D:\qshift-vbox
mkqnximage --type=vbox --arch=x86_64 --graphics=no --cpu=2 --ram=1G --data-size=200 --hostname=qshift --ssh-ident=C:/Users/<you>/.ssh/qshift_qnx.pub --build
VBoxManage modifyvm qshift --nic1 nat --natpf1 "ssh,tcp,127.0.0.1,2222,,22"
VBoxManage startvm qshift --type headless
```

QEMU (Linux or WSL) and VMware routes are in `guest/README.md`.

**2. Install QPLMS on the guest.** The image `mkqnximage` builds has SLM but not QPLMS. `guest/put-tools.sh` copies `plms`, `plmsctrl` and `libplms.so.1` from your SDP to the guest and checks them, including a `plms -d` dry run. In Git Bash or a Linux shell:

```sh
QNX_SDP=/d/qnx800 KEY=$HOME/.ssh/qshift_qnx bash guest/put-tools.sh
```

If ssh fails with `Corrupted MAC on input` over VirtualBox NAT, add `SSH_EXTRA="-o Ciphers=aes128-ctr -o MACs=hmac-sha2-256"`.

**3. Give the guest an ssh alias.** In `~/.ssh/config`:

```
Host qshift-qnx
    HostName 127.0.0.1
    Port 2222
    User root
    IdentityFile ~/.ssh/qshift_qnx
```

The runner needs root, because `slmctl` does.

**4. Verify live.**

```sh
python -m qshift verify examples/session-client/slm.xml --guest qshift-qnx --report live.html
python -m qshift verify examples/session-client/slm.xml --guest qshift-qnx --plms session.plms.cfg --report live-mutated.html
```

The first command converts fresh and runs it. The second runs the config you broke in step 6. For each one QShift:

1. copies the configs and `fixture/guest-run.sh` to the guest over ssh;
2. starts SLM with `slm -n ... -V config.xml`, waits for all three components, captures `slmctl listall`, runs `slmctl "restart server"`, captures `listall` again and the `slog2info` log, then shuts SLM down;
3. does the same with QPLMS: `plms -d` first, then `plms -i <instance> ... config.cfg`, `plmsctrl -i <instance> restart server`, `listall`;
4. copies the evidence back into `evidence/<timestamp>/` and judges every obligation on both traces.

Each run takes well under a minute. The runner refuses to run on anything that isn't QNX, so a bundle can't be faked from a host.

To test a crash instead of an orderly restart, add `--op kill`. The runner then sends `kill -9` to the server's QNX PID and checks that both supervisors recover it the same way.

## Try more systems
Duration: 5:00

Two more examples ship with recorded QNX runs:

- **`examples/pathname-chain/`**: a three-level chain, `driver` → `server` → `client`, each gated on a `waitfor_pathname` file. Restarting the driver must stop client, server, driver in that order, then start them in reverse. Nine obligations.

  ```sh
  python -m qshift verify examples/pathname-chain/slm.xml --target driver --replay evidence/real-pathname-chain-mutated --plms evidence/real-pathname-chain-mutated/plms/config.cfg
  ```

  With the server's dependency made stateless, QPLMS restarts the driver and keeps both dependent PIDs: O4 to O9 fail.

- **`examples/repair-backoff/`**: an SLM repair back-off mapped to QPLMS, tested with `--op kill`. The mutated config sets the server's repair to NONE, and QPLMS leaves the server dead.

Each example's README gives the exact commands.

To check your own system, point `convert`, `obligations` and `verify` at your SLM XML. Read every CHANGED and UNSUPPORTED row in the ledger before you trust the output.

## Optional: let an AI agent repair a config
Duration: 5:00

`qshift mcp` serves QShift's tools to an AI coding agent over MCP (stdio): convert, list obligations, diagnose a failed run, list runs, and verify on the guest. The `.mcp.json` in the `qshift` folder registers it for Claude Code.

```sh
python -m qshift mcp --guest qshift-qnx --evidence evidence
```

The agent can propose a config. Only the QNX traces decide whether it is equivalent: no tool lets the agent set a verdict, the guest is fixed when the server starts, and each submitted config is stored with the agent's rationale, which the report shows under "Config author". `scripts/agent-demo/` contains a hand-migrated config with two swapped dependencies and the transcript of a real agent run that found and fixed both.

## Wrap-up
Duration: 1:00

You converted an SLM config to QPLMS, wrote down what SLM promises about recovery, and checked both supervisors against those promises with traces from QNX 8.0. One wrong dependency word, invisible to a syntax check, showed up as a client process that QPLMS never restarted.

What QShift does **not** do:

- It doesn't pass or fail on timing. Recovery times come from the QNX clock and are reported, but a virtual machine is not a real-time measurement environment, so the verdict rests on order, PIDs and liveness.
- Its output is migration regression evidence, not a safety-certification artefact.
- The probe processes stand in for real services. The supervisors and the OS are real.

### Further reading
- [SLM](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html) in the QNX 8.0 utilities reference
- [Configuring QPLMS](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/config_plms.html)
- [QPLMS dependencies](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/depend.html)
- [Migrating from SLM to QPLMS](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_migration_guide.html)
