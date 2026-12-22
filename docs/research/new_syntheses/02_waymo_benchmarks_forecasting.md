# 02 — Waymo & Industry Benchmarks, Closed-Loop Evaluation & Motion Forecasting

> **Milestone M3a Synthesis** | Tier 1 — Autonomous Driving Core Stack | Strictly grounded in verbatim extracted text from **19 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 true papers

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **19** |
| Total Pages | **306** (mean 16.1 pp./paper) |
| Disk Footprint (PDFs) | **56.1 MiB** |
| Extracted Plain Text | **1,553,502 chars** |
| Publication Year Span | **2018–2026** |
| Papers w/ Verbatim Metric Excerpts | **19 / 19** |
| Papers w/ Verbatim Compute/Latency Excerpts | **17 / 19** |
| Papers w/ Detected Code/Repo URLs | **9 / 19** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **19 / 19** |
| Top Detected Datasets/Benchmarks | `Waymo` (15), `WOMD` (10), `Argoverse` (8), `CARLA` (6), `Waymo Open Dataset` (6), `nuPlan` (6), `nuScenes` (6), `KITTI` (4) |
| Top Detected Sensor/Modality Keywords | `lidar` (8), `radar` (4), `gps` (2), `stereo` (2), `rgb` (2), `wheel odometry` (1), `imu` (1) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2605.00066`](https://arxiv.org/abs/2605.00066) | 2026 | Do Open-Loop Metrics Predict Closed-Loop Driving? A Cross-Benchmark Correlation Study | Yiru Wang et al. | 10 | NAVSIM, Bench2Drive, CARLA | — | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2605_00066.md) |
| 2 | [`2405.15677`](https://arxiv.org/abs/2405.15677) | 2024 | SMART: Scalable Multi-agent Real-time Motion Generation via Next-token Prediction | Wei Wu et al. | 17 | WOMD, NuPlan, Waymo | — | [link](https://github.com/rainmaker22/SMART) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2405_15677.md) |
| 3 | [`2406.03877`](https://arxiv.org/abs/2406.03877) | 2024 | Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop End-To-End Autonomous | Xiaosong Jia et al. | 26 | Bench2Drive, CARLA, nuScenes | — | [link](https://github.com/Thinklab-SJTU/Bench2Drive) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2406_03877.md) |
| 4 | [`2406.15349`](https://arxiv.org/abs/2406.15349) | 2024 | NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulation and Benchmarking | Daniel Dauner et al. | 14 | NAVSIM, nuPlan, nuScenes | lidar | [link](https://github.com/OpenDriveLab/OpenScene) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2406_15349.md) |
| 5 | [`2303.05760`](https://arxiv.org/abs/2303.05760) | 2023 | GameFormer: Game-theoretic Modeling and Learning of Transformer-based Interactive Pre | Zhiyu Huang et al. | 18 | WOMD, nuPlan, Waymo | — | [link](https://github.com/smarts-project/smarts-) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2303_05760.md) |
| 6 | [`2306.07962`](https://arxiv.org/abs/2306.07962) | 2023 | Parting with Misconceptions about Learning-based Vehicle Motion Planning | Daniel Dauner et al. | 14 | nuPlan, CARLA, nuScenes | lidar, rgb | [link](https://github.com/autonomousvision/tuplan_garage) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2306_07962.md) |
| 7 | [`2306.17770`](https://arxiv.org/abs/2306.17770) | 2023 | MTR++: Multi-Agent Motion Prediction with Symmetric Scene Modeling and Guided Intenti | Shaoshuai Shi et al. | 16 | WOMD, Waymo, Argoverse 2 | — | [link](https://github.com/sshaoshuai/MTR) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2306_17770.md) |
| 8 | [`2309.16534`](https://arxiv.org/abs/2309.16534) | 2023 | MotionLM: Multi-Agent Motion Forecasting as Language Modeling | Ari Seff et al. | 16 | WOMD, Waymo, once | — | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2309_16534.md) |
| 9 | [`2310.08710`](https://arxiv.org/abs/2310.08710) | 2023 | Waymax: An Accelerated, Data-Driven Simulator for Large-Scale Autonomous Driving Rese | Cole Gulino et al. | 16 | WOMD, Waymo, CARLA | lidar, radar | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2310_08710.md) |
| 10 | [`2207.05844`](https://arxiv.org/abs/2207.05844) | 2022 | Wayformer: Motion Forecasting via Simple & Efficient Attention Networks | Nigamaa Nayakanti et al. | 20 | Argoverse, waymo, WOMD | — | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2207_05844.md) |
| 11 | [`2209.10033`](https://arxiv.org/abs/2209.10033) | 2022 | MTR-A: 1st Place Solution for 2022 Waymo Open Dataset Challenge -- Motion Prediction | Shaoshuai Shi et al. | 4 | Waymo Open Dataset, Waymo, WOMD | — | [link](https://github.com/sshaoshuai/MTR) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2209_10033.md) |
| 12 | [`2209.13508`](https://arxiv.org/abs/2209.13508) | 2022 | Motion Transformer with Global Intention Localization and Local Movement Refinement | Shaoshuai Shi et al. | 19 | WOMD, Waymo, Waymo Open Dataset | — | [link](https://github.com/sshaoshuai/MTR) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2209_13508.md) |
| 13 | [`2104.10133`](https://arxiv.org/abs/2104.10133) | 2021 | Large Scale Interactive Motion Forecasting for Autonomous Driving : The Waymo Open Mo | Scott Ettinger et al. | 15 | WAYMO, Lyft, Argoverse | lidar, radar | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2104_10133.md) |
| 14 | [`2106.08417`](https://arxiv.org/abs/2106.08417) | 2021 | Scene Transformer: A unified architecture for predicting multiple agent trajectories | Jiquan Ngiam et al. | 25 | Argoverse, Waymo, WOMD | — | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2106_08417.md) |
| 15 | [`2111.14973`](https://arxiv.org/abs/2111.14973) | 2021 | MultiPath++: Efficient Information Fusion and Trajectory Aggregation for Behavior Pre | Balakrishnan Varadarajan et | 22 | Argoverse, WOMD, Waymo | — | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2111_14973.md) |
| 16 | [`2005.04259`](https://arxiv.org/abs/2005.04259) | 2020 | VectorNet: Encoding HD Maps and Agent Dynamics from Vectorized Representation | Jiyang Gao et al. | 9 | Argoverse, Waymo, Once | lidar | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_2005_04259.md) |
| 17 | [`1903.11027`](https://arxiv.org/abs/1903.11027) | 2019 | nuScenes: A multimodal dataset for autonomous driving | Holger Caesar et al. | 16 | nuScenes, KITTI, Lyft | gps, imu, lidar | [link](https://github.com/TropComplique/mtcnn-pytorch) | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_1903_11027.md) |
| 18 | [`1912.04838`](https://arxiv.org/abs/1912.04838) | 2019 | Scalability in Perception for Autonomous Driving: Waymo Open Dataset | Pei Sun et al. | 9 | KITTI, Argoverse, Waymo Open Dataset | gps, lidar, radar | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_1912_04838.md) |
| 19 | [`1812.03079`](https://arxiv.org/abs/1812.03079) | 2018 | ChauffeurNet: Learning to Drive by Imitating the Best and Synthesizing the Worst | Mayank Bansal et al. | 20 | Waymo, CARLA, Once | lidar | — | [card](../new_cards/02_waymo_benchmarks_forecasting/arxiv_1812_03079.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2605.00066` (2026, Do Open-Loop Metrics Predict Closed-Loop Driving? A Cross-Benchma):** "Propose a simplified closed-loop proxy (CL-Proxy) using vided the first systematic analysis showing that open-loop tra- only 3 of the 5 PDMS sub-metrics that matches the rank jectory metrics do not predict closed-loop performance, at- corre"
- **`2405.15677` (2024, SMART: Scalable Multi-agent Real-time Motion Generation via Next-):** "The average single-step inference time of SMART is influenced by the number of map 7 tokens and agent motion tokens, fluctuating between 5 to 20 ms, and averaging under 10 ms."
- **`2406.03877` (2024, Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop En):** "However, as widely discussed in the community [23, 24, 19], these open-loop metrics are insufficient for showcasing proficiency in planning, due to issues including distribution shift [25], causal confusion [26, 27], etc. nuScenes is also p"
- **`2406.15349` (2024, NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulation an):** "5 1.0 (b) (c) PDMS Rank 1.0 (a) 0.8 PDMS Linear OLS Rank Correlation 0.6 OLS Linear 0.8 0.4 0.2 0.6 0.0 d=4s d=8s d=15s f =2Hz f =10Hz Score 1.0 0.4 (d) (e) 0.8 Correlation PDMS learned 0.6 0.2 PDMS rule-based 0.4 OLS learned OLS rule-based"
- **`2303.05760` (2023, GameFormer: Game-theoretic Modeling and Learning of Transformer-b):** "We investigate the in- K=6 w/o self-attention 0.9263 1.9931 0.4599 0.1281 fluence of decoder structures on the open-loop planning task in WOMD scenarios."
- **`2306.07962` (2023, Parting with Misconceptions about Learning-based Vehicle Motion P):** "Training uses all 70 scenario types from nuPlan, restricted to a maximum of 4k scenarios per type, resulting in ∼177k training scenarios."
- **`2306.17770` (2023, MTR++: Multi-Agent Motion Prediction with Symmetric Scene Modelin):** "These tion prediction benchmark of Waymo Open Motion Dataset intention points effectively reduce uncertainty in future (WOMD) [15], surpassing previous ensemble-free approaches trajectories by encompassing both motion direction and with a r"
- **`2309.16534` (2023, MotionLM: Multi-Agent Motion Forecasting as Language Modeling):** "Rhinehart state-of-the-art performance on the Waymo Open Mo- et al. [36], Tang and Salakhutdinov [43], Amirloo et al. tion Dataset interaction prediction challenge (6% im- [1], Salzmann et al. [39], Yuan et al. [50] predict multi- provement"
- **`2310.08710` (2023, Waymax: An Accelerated, Data-Driven Simulator for Large-Scale Aut):** "When considering batch size 1 and using a GPU, Waymax achieves over 1000Hz for Step function and over 2000Hz if only considering the Transition."
- **`2207.05844` (2022, Wayformer: Motion Forecasting via Simple & Efficient Attention Ne):** "4 Experimental Setup 4.1 Datasets Waymo Open Motion Dataset (WOMD) consists of 1.1M examples time-windowed from 103K 20s scenarios derived from real-world driving in urban and suburban environments."
- **`2209.10033` (2022, MTR-A: 1st Place Solution for 2022 Waymo Open Dataset Challenge -):** "Our motion 128 map polylines along the predicted trajectory (i.e., the query pair aims to localize the potential motion intentions of map polylines are firstly ranked by calculating the smallest the agents and generate their future trajecto"
- **`2209.13508` (2022, Motion Transformer with Global Intention Localization and Local M):** "Particularly, our MTR boosts the mAP from 12.39% to 20.37% and decreases the miss rate from 49.42% to 44.11%."

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2405.15677` (2024, SMART: Scalable Multi-agent Real-time Motion Generation via ):** "These results suggest that SMART has initially emulated two important properties: scala- bility and zero-shot generalization, and preliminarily meets the needs of large-scale real-time simulation applications."
- **`2406.03877` (2024, Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Lo):** "To address this, we have constructed a large-scale expert dataset with comprehensive annotations including 3D bounding boxes, depth, and semantic segmentation, sampled at 10 Hz, to serve as the official training set."
- **`2406.15349` (2024, NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulati):** "Traditional closed-loop benchmarks normally infer planners at high frequencies, e.g., 10Hz [17, 26]."
- **`2303.05760` (2023, GameFormer: Game-theoretic Modeling and Learning of Transfor):** "We investigate the in- K=6 w/o self-attention 0.9263 1.9931 0.4599 0.1281 fluence of decoder structures on the open-loop planning task in WOMD scenarios."
- **`2306.07962` (2023, Parting with Misconceptions about Learning-based Vehicle Mot):** "(2) We propose a lightweight extension of IDM [17] with real-time capability that achieves state-of-the-art closed-loop performance."
- **`2306.17770` (2023, MTR++: Multi-Agent Motion Prediction with Symmetric Scene Mo):** "Through these two enhancements, exper- imental results demonstrate that compared to the initial (b) Efficiency Comparison (c) Performance Comparison MTR framework, the MTR++ framework effectively predicts Inference Laten"
- **`2309.16534` (2023, MotionLM: Multi-Agent Motion Forecasting as Language Modelin):** "At inference time, joint Ngiam et al. [32] models the distribution of future trajectrajectories are produced step-by-step, where interacting tories with a transformer-based mixture model outputting agents sample tokens s"
- **`2310.08710` (2023, Waymax: An Accelerated, Data-Driven Simulator for Large-Scal):** "To optimize runtime speed and facilitate rapid development, Waymax is written using JAX [5], which allows simulation to be run entirely on accelerators such as graphics and tensor processing units (GPUs and TPUs)."
- **`2207.05844` (2022, Wayformer: Motion Forecasting via Simple & Efficient Attenti):** "This compact description of a family of architectures results in a simpler design space and allows us to more directly and effectively control for trade-offs in model quality and latency by tuning model computation and c"
- **`2209.13508` (2022, Motion Transformer with Global Intention Localization and Lo):** "We train the model for 30 epochs with 8 GPUs (NVDIA RTX 8000), and the learning rate is decayed by a factor of 0.5 every 2 epochs from epoch 20."

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2605.00066` (2026, Do Open-Loop Metrics Predict Closed-Loop Driving? A Cross-Be):** "Our analysis has several limitations: 2."
- **`2405.15677` (2024, SMART: Scalable Multi-agent Real-time Motion Generation via ):** "Limitations In this work, we primarily focus on the design of the learning paradigm and maintain a relatively simple design for the discrete token vocabulary."
- **`2406.03877` (2024, Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Lo):** "Limitations: Since the rendering of simulation in CARLA has gaps compared to real world, utilizing real world datasets could be complementary as done in the concurrent work - NAVSIM [65]."
- **`2406.15349` (2024, NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulati):** "While we show improvements over displacement errors, several aspects of driving remain unaddressed by evaluation in NAVSIM."
- **`2303.05760` (2023, GameFormer: Game-theoretic Modeling and Learning of Transfor):** "However, we modified the decoder to use use a CNN to encode the scene image and an RNN to en- an end-to-end variant of MTR that is better suited for the code the agent’s historical states."
- **`2306.07962` (2023, Parting with Misconceptions about Learning-based Vehicle Mot):** "Notably, open-loop success in part requires a trade-off in closed-loop performance."
- **`2306.17770` (2023, MTR++: Multi-Agent Motion Prediction with Symmetric Scene Mo):** "Waymo open dataset interaction prediction Learning of Max Planck Institute for Informatics. challenge 2021. https://waymo.com/open/challenges/2021/ Her research interest includes computer vision interaction-prediction/,"
- **`2309.16534` (2023, MotionLM: Multi-Agent Motion Forecasting as Language Modelin):** "The proposed model establishes new state-of-the-art performance on the WOMD interactive prediction challenge."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Evaluation discipline:** Adopt `NAVSIM` / `Bench2Drive` / `PDM` insights — open-loop L2 trajectory error does NOT reliably predict closed-loop collision safety. Pair Waymo-style metrics with **closed-loop Lagos stress tests** (fixing Sim V3's `dynamics.js:43` 2× rear-wheel torque bug first).
- **Forecasting for Silver 02:** Compact vectorized/query forecasters (`VectorNet`, `Wayformer`, `MultiPath++`, `MTR`, `GameFormer`) provide multi-modal pedestrian/VRU intent forecasting at low latency when fed tracked 2D/3D boxes from `ByteTrack` + radar velocity.
- **Waymo Open Dataset / WOMD & nuScenes:** Use as **pre-training & benchmark baselines** only — neither dataset includes Lagos `keke`/`okada`/danfo informal traffic or unmarked flooded roads.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/02_waymo_benchmarks_forecasting/`.*
