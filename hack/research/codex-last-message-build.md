Built the QShift guest runner, SSH/SCP harness, verdict engine, and session-client example with its one-edge mutation. The verdict engine checks all five obligations.

**21 tests passed.** The synthetic CLI replay returned equivalent for the baseline and flagged the mutation because QPLMS kept client PID `4123`.

Native QNX validation remains pending. The guest must confirm SDP version discovery, SLM shutdown, and named-instance QPLMS control and cleanup. I recorded those checks and the test results in the [Codex build report](<E:/Codex Projects/QNX/hack/COLLAB.md>).