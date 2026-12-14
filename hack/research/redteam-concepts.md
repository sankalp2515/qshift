# Concepts for blind red team (no team scores included)

All three target the Developer Tooling & Host Tools category, must genuinely run on QNX 8.0 (QEMU or VMware guest), and are built by one human plus two AI agents in about 40 hours.

## C. Migration check from SLM to QPLMS
Reads an SLM startup XML config and converts it to a QPLMS (`plms`, new in SDP 8.0.5) config. It reports each mapping as exact, changed behaviour, or no equivalent. It then proves equivalence on a QNX guest by stopping or restarting a server under both supervisors and comparing what happens to dependent clients. Demo: a "session" vs "stateless" dependency mistake boots fine but recovers differently, and the tool catches it.
Evidence: HAF/HAM is deprecated in favour of QPLMS. The official migration guide covers HAF scenarios only. One NVIDIA DRIVE forum user could not find PLMS (25 Nov 2026). No competing entry exists. Whether `plms` ships with the free licence is unconfirmed.

## G. Startup readiness test (Codex's pick)
Extends an existing SLM config checker with a target test. It shows that a device pathname can appear (which satisfies SLM's wait) before the dependent service's first real request succeeds, and links the failure to one SLM config line, with a repaired rerun. Evidence: QNX documentation warns that waiting for `/dev/socket` does not guarantee the network is ready. About 15+ boot/SLM linters are already entered.

## H. Silent-divergence detection for QNX ports ("works on Linux, wrong on QNX")
For developers porting open-source C/C++ libraries to QNX (QNX's own qnx-ports program; QNX claims 2.5K ports and 30K+ licence downloads). It has three steps:
1. A static toolchain-hazard pass, e.g. x86 assembly using `/`, which QNX's assembler treats as a comment without `--divide`; C++ runtime mixing; known libc differences.
2. A differential run: build the same tests for Linux and QNX, run the QNX side on a QEMU guest, and diff outputs with numeric tolerance.
3. AI triage that matches each divergence to a knowledge base mined from real qnx-ports issues, proposes the fix, reruns and shows parity.
Evidence: qnx-ports issue #355 (2 Dec 2026). ONNX Runtime on QNX returned wrong numbers with no error; 3,507 of 27,931 MLAS tests failed until `-Wa,--divide` was added (fixed 11 Dec). The contributors found it by hand-comparing against Linux. Other dated December issues report a C++ runtime-mismatch crash, a deadlock before main(), and strtod rounding. There are 16 static porting scanners among entries, but none found so far compares QNX output against a Linux reference. A tonight's scan found no new live instance of the `/` bug in 10 popular libraries (one latent case in libffi).
