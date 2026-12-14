Wrote [codex-round2.md](<E:/Codex Projects/QNX/hack/research/codex-round2.md>) with the judge-by-judge red team, competitor evidence, and scores for all four criteria.

**Codex verdict r2 — AGREE H.** H scored **17/20**, C **16/20**, and G **14/20**. The recommendation depends on reproducing a real library’s wrong output on QNX 8.0 and showing that the same case passes after a targeted fix.

**Jansson** is the first demo candidate. Its rounding discrepancy is documented, but I did not verify the reproduction or build time on the x86-64 QNX guest. qport’s Linux-reference comparison remains unverified.