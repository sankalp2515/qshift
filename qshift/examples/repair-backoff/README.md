# Crash repair with a two-second backoff

The SLM server declares `<SLM:repair backoff="2">restart</SLM:repair>`.
QShift emits QPLMS `repair = "RESTART"` and `wait_time = 2000`. The harness
sends SIGKILL to the running fixture server.

In the generated run both supervisors replaced the server and its session
client, and kept the stateless control PID alive. The observed interval from
KILL to server START was 2.219 s under SLM and 2.078 s under QPLMS. These are
single observations on a virtualized guest. The verdict checks recovery
sequence and liveness. SLM increases the delay for repeated failed attempts,
while QPLMS exposes a fixed delay. This example exercises the first attempt.
[SLM repair documentation](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html) · [QPLMS wait_time documentation](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/wait_time.html)

`mutate.sh` changes the server's QPLMS repair policy to NONE. In the
mutation, QPLMS left the killed server dead and the session client kept its
original PID.

Run these commands from the `qshift` directory.

```sh
python -m qshift convert examples/repair-backoff/slm.xml -o backoff.cfg
sh examples/repair-backoff/mutate.sh backoff.cfg
python -m qshift verify examples/repair-backoff/slm.xml --op kill --replay evidence/real-repair-backoff-baseline
python -m qshift verify examples/repair-backoff/slm.xml --op kill --replay evidence/real-repair-backoff-mutated --plms evidence/real-repair-backoff-mutated/plms/config.cfg
```
