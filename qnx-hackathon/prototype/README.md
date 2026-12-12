# QNX SLM Readiness Review

Compare two QNX 8.0 System Launch and Monitor configurations against one declared pathname readiness requirement. A dependency can survive a config change even when the prerequisite stops waiting for the pathname its consumer needs.

Run from this folder with Python 3.9 or newer. The three inputs are a baseline SLM XML file, candidate SLM XML file, and JSON contract.

```powershell
python review.py examples/baseline.xml examples/candidate.xml examples/contract.json
python review.py examples/baseline.xml examples/baseline.xml examples/contract.json --json
```

The first run returns 1 and reports the lost wait, XML line and dependency chain. The second returns 0 and emits a passing report. Input errors and out-of-scope structures return 2 and print INDETERMINATE. The checked-in XML is an original illustrative fixture. Its executable paths are placeholders. The host analysis runs on Windows without an SDK. Validation on a QNX 8.0 target is pending.

Run `python test_review.py` to repeat the 12 Windows checks, including the example modeled on the QNX documentation's network startup chain.

The reviewer handles a single flat `SLM:system` with component dependencies and a single supported wait per component. It treats absent waits as `none` and rejects DTDs, modules, unresolved references and cyclic dependency graphs. A pass means the configured dependency chain reaches the producer's exact pathname wait. Path availability at boot and service behavior require target evidence.

[QNX 8.0 SLM reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html)
