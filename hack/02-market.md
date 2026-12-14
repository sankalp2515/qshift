# Stage 2: Market and why now (14 Dec 2026, autopilot)

Raw evidence: `research/market-analyst.md`. All figures come with sources there.

## In plain words
QNX is growing fast, and it's growing by pulling in software written for Linux: AI models, robotics stacks, open-source libraries. Every one of those has to be ported, and each port can quietly behave differently. So the number of people who need "is my port correct?" grows with QNX itself.

## Why now (strongest first)
1. **QNX is growing, and growth means porting.** The royalty backlog passed **$1.2B on 20 Oct 2026** (up from about $950M in February). FY27 revenue guidance is $315–325M (FY26: $268M). Growth is attributed to SDP 8.0 adoption and to AI, robotics and ADAS wins, including Hailo-8 AI accelerator support on SDP 8.0 ([SEC 8-K, Q2 FY27](https://www.sec.gov/Archives/edgar/data/0001070235/000107023526000112/q2fy27ex-991.htm)).
2. **QNX is deliberately importing the Linux ecosystem.** QNX Everywhere grew from 12,000+ licences (Jan 2026) to **30K+ downloads, 10K+ learners, 120+ academic partners and 2.5K open-source ports** ([QNX Everywhere](https://qnx.software/en/developers/get-started/qnx-everywhere), page read 14 Dec 2026). QNX's own GitHub org has 266 port repos, and ports land weekly (17 PRs on 9–12 Dec 2026).
3. **AI on QNX makes silent numeric errors dangerous.** ONNX Runtime, PyTorch, TensorFlow, XNNPACK and OpenBLAS are all in `qnx-ports`. The #355 bug made an ONNX model's outputs differ by up to 7.0 with no error. In a vehicle or robot, a wrong number with no error is a safety problem, not a crash you notice.
4. **SDP 8.0.x moves fast.** 8.0.5 (25 Jun 2026) is a new baseline that can't be patched onto older 8.0.x, so every port must be rebuilt and re-trusted on each baseline ([8.0.5 release notes](https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.5_prod_release_notes/8.0.5_rn.html)).

## Size (from `calc.py size`; units = developers porting third-party code to QNX 8)
```
TOP-DOWN  licence_downloads 30000 × active_share 0.2 × ports_thirdparty_code 0.5 → 3.00k
BOTTOM-UP customer_orgs 1000 × porting_engineers_per_org 4                       → 4.00k
GAP 0.8× (within 3×). RANGE bear 2.00k · base 4.00k · bull 8.00k
```
Every input except the 30K downloads is an assumption: QNX publishes no customer count or activity data. Present it on stage as **"thousands of developers, growing with every port"**, never as one precise number.

Value per user (estimate, formula shown): if one silent-divergence incident costs about 5 engineer-days (the #355 timeline) and a porting team hits 2 a year, that's 10 days a year. At an assumed $800 a day loaded cost, the value is 10 × 800 = **$8,000 per porting engineer per year**, before the cost of a wrong number reaching a product. Illustrative only.

## Who benefits (for the Impact criterion)
- **QNX itself:** every port that is trusted is more ecosystem. The judges include the people who run this program.
- **Product teams:** Tier 1s shipping AI or robotics libraries on QNX need evidence a port is correct before safety review. The 2024 BlackBerry survey (n=1,000) says 61% of developers under safety standards find compliance very hard.
- **Community porters:** a rerunnable parity report makes PR review faster for qnx-ports maintainers.

## Gate 2: GO (auto)
There's a clear "why now" (growth through imported Linux code, and AI making silent errors costly). The range is small in headcount but strategic for QNX. Weakest point: the size rests on assumptions, so we present it as a range and lead with ecosystem impact rather than TAM.
