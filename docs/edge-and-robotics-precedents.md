# Developer tooling edge and robotics competition precedents

Research snapshot on 13 December 2026. These completed competitions complement the [QNX and embedded contest research](competition-history.md). They cover developer workflows, sponsor-platform projects, a reproducibility-weighted hardware contest, and industrial robotics trials. Published awards establish placement. Project artifacts show what teams delivered. A judge's explanation is available in some cases, while the exact voting or score breakdown often remains private.

## GitLab Transcend Showcase June 2026

**Selection.** GitLab screened for viability and meaningful use of Orbit, then applied four equally weighted criteria covering implementation, usability, impact and idea. Its sponsor recap gave unusually specific reasons for the Showcase choices. The separate contribution track rewarded qualifying early merges and offers a different selection signal. [Official rules](https://gitlab-transcend-june-2026.devpost.com/rules) · [Sponsor verdicts and projects](https://gitlab-transcend-june-2026.devpost.com/updates/44639-winners-announcement-gitlab-transcend-hackathon-how-the-community-built-on-orbit)

| Showcase award | Winner and what the sponsor credited | Runner-up and observed contribution |
| --- | --- | --- |
| Implementation | Sankofa put graph-backed evidence inside the merge request or issue at the moment developers needed it. The sponsor singled out its code and tests. | Stayed Shipped measured whether merged changes remained in production. |
| Usability | Carver showed one migration item per line, highlighted risk and revealed details on request. The sponsor explicitly credited the economy of the output. | Marshal sequenced a migration across repositories. |
| Impact | CrossCut used the call graph to run tests affected by a change. The sponsor credited a concrete and expensive workflow. Its reported efficiency belongs to that project. | OrbitWeaver mapped affected files and ordered refactors using graph dependencies. |
| Idea | Transcend combined code relationships and external structured knowledge to answer questions beyond a single native query. The sponsor identified this as the creative use of Orbit. | Universal Agent OS documented plans and evidence around agent work. |

**QNX transfer:** the reviewer should see the exact service and configuration line at the decision point. Lead with a specific review cost and a result the viewer can verify. GitLab's recap counted 70 variants of change-impact tooling, so a general blast-radius pitch made for a crowded proposition even when the underlying problem was real.

## GitHub Actions Hackathon on DEV 2021

**Selection.** A panel selected one grand prize per category and ten runners-up across categories. Positive reactions served as the tie-breaker. Entries documented actual workflows and linked YAML or a repository. The published announcement gives placements and artifacts without individual score detail. [Official rules](https://dev.to/page/actions-hackathon-2021-rules) · [Winner projects](https://dev.to/devteam/congrats-to-our-2021-github-actions-hackathon-winners-1fhk)

| Grand prize category | Winner and delivered workflow |
| --- | --- |
| Deployments | 99littlebugs automated data refreshes for static websites. |
| Maintainer tooling | Erika Heidi automated updates to the contributors file. |
| IoT | Xavier Geerinck automated ARM PyTorch builds targeting a specific CUDA and Python combination. |
| Mobile | Julien Foratier documented a full Android build, test and deploy workflow. |
| Wildcard | Paula Santamaría used repository contributions to add contributors as characters in an open-source game. |

**QNX transfer:** a narrow tool can be an end-to-end product if it covers a recurring decision from trigger to outcome. For us the trigger is a config change, the result is a source-linked verdict, and the closing action is a repaired rerun.

## NVIDIA Jetson Developer Challenge 2018

**Selection.** Finalists refined their builds and demonstrated working solutions to NVIDIA judges at GTC. The rules listed AI and deep learning, idea, execution and platform use, design, functionality, and impact and scalability. Public Choice was a separate voting award. [Official rules](https://challengerocket.com/nvidia/rules) · [Organizer results](https://challengerocket.com/nvidia/results)

| Award | Project | Observable distinguishing work |
| --- | --- | --- |
| Grand prize | Sim-to-Real Autonomous Robotic Control | Built a modular navigation architecture to bridge the gap between simulation and real environments. The team documented tests on physical robots with Jetson TX2. [Project report](https://files.challengerocket.com/files/photo_projects/al/alle/allenchen09581/sim-to-real-autonomous-robotic-control_c08e18/edbac100.pdf) |
| Second | TITUS | Used onboard Jetson processing for a specific forestry task, assessing forest conditions that could indicate wildfire risk. [Organizer case study](https://challengerocket.com/blog/developing-the-technology-of-tomorrow-nvidia-jetson-developer-challenge-case-study) |
| Third | On-UAV Realtime Detection of Storm Damage | Processed video onboard in a disaster recovery scenario, making local compute part of the workflow. [Organizer results](https://challengerocket.com/nvidia/results) |
| Public Choice | Avitra | Combined human imitation and mapping for remote operation. Rank reflects the public voting mechanism. [Organizer results](https://challengerocket.com/nvidia/results) |

The published records list placements and project features. They provide no comparative judge scores. **QNX transfer:** show the platform-specific mechanism and one complete outcome where judges can observe the difference.

## SparkFun and NVIDIA AI Innovation Challenge 2023–24

**Selection.** Hackster's rules gave 30 points to documentation, 15 to the bill of materials, 25 to code and contribution, and 30 to creativity. The qualifying projects had to use Jetson. An additional judge would break ties. No category score sheets were published in the sources reviewed. The results page displays eight named projects. It describes an applications third-place prize without displaying a named winner for it. [Rules and weights](https://www.hackster.io/contests/SparkFun-NVIDIA-AI-Innovation-Challenge/rules) · [Published results](https://www.hackster.io/contests/SparkFun-NVIDIA-AI-Innovation-Challenge)

| Category and place | Project | Observable distinguishing work |
| --- | --- | --- |
| Applications first | Dave Niewinski, Interactive Animatronic GLaDOS | Combined speech recognition, a language model, speech synthesis, and physical motion in one interaction. [Build](https://www.hackster.io/davesarmoury/interactive-animatronic-glados-8b4238) |
| Applications second | George Profenza, Escalator People Tracker | Defined a specific scene and task for edge vision instead of demonstrating object detection in isolation. [Build](https://www.hackster.io/orgicus/escalator-people-tracker-6d00c1) |
| Models first | Andrei Ciobanu, EdgeStyle | Demonstrated local virtual try-on and documented AGX Orin setup, checkpoints, and JetPack compatibility. [Build](https://www.hackster.io/andrei-ciobanu2/edgestyle-fashion-preview-at-the-edge-b6d845) |
| Models second | vy pham, ClearWaters | Chose underwater image enhancement, with output that viewers could directly compare with the source image. [Build](https://www.hackster.io/vpvypham1994/clearwaters-underwater-image-enhancement-with-generative-a-i-8f7aff) |
| Models third | Huy Mai, Realtime Language-Segment-Anything | Applied language-driven segmentation to a named edge device and an interactive workflow. [Build](https://www.hackster.io/lurst811/realtime-language-segment-anything-on-jetson-orin-ccf6e1) |
| Open category first | Allen Tao, An Eye for an Item | Built a robot that searches for misplaced objects. The write-up exposed hardware and localization tradeoffs and provided build instructions. [Build](https://www.hackster.io/ceyeber/an-eye-for-an-item-9162a7) |
| Open category second | Fakhrur Razi, INT-CART | Demonstrated autonomy as a shopping-cart workflow on a physical build. [Build](https://www.hackster.io/mfakhrurrazi492/autonomous-intelligent-robotic-shopping-cart-int-cart-4af361) |
| Open category third | kinetika, Counting for Inspection and Quality Control | Made an industrial inspection task the output of an edge inference pipeline. [Build](https://www.hackster.io/kinetika/counting-for-inspection-and-quality-control-with-tensorrt-550b91) |

**QNX transfer:** reproducibility was directly rewarded in this contest. For us that means a fresh-checkout command, fixed inputs and expected verdicts. The judging weights are specific to Hackster. QNX publishes its own four equally weighted criteria.

## Intrinsic and Open Robotics AI for Industry Challenge 2026

**Selection.** The organizers moved from model training and a simulated workflow to physical robot trials. An industry panel assessed factors including innovation, technical soundness, scalability, and especially industrial performance and reliability. Team Flex placed first, TCS-PLGRM second, and judge Susanne Nördinger identified Forgis as third. Flex and TCS-PLGRM both achieved 100% in the final stage. The published sources do not establish the exact score difference between them. [Challenge phases and committee](https://www.intrinsic.ai/events/ai-for-industry-challenge) · [Organizer recap](https://www.intrinsic.ai/blog/posts/ai-for-industry-challenge) · [Judge's top five](https://www.linkedin.com/posts/susanne-n%C3%B6rdinger_5000-developers-115-countries-one-robotics-activity-7508140567848001537-esgg)

**What differentiated the work.** Intrinsic describes Flex's lateral insertion move that aligned a cable connector with the port. The organizers observed a broader pattern among leading teams: specialized learned perception combined with explicit control and force feedback. Nördinger praised the finalists' progress from simulation to a real workcell. Those remarks explain what evaluators noticed. They do not assign Flex's margin of victory to one design choice. [Organizer technical recap](https://www.intrinsic.ai/blog/posts/ai-for-industry-challenge) · [Judge's account](https://www.linkedin.com/posts/susanne-n%C3%B6rdinger_5000-developers-115-countries-one-robotics-activity-7508140567848001537-esgg)

**QNX transfer:** test one step closer to intended use. For a host tool the first step is a clean run against an independently prepared configuration. Native QNX runtime behavior becomes an additional claim only when we have a target log that shows it.

## NIST Agile Robotics for Industrial Automation Competition

**Selection and results.** NIST's results archive names the first-place teams for 2017–24. USC's Realization of Robotics Systems won 2017, Sirius won 2018, 2019 and 2024, Virsli won 2020, and Reaper won 2021–23. In 2017 NIST ranked automated performance, efficiency and cost across 15 trials. For 2018–24, the archived results describe a combination of trial metrics and evaluation by three judges. The 2024 evaluation infrastructure specifies a released build, a controlled environment and collected run logs. The separately versioned 2025 scoring guide allocates 80% to execution and 20% to human evaluation. Use those weights for the 2025 rules only. [Archived winners and methods](https://www.nist.gov/el/intelligent-systems-division-73500/agile-robotics-industrial-automation-competition/ariac-results) · [2024 evaluation infrastructure](https://pages.nist.gov/ARIAC_docs/en/2024.1.0/evaluation/overview.html) · [2025 scoring](https://pages.nist.gov/ARIAC_docs/en/stable/pages/scoring.html)

**What differentiated the work.** A technical paper describes Reaper's 2021 architecture as dividing order, task, robot and sensor functions into separate agents. NIST's published analysis of the 2023 trials examined where the best-scoring solution still struggled with the simulated human obstacle. The archive reports Sirius's 2024 placement but gives no comparable architecture-level reason why it ranked first. [Research on ARIAC architectures](https://www.mdpi.com/2313-7673/9/10/612/xml) · [NIST trial analysis](https://link.springer.com/article/10.1007/s10846-024-02148-6)

**QNX transfer:** measure under a controlled case and publish the failure conditions. A conforming fixture and a known-bad fixture prove different things. An unsupported fixture tests whether the tool can accurately state its boundary.
