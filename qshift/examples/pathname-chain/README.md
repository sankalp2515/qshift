# Three-level chain with pathname readiness

`driver` creates `driver.ready`. The session-dependent `server` starts after
the driver is ready and creates `server.ready`, which gates the session
`client`. Restarting the driver exercises recovery through both edges.

On QNX 8.0, the generated QPLMS config matched SLM on all nine checks. Both
stopped client → server → driver, then started driver → server → client.
`mutate.sh` changes the server's dependency on the driver to stateless. In
that run QPLMS restarted the driver and kept both dependent PIDs alive,
failing O4–O9.

Run these commands from the `qshift` directory.

```sh
python -m qshift convert examples/pathname-chain/slm.xml -o chain.cfg
sh examples/pathname-chain/mutate.sh chain.cfg
python -m qshift verify examples/pathname-chain/slm.xml --target driver --replay evidence/real-pathname-chain-baseline
python -m qshift verify examples/pathname-chain/slm.xml --target driver --replay evidence/real-pathname-chain-mutated --plms evidence/real-pathname-chain-mutated/plms/config.cfg
```
