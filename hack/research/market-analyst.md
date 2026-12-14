# Market analyst: QNX Global Hackathon 2026

Researched 14 Dec 2026. Currency is USD. BlackBerry fiscal year ends 28 Feb (FY26 = Mar 2025 to Feb 2026; FY27 = Mar 2026 to Feb 2027). "Verified" = I read the page this session; "snippet" = only seen in search results.

Logistics flag: third-party listings (Internshala, grantsdatabase.org; Devpost page itself returned 403) say submissions close 15 Dec 2026 2:00 pm EST, judging and community voting 15-29 Jan 2027, winners about 4 Feb 2027, $50k pool with $10k grand prize. That is about one day from today. Confirm on https://qnx.devpost.com/.

## Why now
| Shift | Evidence | Source URL | Year |
|---|---|---|---|
| QNX business is accelerating, and backlog is at a record | Royalty backlog "exceeded $1.2 billion", up more than $250M (more than 26%) from about $950M at FY26 end, press release dated 20 Oct 2026, attributed to SDP 8.0 adoption and the first Alloy Kore win. | https://finviz.com/news/404397/blackberrys-qnx-royalty-backlog-exceeds-12-billion-increasing-more-than-250-million-in-two-quarters (verified) | Oct 2026 |
| Largest design win in QNX history | Coretura (Volvo Group + Daimler Truck JV) chose Alloy Kore; "adds over $100 million to the QNX royalty backlog". Q2 FY27 QNX revenue $80.3M, +27% YoY, record quarter. | https://www.sec.gov/Archives/edgar/data/0001070235/000107023526000112/q2fy27ex-991.htm (verified, release dated 24 Sep 2026) | Sep 2026 |
| Guidance raised, QNX FY27 revenue $315-325M | FY26 guidance was $290-307M at the April 2026 release, so the range moved up by about $25M at each end. | Q4 FY26: https://www.sec.gov/Archives/edgar/data/1070235/000107023526000029/q4fy26ex-991.htm ; Q2 FY27 link above | 2026 |
| SDP 8.0 is now the shipping baseline with a fast cadence | 8.0.5 release notes dated 25 Jun 2026; cannot be patched onto an older 8.0.x, must be installed as new baseline. New items include a Process Launcher and Monitor Service (PLMS), in-kernel pipes, Process Introspection API, GDBServer for QNX hosts, FreeBSD 14.3 networking base. Hosts: Windows 11, Ubuntu 22.04/24.04, RHEL 9. | https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.5_prod_release_notes/8.0.5_rn.html (verified) | Jun 2026 |
| Safety-certified virtualization shipped | QNX Hypervisor 8.0 for Safety announced GA 10 Mar 2026. QNX product page says pre-certified ISO 26262 ASIL D, IEC 61508 SIL 3, IEC 62304 Class C (the March press release is reported as saying SIL 4; conflict, use SIL 3 from QNX's own page). Non-safety Hypervisor 8.0 GA notes dated 20 Feb 2025. | https://qnx.software/en/software/products-and-solutions/qnx-hypervisor-and-hypervisor-for-safety ; https://www.financialcontent.com/article/accwirecq-2026-3-10-qnx-hypervisor-80-for-safety-powers-the-industry-shift-toward-physical-ai-through-deterministic-safety-certified-virtualization (snippets) | 2025-2026 |
| Physical AI and ADAS pull QNX into non-auto | Momenta and XHEART chose QNX OS for Safety (SDP 8.0, ASIL D) for autonomous driving; Hailo-8 AI accelerator support added on SDP 8.0; backlog growth attributed partly to robotics, industrial and medical wins. | Q2 FY27 8-K above; backlog release above | 2026 |
| Free access cohort now has a year of tenure and a stated growth goal | QNX Everywhere (free non-commercial SDP 8.0) passed 12,000 licenses and 100+ academic partners at first anniversary; QNX's own page now shows 30K+ license downloads, 10K+ training learners, 120+ academic partners, 2.5K open-source ports (page undated, read 14 Dec 2026). | https://www.sec.gov/Archives/edgar/data/1070235/000107023526000029/q4fy26ex-991.htm ; https://qnx.software/en/developers/get-started/qnx-everywhere (verified) | Jan-Dec 2026 |
| Regulation raises the cost of unmanaged embedded software | EU Cyber Resilience Act: in force 10 Dec 2024, reporting duties from 11 Sep 2026, main obligations from 11 Dec 2027 (vehicles type-approved under the EU vehicle framework are carved out; suppliers' add-on products may not be). | https://www.automotive-iq.com/cybersecurity/articles/automotive-cyber-resilience-act-explained-what-changes-for-connected-vehicles (secondary source, medium confidence; verify against the Regulation text) | 2024-2027 |

Strongest single "why now": QNX royalty backlog passed $1.2B on 20 Oct 2026 (up 26% in two quarters, from about $950M) on SDP 8.0 adoption and a 100M+ design win. Demand for engineers who can build on SDP 8.0 is growing faster than the free-licence developer pool.

## Context factors that change the design
| Factor | What it means for us | Source |
|---|---|---|
| Technological: SDP 8.0.5 is a clean baseline; PLMS is new; the 8.0.5 notes list PLMS (Process Launcher and Monitor Service). I could not confirm "QPLMS" naming or the HAF/HAM deprecation on the pages I could read (the discontinuation notice index lists section titles only). The repo's own `docs/qplms-validation.md` asserts the deprecation and a migration example; treat that as unverified from my side. | Anything touching PLMS or process supervision is on a new, thinly documented surface, which is where tooling is scarce. Check the notice's sub-pages before claiming HAF/HAM is deprecated on stage. | 8.0.5 release notes URL above; https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.discontinuation_notice/topic/about.html |
| Legal: free licence is non-commercial only | A hackathon tool must run on the free SDP 8.0 and must not require commercial-only components. Demoing against a commercial licence undermines the "grows the free ecosystem" story. | https://www.qnx.com/legal/licensing/non_commercial.html (seen in search results; not fetched) |
| Legal/regulatory: safety and cyber | Pros care about ISO 26262, IEC 61508, UN R155/R156, CRA. A tool that produces evidence or catches regressions maps to this; a toy does not. | QNX survey (below); CRA source above |
| Technological: host OS support | Hosts are Windows 11, Ubuntu 22.04/24.04, RHEL 9. A Windows-first host tool covers the likely student base. | 8.0.5 release notes |
| Social: porting is crowd-sourced | qnx-ports org has 266 repositories but only about 50 stars on its top repo (`build-files`); top repo stars is a weak adoption signal. Ports are maintained by QNX with community PRs. | https://github.com/qnx-ports (verified, 14 Dec 2026) |
| AI tooling: no official QNX AI/MCP tooling found | Community MCP servers exist (QNX Host MCP; QNX MCP Copilot, built for a QNX hackathon), so an AI-for-QNX tool is not novel. I found no official QNX statement on AI coding tools. | Search results (glama.ai listings); absence of evidence, low confidence |
| Economic: royalty model | QNX earns per-unit royalties after a 2-3 year lag from design win, so developer-ecosystem growth pays off through more design wins, not direct revenue from hobbyists. | https://finance.yahoo.com/markets/stocks/articles/blackberry-limited-q4-2026-earnings-170024855.html (snippet) |

## Sizing inputs
Two segments. No public headcount exists for QNX engineers; those inputs are estimates.

### Segment (a): professional QNX engineers
| Input | Value | Source | Confidence |
|---|---|---|---|
| Vehicles with QNX | more than 275 million | Q4 FY26 8-K (verified), 28 Feb 2026 | High |
| Global vehicle production 2025 | 96.4M units (92.7M in 2024) | https://oica.net/auto-industry-growth-shifted-east-in-2025-amid-global-repositioning/ (snippet) | High |
| QNX revenue FY26 | $268.0M, +14%; adj. EBITDA $71.0M | Q4 FY26 8-K (verified) | High |
| QNX revenue FY27 guidance | $315-325M | Q2 FY27 8-K (verified), 24 Sep 2026 | High |
| Royalty backlog | about $950M (28 Feb 2026); above $1.2B (20 Oct 2026) | 8-K; finviz release | High |
| Design-win count, customer count, SDP 8 share of projects | Not published. Not found in either 8-K. | n/a | n/a |
| QNX share of embedded RTOS use among surveyed developers | 4% (FreeRTOS 18%, Linux-based 58%) | JetBrains State of Embedded 2025, https://lp.jetbrains.com/the-state-of-embedded-2025 (snippet; self-selected sample) | Low-med |
| Developer pain: safety and OS change | 61% of those bound by safety standards say compliance on their current OS is very or extremely challenging; 74% open to changing OS; 34% missed deadlines from OS problems (avg one month); delay cost averaged $591,000 and 154 hours. n=1,000 in 7 countries, BlackBerry-commissioned, fielded Jul-Sep 2024. | http://www.robotics247.com/article/blackberry_qnx_publishes_global_survey_of_software_developers (verified, 12 Oct 2024) | Med (vendor-commissioned, 2024) |
| Pro engineers working in QNX (estimate) | Assumption: 500-1,500 customer organisations x 10-60 QNX engineers each. Low case 500 x 10 = 5,000; high case 1,500 x 60 = 90,000; midpoint about 30,000. | estimate; customer count not published, ratio assumed | Low |

Bottom-up, tool value per team (assumption, formula): a review/verification tool saving 1 engineer-week per migration or porting event. Using the survey's $591,000 average delay cost as a ceiling on what one evolving-standards delay costs an organisation, a tool that avoids even 5% of one such delay is worth about 0.05 x 591,000 = $29,550 per affected organisation per event. This is illustrative, not a willingness-to-pay number.

### Segment (b): new developer pool (QNX Everywhere)
| Input | Value | Source | Confidence |
|---|---|---|---|
| Licences issued, year 1 | more than 12,000 (announced 6 Jan 2026) | Q4 FY26 8-K; https://monoist.itmedia.co.jp/mn/spv/2601/20/news089.html (verified, dated 20 Jan 2026) | High |
| License downloads, now | 30K+ | https://qnx.software/en/developers/get-started/qnx-everywhere (verified 14 Dec 2026; page date unknown, 'downloads' may count differently from 'licenses issued') | Med |
| Registered training learners | 10K+ | same page | Med |
| Academic partners | 120+ (earlier: 100+ in Jan 2026, of which 80+ are Indian universities) | same page; monoist article | Med-high |
| Open-source ports | 2.5K ports (page); 266 repos in qnx-ports GitHub org | same page; https://github.com/qnx-ports | Med |
| QNX-run hackathon scale | India QNX Everywhere hackathon: about 10 teams x 3 = about 30 participants, Raspberry Pi 5 + QNX 8, after three months of workshops | https://qnx.software/en/blog/2026/judging-the-first-qnx-everywhere-hackathon-in-india (verified, undated) | Med |
| Entry hardware | Raspberry Pi 5 quick-start image with demos, Developer Desktop, SDP 8.0, Hypervisor, free courses; Discord, r/QNX | QNX Everywhere page | High |
| Active developers (estimate) | Assumption: 15-30% of 30,000 downloads ever build something = 4,500-9,000; 2-5% become long-term contributors = 600-1,500. Formula: active = 30,000 x 0.15..0.30. | estimate; no activity data published | Low |
| Growth rate | 12K (Jan 2026) to 30K+ (Dec 2026) is about 2.5x if the two metrics are comparable. | the two sources above | Low (metric definitions differ) |

### Inputs ready for `scripts/calc.py size`
- Top-down (b): population = 30,000 licence downloads; active filter 0.15-0.30; contributor filter 0.02-0.05 (all estimates).
- Top-down (a): population = 5,000-90,000 professional engineers (estimate, midpoint 30,000); share with the problem (safety/porting/process work) = 0.6 (taken from 61% survey figure, which is about safety standards only; assumption it generalises); share able to pay or adopt = 0.1-0.2 (assumption).
- Bottom-up (a): reachable orgs = 500-1,500 (assumption); users per org = 10-60 (assumption).
- Bottom-up (b): reachable units = 120+ academic partners x assumed 25-100 student users each = 3,000-12,000 (assumption; cross-check against 10K+ learners).

## Headline stats
1. QNX is in more than 275 million vehicles (28 Feb 2026), with royalty backlog above $1.2B as of 20 Oct 2026 (sources above).
2. QNX revenue: $268.0M in FY26 (+14%); FY27 guidance $315-325M; Q2 FY27 $80.3M (+27%), 87% adjusted gross margin.
3. QNX Everywhere: 12,000+ licences in year one; 30K+ downloads, 10K+ learners, 120+ academic partners, 2.5K ports by Dec 2026 (page undated).
4. 74% of surveyed embedded developers are open to changing their OS, and 61% of those under safety standards find compliance very or extremely hard (BlackBerry-commissioned, 2024).
5. EU CRA main obligations apply from 11 Dec 2027.

## Not found / gaps
- Number of QNX design wins, number of commercial customers, SDP 8.0 share of new designs, QNX Sound/Cabin unit numbers: not in the Q4 FY26 or Q2 FY27 releases. Q3 FY27 results (due around Dec 2026) were not available.
- Hackathon participant count: Devpost page returned 403.
- A direct statement from QNX about AI tooling or developer-growth targets: none found.
- SDV market sizes vary from $72B (Mordor, 2026) to $447B (MarketsandMarkets, 2026) because of scope differences; not used for sizing here. Source list: https://www.mordorintelligence.com/industry-reports/software-defined-vehicle-market ; https://www.marketsandmarkets.com/ResearchInsight/software-defined-vehicles-market.asp
