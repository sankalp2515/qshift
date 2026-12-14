# QPLMS restart experiment

One shell fixture represents a server, a dependent client and an always-stateless control. The same command explicitly restarts the server in each run. The client ought to receive TERM before the server with a session dependency, stay alive with a stateless dependency, and receive TERM first again once the session dependency is restored. Both dependency types require the server to start first. The shell uses a readiness file so log order at startup reflects an actual dependency checkpoint. [QNX dependency reference](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/depend.html)

## Run on a disposable QNX guest

Use a licensed QNX 8 guest with access to `plms`, `plmsctrl`, and permission to start and control a new PLMS instance. QNX introduced PLMS in SDP 8.0.5. Verify both binaries are installed on the guest before running. If provisioning from scratch, request and deploy the non-commercial license in myQNX, install the applicable SDP update through QNX Software Center, and use a reference or custom target image containing both binaries. The QEMU package documents Ubuntu 22.04 and 24.04 hosts. Its package availability and inclusion of both binaries must be confirmed in the entitled installation. [8.0.5 release notes](https://qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.5_prod_release_notes/8.0.5_rn.html) · [QNX Everywhere license](https://qnx.software/en/developers/get-started/qnx-everywhere) · [QEMU image release notes](https://www.qnx.com/developers/docs/qnxeverywhere/rel_notes.html)

Copy this directory to the guest and run it there.

```sh
command -v plms
command -v plmsctrl
sh ./run.sh --disposable-target
```

The script prints a new evidence directory under `/tmp`. Export it before shutting down the guest, together with the exact installed SDP and image package versions from QNX Software Center. Each case holds the parsed config, the control command output, before and after `listall` snapshots, process liveness checks, and the ordered fixture events before shutdown. The `RESTART` marker identifies the controller's request. The other rows are tab-separated event, component and PID. Available system logs provide corroborating evidence. [plms options](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_binary.html) · [plmsctrl options](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_ctrl.html)

To check an exported trace on any AWK-capable host, select `mode=session` for baseline and restored, and `mode=stateless` for mutated.

```sh
awk -v mode=session -f check.awk baseline/events.tsv
```

Assess a successful run using all three traces, the saved configs and the controller snapshots. The fixture covers an operator-requested restart and records whether the session client relaunches within the capture window. Its events measure ordering and PID continuity. Crash-driven recovery, elapsed recovery time, client reconnection and HAF runtime parity require independent experiments. A parser dry-run alone only checks configuration syntax.
