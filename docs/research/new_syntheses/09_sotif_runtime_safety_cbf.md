# 09 — SOTIF (ISO 21448), Runtime Safety Monitors, RSS & Control Barrier Functions

> **Milestone M3a Synthesis** | Tier 2 — Lagos Operational Reality & Safety | Strictly grounded in verbatim extracted text from **17 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 SOTIF papers (1 ISO 26262 powertrain)

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **17** |
| Total Pages | **288** (mean 16.9 pp./paper) |
| Disk Footprint (PDFs) | **47.8 MiB** |
| Extracted Plain Text | **1,475,527 chars** |
| Publication Year Span | **2017–2026** |
| Papers w/ Verbatim Metric Excerpts | **16 / 17** |
| Papers w/ Verbatim Compute/Latency Excerpts | **15 / 17** |
| Papers w/ Detected Code/Repo URLs | **4 / 17** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **17 / 17** |
| Top Detected Datasets/Benchmarks | `once` (6), `CARLA` (4), `COCO` (3), `Waymo` (3), `KITTI` (2), `nuScenes` (2), `Once` (2), `NASA` (2) |
| Top Detected Sensor/Modality Keywords | `lidar` (1), `rgb` (1), `gps` (1), `radar` (1) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2606.07437`](https://arxiv.org/abs/2606.07437) | 2026 | Re-imagining ISO 26262 in the Age of Autonomous Vehicles: Enhancing Controllability t | Chaitanya Shinde et al. | 10 | — | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2606_07437.md) |
| 2 | [`2606.25134`](https://arxiv.org/abs/2606.25134) | 2026 | Causality-Based Parametric Control Barrier Function for Safe Multi-Vehicle Interactio | Yiwei Lyu et al. | 8 | — | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2606_25134.md) |
| 3 | [`2608.08941`](https://arxiv.org/abs/2608.08941) | 2026 | From Operational Design Domain to Action: A Systematic Behavioral Taxonomy for Autono | Chaitanya Shinde et al. | 19 | once, OpenSCENARIO, Argoverse | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2608_08941.md) |
| 4 | [`2503.08695`](https://arxiv.org/abs/2503.08695) | 2025 | Out-of-Distribution Segmentation in Autonomous Driving: Problems and State of the Art | Youssef Shoeb et al. | 12 | Cityscapes, COCO | rgb | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2503_08695.md) |
| 5 | [`2503.17395`](https://arxiv.org/abs/2503.17395) | 2025 | CP-NCBF: A Conformal Prediction-based Approach to Synthesize Verified Neural Control | Manan Tayal et al. | 17 | — | — | [link](https://github.com/MIT-REALM/neural_clbf) | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2503_17395.md) |
| 6 | [`2505.07084`](https://arxiv.org/abs/2505.07084) | 2025 | DriveSOTIF: Advancing Perception SOTIF Through Multimodal Large Language Models | Shucheng Huang et al. | 14 | COCO, CARLA, once | lidar | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2505_07084.md) |
| 7 | [`2506.21185`](https://arxiv.org/abs/2506.21185) | 2025 | Out-of-Distribution Semantic Occupancy Prediction | Yuheng Zhang et al. | 9 | KITTI, SemanticKITTI | — | [link](https://github.com/7uHeng/OccOoD) | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2506_21185.md) |
| 8 | [`2403.04143`](https://arxiv.org/abs/2403.04143) | 2024 | Incremental Bayesian Learning for Fail-Operational Control in Autonomous Driving | Lei Zheng et al. | 8 | once | gps | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2403_04143.md) |
| 9 | [`2405.01691`](https://arxiv.org/abs/2405.01691) | 2024 | Language-Enhanced Latent Representations for Out-of-Distribution Detection in Autonom | Zhenjiang Mao et al. | 6 | CARLA, NASA | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2405_01691.md) |
| 10 | [`2405.13254`](https://arxiv.org/abs/2405.13254) | 2024 | System Safety Monitoring of Learned Components Using Temporal Metric Forecasting | Sepehr Sharifi et al. | 43 | once, NASA | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2405_13254.md) |
| 11 | [`2406.02436`](https://arxiv.org/abs/2406.02436) | 2024 | Safe, Out-of-Distribution-Adaptive MPC with Conformalized Neural Network Ensembles | Jose Leopoldo Contreras et a | 25 | nuScenes, once | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2406_02436.md) |
| 12 | [`2407.21569`](https://arxiv.org/abs/2407.21569) | 2024 | Analysis of Functional Insufficiencies and Triggering Conditions to Improve the SOTIF | Mirko Conrad et al. | 50 | — | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2407_21569.md) |
| 13 | [`2307.13419`](https://arxiv.org/abs/2307.13419) | 2023 | Co-Design of Out-of-Distribution Detectors for Autonomous Emergency Braking Systems | Michael Yuhas et al. | 8 | CARLA, Once | radar | [link](https://github.com/CPS-research-group/CPS-NTU-Public) | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2307_13419.md) |
| 14 | [`2202.09936`](https://arxiv.org/abs/2202.09936) | 2022 | Adaptive Safe Merging Control for Heterogeneous Autonomous Vehicles using Parametric | Yiwei Lyu et al. | 6 | Once | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2202_09936.md) |
| 15 | [`2211.03402`](https://arxiv.org/abs/2211.03402) | 2022 | PeSOTIF: a Challenging Visual Dataset for Perception SOTIF Problems in Long-tail Traf | Liang Peng et al. | 7 | BDD100k, COCO, BDD | — | [link](https://github.com/MarkDana/RealtimeConeDetection) | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2211_03402.md) |
| 16 | [`2211.10237`](https://arxiv.org/abs/2211.10237) | 2022 | Rationale-aware Autonomous Driving Policy utilizing Safety Force Field implemented on | Ho Suk et al. | 9 | CARLA, Waymo | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_2211_10237.md) |
| 17 | [`1708.06374`](https://arxiv.org/abs/1708.06374) | 2017 | On a Formal Model of Safe and Scalable Self-driving Cars | Shai Shalev-Shwartz et al. | 37 | once | — | — | [card](../new_cards/09_sotif_runtime_safety_cbf/arxiv_1708_06374.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2606.07437` (2026, Re-imagining ISO 26262 in the Age of Autonomous Vehicles: Enhanci):** "The claim must be qualified, the validation road users may hesitate or respond unpredictably, increasing campaign extended, or the ODD restricted to slices interaction risk regardless of compliance with traffic rules. where ∆T ≤ 0 is establ"
- **`2606.25134` (2026, Causality-Based Parametric Control Barrier Function for Safe Mult):** "MSE (95%) Ours w/CMS 0.3267 3.1323 0.0023 0.0041 NBF w/CMS 0.6905 3.7423 0.1678 0.1477 Parametric-CBF [7] 0.3692 0.2121 0.3454 0.1893 NBF w/o CMS 0.5832 0.2754 0.5531 0.2481 TABLE I: Accuracy comparison with existing approaches (a) Learned"
- **`2608.08941` (2026, From Operational Design Domain to Action: A Systematic Behavioral):** "The Behavioral Competency Coverage Score identified as future work in Section 8 is intended to provide a coverage criterion at the behavioral level, complementary to these parameter- and situation-level approaches."
- **`2503.08695` (2025, Out-of-Distribution Segmentation in Autonomous Driving: Problems ):** "A common approach involves using a subset of Fishyscapes [3] and RoadAnomaly [33], we chose not to in- objects from COCO [31] or ADE20K [68] as proxy OoD clude them in this survey for specific reasons."
- **`2503.17395` (2025, CP-NCBF: A Conformal Prediction-based Approach to Synthesize Veri):** "We also compare with an unverified NCBF trained following the 7 2 Unveriﬁed 99.5% 99.9% -2 -2 -1 1 2 Figure 3: Visualization of learned NCBFs for the aerial vehicle at ϕ, ẋ1 , ẋ2 , ϕ̇ = 0: (Left) Unverified NCBF (without robust loss), (Ce"
- **`2505.07084` (2025, DriveSOTIF: Advancing Perception SOTIF Through Multimodal Large L):** "Learning-based methods, on the achieve an 11.8% improvement in close-ended VQA accuracy other hand, suffer from black-box behavior, poor generaliza- and a 12.0% increase in open-ended VQA scores compared to tion to edge cases, and vulnerabi"
- **`2506.21185` (2025, Out-of-Distribution Semantic Occupancy Prediction):** "Due to the tary voxel and BEV representations, improving OoD detection. inherent limitation of closed-set prediction, mainstream se- Experimental results demonstrate that OccOoD achieves an mantic occupancy methods tend to force OoD objects"
- **`2403.04143` (2024, Incremental Bayesian Learning for Fail-Operational Control in Aut):** "Initial State x0 QP solving Learning Inference [25 m, 18 m/s]T 2.349 ms 4.696 ms 0.032 ms [110 m, 18 m/s]T 3.035 ms 4.241 ms 0.034 ms (a) Learning Time (a) (b) Inference Time Fig."
- **`2405.01691` (2024, Language-Enhanced Latent Representations for Out-of-Distribution ):** "The encoder E(y) = ω compresses here: Γ, we set a confidence level φ (e.g., 90%) to be the v all data of YiD : [y1v , y2v , ..., ynv ] into latent representations threshold point."
- **`2405.13254` (2024, System Safety Monitoring of Learned Components Using Temporal Met):** "We report the averages and 95% confidence intervals of the FN, FP, Precision, Recall and F3 score values in Table 5."
- **`2406.02436` (2024, Safe, Out-of-Distribution-Adaptive MPC with Conformalized Neural ):** "For example, with 10 calibration data points, we can obtain a test with an exact 10% error rate."
- **`2407.21569` (2024, Analysis of Functional Insufficiencies and Triggering Conditions ):** "S02) Map Fusion: The MPC-TP receives a layered map every 50 ms, including S02a) geometry and topology of the road, lane and road boundaries (layer 1), S02b) traffic signs, speed limits, traffic guidance, construction barriers (layer 2), S02"

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2606.07437` (2026, Re-imagining ISO 26262 in the Age of Autonomous Vehicles: En):** "Fallbacks can be categorized by their terminal states: Transferability is evaluated through three auditable indi- cators derived from MRM performance: Fail-Safe: Immediate transition to a safe state (ISO 26262- 1:2018 Cl"
- **`2606.25134` (2026, Causality-Based Parametric Control Barrier Function for Safe):** "However, these predictive methods, which expressivity: models rich enough to capture diverse driving rely on current and past states, often fail to accurately styles are often too expensive for real-time deployment, capt"
- **`2503.08695` (2025, Out-of-Distribution Segmentation in Autonomous Driving: Prob):** "This additional computational overhead makes real-time applications particularly challenging. soft assignment and mask-split preprocessing to refine seg- mentation boundaries and improve generalization to unseen 3.4."
- **`2503.17395` (2025, CP-NCBF: A Conformal Prediction-based Approach to Synthesize):** "1 Introduction Ensuring safety is a fundamental challenge in control systems, particularly in autonomous systems where real-time safety guarantees are critical."
- **`2505.07084` (2025, DriveSOTIF: Advancing Perception SOTIF Through Multimodal La):** "Learning-based methods, on the achieve an 11.8% improvement in close-ended VQA accuracy other hand, suffer from black-box behavior, poor generaliza- and a 12.0% increase in open-ended VQA scores compared to tion to edge"
- **`2506.21185` (2025, Out-of-Distribution Semantic Occupancy Prediction):** "In contrast, we integrate out-of-distribution human-centric autonomous systems. segmentation into vision-based 3D semantic occupancy pre- In a nutshell, our contributions are threefold: diction, enabling effective respon"
- **`2403.04143` (2024, Incremental Bayesian Learning for Fail-Operational Control i):** "This paper presents a real-time fail-operational controller that ensures the efficiency and potentially leading to safety concerns [5]."
- **`2405.01691` (2024, Language-Enhanced Latent Representations for Out-of-Distribu):** "These interactions require not only for real-time decision-making."
- **`2405.13254` (2024, System Safety Monitoring of Learned Components Using Tempora):** "Furthermore, safety monitors should predict safety violations with low latency, while consuming a reasonable computation resource amount."
- **`2406.02436` (2024, Safe, Out-of-Distribution-Adaptive MPC with Conformalized Ne):** "Abate arXiv:2406.02436v3 [cs.RO] 4 Jun 2025 Abstract We present SODA-MPC, a Safe, Out-of-Distribution-Adaptive Model Predictive Control algorithm that uses an ensemble of learned models for prediction with a runtime moni"

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2606.07437` (2026, Re-imagining ISO 26262 in the Age of Autonomous Vehicles: En):** "Tool qualificaexisting processes but to introduce measurable evidence tion and change-management clauses reference the datasets, paths for Transferability and Predictability, ensuring that simulators, and observer models"
- **`2606.25134` (2026, Causality-Based Parametric Control Barrier Function for Safe):** "However, there are rare instances where we compare it to a popular class of approaches for learn- the algorithm’s performance degrades, due to fixed values ing control barrier function parameters [8], [3], [4], [6], of δ"
- **`2608.08941` (2026, From Operational Design Domain to Action: A Systematic Behav):** "Yet the published literature treating hub-specific behavioral requirements remains limited."
- **`2503.08695` (2025, Out-of-Distribution Segmentation in Autonomous Driving: Prob):** "Csl: Class-agnostic structure-constrained learn- ing for segmentation including the unseen."
- **`2503.17395` (2025, CP-NCBF: A Conformal Prediction-based Approach to Synthesize):** "9 Limitations and Future Work: The current work assumes the knowledge of the dynamics (f and g)."
- **`2505.07084` (2025, DriveSOTIF: Advancing Perception SOTIF Through Multimodal La):** "Chen, “Lora: Low-rank adaptation of large language models,” level vector modality for explainable autonomous driving,” in 2024 IEEE arXiv preprint arXiv:2106.09685, 2021."
- **`2506.21185` (2025, Out-of-Distribution Semantic Occupancy Prediction):** "The 3D occupancy prediction (middle) stein, “OCCUQ: Exploring efficient uncertainty quantification for 3D misclassifies it as a motorcycle, exposing a key limitation. occupancy prediction,” in ICRA, 2025."
- **`2403.04143` (2024, Incremental Bayesian Learning for Fail-Operational Control i):** "The negative CBF can quickly converge to positive values and remain positive throughout the CCC task in the presence of environmental disturbances."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Cornerstone for Silver 02 safety architecture:** `RSS` (Shalev-Shwartz), `Safety Force Field`, `PeSOTIF`/`DriveSOTIF`, `Conformal Prediction` / `CP-NCBF`, OOD segmentation/occupancy monitoring, and fail-operational control directly formalize Silver 02's **independent 50 Hz non-AI safety monitor**.
- **Concrete safety checks:** Wrap ANY learned perception/planner in: (1) formal **stopping-envelope CBF/RSS check** (`d = vt + v²/2a + 2 m`), (2) **OOD/triggering-condition detector** (rain/dark/glare/dust → drop `TRIAL` to `STOP`/manual takeover), (3) **hardware interlock** locking out `TRIAL` when `C5/C6` doors open or `hand-control` mismatch `>0.08`.
- **Note on standards:** Full ISO 21448 & ISO 26262 PDFs are paywalled; these open academic papers provide actionable technical proxies (not formal certification).

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/09_sotif_runtime_safety_cbf/`.*
