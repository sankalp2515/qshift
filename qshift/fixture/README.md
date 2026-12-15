# QNX probe fixture

Activate the SDP environment, then build the x86-64 guest logging helper
from the repository root.

```sh
cd qshift/fixture
make
```

The host runner builds and uploads the helper automatically when `qcc` is on
`PATH`. The helper records each START and TERM in the QNX slogger2 buffer and
appends the output of `slog2info -b` for that buffer to the probe log. It
snapshots the log and TSV together before supervisor shutdown. The fourth TSV
field is monotonic milliseconds with microsecond precision, relative to the
guest clock.

Without the compiler the fixture can still collect untimed TSV rows. The live
verdict is UNVERIFIED because those rows lack a corresponding slog2 capture.
