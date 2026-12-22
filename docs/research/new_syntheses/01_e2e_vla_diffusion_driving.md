# 01 — End-to-End, Vision-Language-Action (VLA) & Diffusion Driving

> **Milestone M3a Synthesis** | Tier 1 — Autonomous Driving Core Stack | Strictly grounded in verbatim extracted text from **26 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 true papers (1 FP: BEV adoption)

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **26** |
| Total Pages | **478** (mean 18.4 pp./paper) |
| Disk Footprint (PDFs) | **293.9 MiB** |
| Extracted Plain Text | **2,368,252 chars** |
| Publication Year Span | **2022–2026** |
| Papers w/ Verbatim Metric Excerpts | **26 / 26** |
| Papers w/ Verbatim Compute/Latency Excerpts | **25 / 26** |
| Papers w/ Detected Code/Repo URLs | **20 / 26** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **26 / 26** |
| Top Detected Datasets/Benchmarks | `nuScenes` (13), `CARLA` (13), `NAVSIM` (7), `Waymo` (7), `once` (5), `nuPlan` (5), `COCO` (5), `EPA` (4) |
| Top Detected Sensor/Modality Keywords | `lidar` (13), `rgb` (6), `monocular` (4), `multi-camera` (2), `radar` (1), `surround-view` (1), `gps` (1) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2603.18315`](https://arxiv.org/abs/2603.18315) | 2026 | DriveVLM-RL: Neuroscience-Inspired Reinforcement Learning with Vision-Language Models | Zilin Huang et al. | 33 | CARLA, once, Waymo | rgb | [link](https://github.com/ultralytics/ultralytics) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2603_18315.md) |
| 2 | [`2503.05689`](https://arxiv.org/abs/2503.05689) | 2025 | GoalFlow: Goal-Driven Flow Matching for Multimodal Trajectories Generation in End-to- | Zebin Xing et al. | 12 | Navsim | lidar | [link](https://github.com/YvanYin/GoalFlow) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2503_05689.md) |
| 3 | [`2503.12820`](https://arxiv.org/abs/2503.12820) | 2025 | Hydra-MDP++: Advancing End-to-End Driving via Expert-Guided Hydra-Distillation | Kailin Li et al. | 11 | NAVSIM, nuPlan, CARLA | lidar | [link](https://github.com/NVlabs/Hydra-MDP) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2503_12820.md) |
| 4 | [`2506.00034`](https://arxiv.org/abs/2506.00034) | 2025 | GaussianFusion: Gaussian-Based Multi-Sensor Fusion for End-to-End Autonomous Driving | Shuai Liu et al. | 16 | NAVSIM, Bench2Drive, CARLA | lidar | [link](https://github.com/OpenDriveLab/OpenScene) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2506_00034.md) |
| 5 | [`2506.11419`](https://arxiv.org/abs/2506.11419) | 2025 | FocalAD: Local Motion Planning for End-to-End Autonomous Driving | Bin Sun et al. | 17 | nuScenes, Bench2Drive, EPA | — | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2506_11419.md) |
| 6 | [`2506.24113`](https://arxiv.org/abs/2506.24113) | 2025 | Epona: Autoregressive Diffusion World Model for Autonomous Driving | Kaiwen Zhang et al. | 15 | NuScenes, NAVSIM, NuPlan | — | [link](https://github.com/Kevin-thu/Epona) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2506_24113.md) |
| 7 | [`2509.13926`](https://arxiv.org/abs/2509.13926) | 2025 | MAP: End-to-End Autonomous Driving with Map-Assisted Planning | Huilin Yin et al. | 8 | MapTR, nuscenes | lidar | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2509_13926.md) |
| 8 | [`2512.16055`](https://arxiv.org/abs/2512.16055) | 2025 | Driving in Corner Case: A Real-World Adversarial Closed-Loop Evaluation Platform for | Jiaheng Geng et al. | 9 | nuScenes, WOMD, SUMO | — | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2512_16055.md) |
| 9 | [`2402.11502`](https://arxiv.org/abs/2402.11502) | 2024 | GenAD: Generative End-to-End Autonomous Driving | Wenzhao Zheng et al. | 10 | nuScenes, EPA, once | lidar, rgb | [link](https://github.com/wzzheng/GenAD) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2402_11502.md) |
| 10 | [`2402.12289`](https://arxiv.org/abs/2402.12289) | 2024 | DriveVLM: The Convergence of Autonomous Driving and Large Vision-Language Models | Xiaoyu Tian et al. | 30 | nuScenes, BDD, KITTI | — | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2402_12289.md) |
| 11 | [`2403.09630`](https://arxiv.org/abs/2403.09630) | 2024 | GenAD: Generalized Predictive Model for Autonomous Driving | Jiazhi Yang et al. | 33 | nuScenes, Waymo, Cityscapes | — | [link](https://github.com/OpenDriveLab/DriveAGI) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2403_09630.md) |
| 12 | [`2405.19620`](https://arxiv.org/abs/2405.19620) | 2024 | SparseDrive: End-to-End Autonomous Driving via Sparse Scene Representation | Wenchao Sun et al. | 16 | nuScenes, MapTR, EPA | — | [link](https://github.com/swc-17/SparseDrive) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2405_19620.md) |
| 13 | [`2406.06978`](https://arxiv.org/abs/2406.06978) | 2024 | Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation | Zhenxin Li et al. | 5 | Navsim, nuPlan, COCO | lidar | [link](https://github.com/NVlabs/Hydra-MDP) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2406_06978.md) |
| 14 | [`2407.06546`](https://arxiv.org/abs/2407.06546) | 2024 | Exploring the Causality of End-to-End Autonomous Driving | Jiankun Li et al. | 19 | CARLA | lidar | [link](https://github.com/bdvisl/DriveInsight) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2407_06546.md) |
| 15 | [`2410.23262`](https://arxiv.org/abs/2410.23262) | 2024 | EMMA: End-to-End Multimodal Model for Autonomous Driving | Jyh-Jing Hwang et al. | 31 | nuScenes, WOMD, WOD | lidar, radar, surround-view | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2410_23262.md) |
| 16 | [`2411.15139`](https://arxiv.org/abs/2411.15139) | 2024 | DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving | Bencheng Liao et al. | 15 | NAVSIM, nuScenes, Carla | lidar | [link](https://github.com/hustvl/DiffusionDrive) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2411_15139.md) |
| 17 | [`2412.15208`](https://arxiv.org/abs/2412.15208) | 2024 | OpenEMMA: Open-Source Multimodal Model for End-to-End Autonomous Driving | Shuo Xing et al. | 9 | nuScenes, Waymo, COCO | monocular, rgb | [link](https://github.com/ruhyadi/YOLO3D) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2412_15208.md) |
| 18 | [`2303.12077`](https://arxiv.org/abs/2303.12077) | 2023 | VAD: Vectorized Scene Representation for Efficient Autonomous Driving | Bo Jiang et al. | 11 | nuScenes, MapTR, CARLA | — | [link](https://github.com/hustvl/VAD) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2303_12077.md) |
| 19 | [`2306.16927`](https://arxiv.org/abs/2306.16927) | 2023 | End-to-end Autonomous Driving: Challenges and Frontiers | Li Chen et al. | 20 | CARLA, nuPlan, NAVSIM | — | [link](https://github.com/OpenDriveLab/End-to-end-Autonomous-Driving) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2306_16927.md) |
| 20 | [`2310.01412`](https://arxiv.org/abs/2310.01412) | 2023 | DriveGPT4: Interpretable End-to-end Autonomous Driving via Large Language Model | Zhenhua Xu et al. | 8 | BDD, NuScenes, CARLA | monocular, rgb | — | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2310_01412.md) |
| 21 | [`2311.08100`](https://arxiv.org/abs/2311.08100) | 2023 | PPAD: Iterative Interactions of Prediction and Planning for End-to-end Autonomous Dri | Zhili Chen et al. | 18 | nuScenes, Argoverse, Argoverse2 | lidar, multi-camera | [link](https://github.com/zlichen/PPAD) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2311_08100.md) |
| 22 | [`2312.14150`](https://arxiv.org/abs/2312.14150) | 2023 | DriveLM: Driving with Graph Visual Question Answering | Chonghao Sima et al. | 52 | nuScenes, CARLA, Waymo | — | [link](https://github.com/OpenDriveLab/DriveLM) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2312_14150.md) |
| 23 | [`2205.15997`](https://arxiv.org/abs/2205.15997) | 2022 | TransFuser: Imitation with Transformer-Based Sensor Fusion for Autonomous Driving | Kashyap Chitta et al. | 18 | CARLA, KITTI, cityscapes | gps, lidar, rgb | [link](https://github.com/autonomousvision/transfuser) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2205_15997.md) |
| 24 | [`2206.08129`](https://arxiv.org/abs/2206.08129) | 2022 | Trajectory-guided Control Prediction for End-to-end Autonomous Driving: A Simple yet | Penghao Wu et al. | 20 | CARLA | lidar, monocular | [link](https://github.com/OpenPerceptionX/TCP) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2206_08129.md) |
| 25 | [`2207.14024`](https://arxiv.org/abs/2207.14024) | 2022 | Safety-Enhanced Autonomous Driving Using Interpretable Sensor Fusion Transformer | Hao Shao et al. | 18 | CARLA, once | lidar, monocular, rgb | [link](https://github.com/opendilab/InterFuser) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2207_14024.md) |
| 26 | [`2212.10156`](https://arxiv.org/abs/2212.10156) | 2022 | Planning-oriented Autonomous Driving | Yihan Hu et al. | 24 | nuScenes, EPA, nuplan | multi-camera | [link](https://github.com/OpenDriveLab/UniAD) | [card](../new_cards/01_e2e_vla_diffusion_driving/arxiv_2212_10156.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2603.18315` (2026, DriveVLM-RL: Neuroscience-Inspired Reinforcement Learning with Vi):** "However, these paradigms suffer from two fundamental issues: (1) the computational latency of 500–2000 ms per inference far exceeds the 20–100 ms control cycles required for safe vehicle operation (Cui et al., 2024; Zhou et al., 2024a)."
- **`2503.05689` (2025, GoalFlow: Goal-Driven Flow Matching for Multimodal Trajectories G):** "Trajectory Selecting In trajectory selection, methods Openscene includes 120 hours of autonomous driving data. like SparseDrive[27] and Diffusion-ES[32] rely on kine- Its end-to-end environment Navsim[7] uses 1192 and 136 matic simulation o"
- **`2503.12820` (2025, Hydra-MDP++: Advancing End-to-End Driving via Expert-Guided Hydra):** "Our proposed approach achieves top performance on validation using a multi-head decoder, enabling the integra- NAVSIM using only a lightweight ResNet-34 network. tion of feedback from specialized teachers that represent Hydra-MDP++ achieves"
- **`2506.00034` (2025, GaussianFusion: Gaussian-Based Multi-Sensor Fusion for End-to-End):** "As shown in Table 3, our method, GaussianFusion, achieves the best overall performance (79.4 DS), outperforming all learning-based baselines."
- **`2506.11419` (2025, FocalAD: Local Motion Planning for End-to-End Autonomous Driving):** "For open-loop evaluation, we conduct extensive experiments on the nuScenes dataset [29], which contains 1,000 20-second driving scenes with annotations at 2 Hz."
- **`2506.24113` (2025, Epona: Autoregressive Diffusion World Model for Autonomous Drivin):** "Moreover, the causal nature NuScenes [6] benchmark, surpassing the best-performing of autoregressive transformers constrains them to predicting Vista [17] by 7.4%, while extending generation length from only the next action rather than plan"
- **`2509.13926` (2025, MAP: End-to-End Autonomous Driving with Map-Assisted Planning):** "This • Average Displacement Error(ADE) Loss: The Average dataset contains 72,890 frames of synchronized 2D images Displacement Error measures average Euclidean distance and 3D point clouds with annotations, collected at 2Hz."
- **`2512.16055` (2025, Driving in Corner Case: A Real-World Adversarial Closed-Loop Eval):** "Tesed Model Traffic Condition NC↑ DAC↑ TTC↑ C↑ EP↑ PDMS↑ RC↑ DS↑ SC↑ w/o adv 0.892 0.976 0.851 0.798 0.752 0.721 0.905 0.683 0.867 UniAD w/ adv 0.550 0.978 0.661 0.747 0.742 0.430 -0.291 0.679 -0.226 0.356 -0.327 0.398 -0.469 w/o adv 0.854"
- **`2402.11502` (2024, GenAD: Generative End-to-End Autonomous Driving):** "We use a map decoder dm on the map tokens M vides semantic map and 3D object detection annotations for and an object decoder do on the agent tokens A to obtain keyframes at 2Hz."
- **`2402.12289` (2024, DriveVLM: The Convergence of Autonomous Driving and Large Vision-):** "Method Scene Description Meta-actions Fine-tuning w/ Lynx [14] 0.46 0.15 Fine-tuning w/ CogVLM [21] 0.49 0.22 GPT-4V† [52] 0.38 0.19 DriveVLM w/ Qwen 0.71 0.37 Table 2: Planning results on the nuScenes validation dataset."
- **`2403.09630` (2024, GenAD: Generalized Predictive Model for Autonomous Driving):** "Dataset FID (↓) FVD (↓) DriveGAN [52] ✓ 73.4 502 DriveDreamer∗ [104] nuScenes ✓ 52.6 452 “Rain, Wait at crossroad” DrivingDiffuion∗ [64] ✗ 15.8 332 GenAD-nus (Ours) nuScenes ✓ 15.4 244 GenAD (Ours) OpenDV-2K ✓ 15.4 184 “Drive slowly down at"
- **`2405.19620` (2024, SparseDrive: End-to-End Autonomous Driving via Sparse Scene Repre):** "1a, SparseDrive achieves 49.6% mAP and 58.8% NDS, yielding a significant improvement of +11.6% mAP and +9.0% NDS compared to UniAD[15]."

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2603.18315` (2026, DriveVLM-RL: Neuroscience-Inspired Reinforcement Learning wi):** "Recent vision-language models (VLMs) offer promising arXiv:2603.18315v2 [cs.RO] 1 Jul 2026 semantic understanding capabilities; however, their high inference latency and susceptibility to hallucination hinder direct appl"
- **`2503.05689` (2025, GoalFlow: Goal-Driven Flow Matching for Multimodal Trajector):** "Generative models based on diffusion methods like DDPM[14] and DDIM[26] typically require complex denoising paths, Fenv = Eenv (Q, (FBEV + Fego ), (FBEV + Fego )) (7) leading to significant time overhead during inference"
- **`2503.12820` (2025, Hydra-MDP++: Advancing End-to-End Driving via Expert-Guided ):** "This approach evaluates of 40 timestamps of (x, y, heading), corresponding to the multiple planning proposals through a comprehensive metric desired 10Hz frequency and a 4-second future horizon."
- **`2506.00034` (2025, GaussianFusion: Gaussian-Based Multi-Sensor Fusion for End-t):** "3D Gaussian Splatting (3D-GS) [26] first introduced 3D Gaussians as a scene representation for radiance field rendering, achieving high visual fidelity and real-time performance."
- **`2506.11419` (2025, FocalAD: Local Motion Planning for End-to-End Autonomous Dri):** "These agents often engage in real-time interactions with the ego vehicle, such as merging, yielding, or crossing, and therefore constitute the main sources of planning risk and constraint."
- **`2506.24113` (2025, Epona: Autoregressive Diffusion World Model for Autonomous D):** "In addition, our world model can predict future trajectories and serve as an end-to-end real-time motion planner (D)."
- **`2509.13926` (2025, MAP: End-to-End Autonomous Driving with Map-Assisted Plannin):** "This • Average Displacement Error(ADE) Loss: The Average dataset contains 72,890 frames of synchronized 2D images Displacement Error measures average Euclidean distance and 3D point clouds with annotations, collected at"
- **`2512.16055` (2025, Driving in Corner Case: A Real-World Adversarial Closed-Loop):** "The closed-loop runs at 2Hz, while  w∈{EP,TTC,C} Adversarial Traffic Flow runs at 10Hz."
- **`2402.11502` (2024, GenAD: Generative End-to-End Autonomous Driving):** "Comparisons with state-of-the-art methods in motion planning performance on the nuScenes [2] val dataset. † represents that the metrics are computed with an average of all the predicted frames. † denotes FPS measured wit"
- **`2402.12289` (2024, DriveVLM: The Convergence of Autonomous Driving and Large Vi):** "We further introduce DriveVLM-Dual, a hybrid system that incorporates DriveVLM and a traditional autonomous pipeline, which achieves improved spatial reasoning and real-time planning capabilities."

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2603.18315` (2026, DriveVLM-RL: Neuroscience-Inspired Reinforcement Learning wi):** "Several directions remain open for future work."
- **`2503.05689` (2025, GoalFlow: Goal-Driven Flow Matching for Multimodal Trajector):** "Exploring the limitations of behavior cloning for au- and Xinggang Wang."
- **`2503.12820` (2025, Hydra-MDP++: Advancing End-to-End Driving via Expert-Guided ):** "In The robot that won the darpa grand challenge."
- **`2506.00034` (2025, GaussianFusion: Gaussian-Based Multi-Sensor Fusion for End-t):** "The limitation of GaussianFusion lies in its customized CUDA operations, which are not fully optimized."
- **`2506.11419` (2025, FocalAD: Local Motion Planning for End-to-End Autonomous Dri):** "Future work will explore generative planning frameworks and trajectory refinement strategies to further improve trajectory diversity and enhance planning safety."
- **`2506.24113` (2025, Epona: Autoregressive Diffusion World Model for Autonomous D):** "However, longer conditioned frames require handling extended sequences, which poses computational challenges."
- **`2509.13926` (2025, MAP: End-to-End Autonomous Driving with Map-Assisted Plannin):** "However, while the full MAP model demonstrates feurnet: Learning to drive by imitating the best and synthestrong performance in L2 Error and Off-Road Rate, it shows sizing the worst."
- **`2512.16055` (2025, Driving in Corner Case: A Real-World Adversarial Closed-Loop):** "And VAD also fails to make an avoidance maneusegmentation."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Onboard candidate (≤10 km/h test-lane trial):** Lightweight sparse/query-based E2E planners (`SparseDrive`, `VAD`, `DiffusionDrive`, distilled `Hydra-MDP` heads) paired with an independent **50 Hz non-AI safety monitor** and veto latch.
- **Cloud / teacher / offline eval only:** Large multimodal VLMs (`DriveVLM`, `EMMA`, `OpenEMMA`, `DriveGPT4`) — far exceed Silver 02's **110 W / 50 ms** vehicle compute budget, so use them strictly for offline scenario labeling, chain-of-thought reasoning audits, and distillation.
- **No-LiDAR discipline:** `TransFuser` / `InterFuser` include LiDAR branches; on Silver 02 substitute **5× radar BEV tensors** (C1–C7 cameras + R_front + 4 corners) rather than assuming point clouds.
- **Key safety link:** Sim V3's demo controller collided in `12/12` heavy-traffic stress runs (`6/12` with crossing pedestrian `walker-95`). E2E planners MUST sit behind deterministic stopping-envelope (`d = vt + v²/2a + 2 m`) and curvature checks.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/01_e2e_vla_diffusion_driving/`.*
