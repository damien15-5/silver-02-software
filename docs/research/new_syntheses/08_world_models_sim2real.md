# 08 — World Models, 3D Gaussian Splatting & Sim2Real Adaptation

> **Milestone M3a Synthesis** | Tier 2 — Lagos Operational Reality & Safety | Strictly grounded in verbatim extracted text from **18 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 true papers

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **18** |
| Total Pages | **338** (mean 18.8 pp./paper) |
| Disk Footprint (PDFs) | **259.7 MiB** |
| Extracted Plain Text | **2,247,637 chars** |
| Publication Year Span | **2017–2025** |
| Papers w/ Verbatim Metric Excerpts | **18 / 18** |
| Papers w/ Verbatim Compute/Latency Excerpts | **16 / 18** |
| Papers w/ Detected Code/Repo URLs | **12 / 18** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **18 / 18** |
| Top Detected Datasets/Benchmarks | `nuScenes` (10), `CARLA` (6), `KITTI` (5), `Waymo` (3), `nuplan` (2), `Carla` (2), `once` (2), `Once` (2) |
| Top Detected Sensor/Modality Keywords | `rgb` (10), `lidar` (8), `multi-camera` (2), `monocular` (2), `gps` (1), `surround-view` (1) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2507.00236`](https://arxiv.org/abs/2507.00236) | 2025 | Sim2Real Diffusion: Leveraging Foundation Vision Language Models for Adaptive Automat | Chinmay Vilas Samak et al. | 8 | — | rgb | — | [card](../new_cards/08_world_models_sim2real/arxiv_2507_00236.md) |
| 2 | [`2507.00603`](https://arxiv.org/abs/2507.00603) | 2025 | World4Drive: End-to-End Autonomous Driving via Intention-aware Physical Latent World | Yupeng Zheng et al. | 10 | nuScenes, NavSim, Maptr | rgb | [link](https://github.com/ucaszyp/World4Drive) | [card](../new_cards/08_world_models_sim2real/arxiv_2507_00603.md) |
| 3 | [`2510.19195`](https://arxiv.org/abs/2510.19195) | 2025 | Rethinking Driving World Model as Synthetic Data Generator for Perception Tasks | Kai Zeng et al. | 28 | nuScenes, Once | rgb | [link](https://github.com/wm-research/Dream4Drive) | [card](../new_cards/08_world_models_sim2real/arxiv_2510_19195.md) |
| 4 | [`2401.01339`](https://arxiv.org/abs/2401.01339) | 2024 | Street Gaussians: Modeling Dynamic Urban Scenes with Gaussian Splatting | Yunzhi Yan et al. | 26 | Waymo, KITTI, CARLA | lidar | — | [card](../new_cards/08_world_models_sim2real/arxiv_2401_01339.md) |
| 5 | [`2403.06845`](https://arxiv.org/abs/2403.06845) | 2024 | DriveDreamer-2: LLM-Enhanced World Models for Diverse Driving Video Generation | Guosheng Zhao et al. | 24 | nuScenes | — | [link](https://github.com/SongweiGe/TATS) | [card](../new_cards/08_world_models_sim2real/arxiv_2403_06845.md) |
| 6 | [`2405.17398`](https://arxiv.org/abs/2405.17398) | 2024 | Vista: A Generalizable Driving World Model with High Fidelity and Versatile Controlla | Shenyuan Gao et al. | 31 | nuScenes, Waymo | — | [link](https://github.com/OpenDriveLab/Vista) | [card](../new_cards/08_world_models_sim2real/arxiv_2405_17398.md) |
| 7 | [`2410.18238`](https://arxiv.org/abs/2410.18238) | 2024 | CARLA2Real: a tool for reducing the sim2real appearance gap in CARLA simulator | Stefanos Pasios et al. | 23 | CARLA, Cityscapes, KITTI | rgb | [link](https://github.com/carla-simulator/scenariorunner) | [card](../new_cards/08_world_models_sim2real/arxiv_2410_18238.md) |
| 8 | [`2412.01718`](https://arxiv.org/abs/2412.01718) | 2024 | HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulator for Autonomous Driving | Hongyu Zhou et al. | 24 | KITTI, Waymo, nuScenes | lidar, monocular, rgb | — | [card](../new_cards/08_world_models_sim2real/arxiv_2412_01718.md) |
| 9 | [`2308.01898`](https://arxiv.org/abs/2308.01898) | 2023 | UniSim: A Neural Closed-Loop Sensor Simulator | Ze Yang et al. | 22 | CARLA, Kitti | lidar, rgb | [link](https://github.com/NVlabs/instant-ngp) | [card](../new_cards/08_world_models_sim2real/arxiv_2308_01898.md) |
| 10 | [`2309.09777`](https://arxiv.org/abs/2309.09777) | 2023 | DriveDreamer: Towards Real-world-driven World Models for Autonomous Driving | Xiaofeng Wang et al. | 15 | nuScenes | — | — | [card](../new_cards/08_world_models_sim2real/arxiv_2309_09777.md) |
| 11 | [`2309.17080`](https://arxiv.org/abs/2309.17080) | 2023 | GAIA-1: A Generative World Model for Autonomous Driving | Anthony Hu et al. | 25 | — | rgb | [link](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | [card](../new_cards/08_world_models_sim2real/arxiv_2309_17080.md) |
| 12 | [`2310.02601`](https://arxiv.org/abs/2310.02601) | 2023 | MagicDrive: Street View Generation with Diverse 3D Geometry Control | Ruiyuan Gao et al. | 20 | nuScenes, coco | lidar, multi-camera | — | [card](../new_cards/08_world_models_sim2real/arxiv_2310_02601.md) |
| 13 | [`2310.08117`](https://arxiv.org/abs/2310.08117) | 2023 | DUSA: Decoupled Unsupervised Sim2Real Adaptation for Vehicle-to-Everything Collaborat | Xianghao Kong et al. | 12 | CARLA, SUMO | lidar | [link](https://github.com/refkxh/DUSA) | [card](../new_cards/08_world_models_sim2real/arxiv_2310_08117.md) |
| 14 | [`2311.15260`](https://arxiv.org/abs/2311.15260) | 2023 | NeuRAD: Neural Rendering for Autonomous Driving | Adam Tonderski et al. | 20 | nuScenes, KITTI, Argoverse 2 | lidar, rgb | [link](https://github.com/fundamentalvision/BEVFormer) | [card](../new_cards/08_world_models_sim2real/arxiv_2311_15260.md) |
| 15 | [`2311.16038`](https://arxiv.org/abs/2311.16038) | 2023 | OccWorld: Learning a 3D Occupancy World Model for Autonomous Driving | Wenzhao Zheng et al. | 11 | nuScenes, Occ3D, Maptr | lidar | [link](https://github.com/huang-yh/SelfOcc) | [card](../new_cards/08_world_models_sim2real/arxiv_2311_16038.md) |
| 16 | [`2312.07920`](https://arxiv.org/abs/2312.07920) | 2023 | DrivingGaussian: Composite Gaussian Splatting for Surrounding Dynamic Autonomous Driv | Xiaoyu Zhou et al. | 16 | nuScenes, KITTI, once | lidar, monocular, multi-camera | [link](https://github.com/VDIGPKU/DrivingGaussian) | [card](../new_cards/08_world_models_sim2real/arxiv_2312_07920.md) |
| 17 | [`2202.07133`](https://arxiv.org/abs/2202.07133) | 2022 | Sim-to-Real Domain Adaptation for Lane Detection and Classification in Autonomous Dri | Chuqing Hu et al. | 7 | CARLA | — | [link](https://github.com/anita-hu/sim2real-lane-detection) | [card](../new_cards/08_world_models_sim2real/arxiv_2202_07133.md) |
| 18 | [`1711.03938`](https://arxiv.org/abs/1711.03938) | 2017 | CARLA: An Open Urban Driving Simulator | Alexey Dosovitskiy et al. | 16 | CARLA | gps, rgb | — | [card](../new_cards/08_world_models_sim2real/arxiv_1711_03938.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2507.00236` (2025, Sim2Real Diffusion: Leveraging Foundation Vision Language Models ):** "Our experiments autonomy algorithms that operate flawlessly in simulation indicate that the proposed framework is capable of bridging suffer from performance degradation when exposed to real- the perceptual sim2real gap by over 40%. world v"
- **`2507.00603` (2025, World4Drive: End-to-End Autonomous Driving via Intention-aware Ph):** "Autonomous Driving World Models unsupervised method, our method significantly reduces av- World models in autonomous driving aim to predict scene erage planning displacement error by 18.2% (from 0.61m evolution following various actions."
- **`2510.19195` (2025, Rethinking Driving World Model as Synthetic Data Generator for Pe):** "The normal map N ∈ RH×W ×3 is then derived from the depth map."
- **`2401.01339` (2024, Street Gaussians: Modeling Dynamic Urban Scenes with Gaussian Spl):** "3D GS [19] NSG [39] MARS [64] EmerNeRF [69] Ours PSNR↑ 29.64 28.31 29.75 30.87 34.61 SSIM↑ 0.918 0.862 0.886 0.905 0.938 LPIPS↓ 0.117 0.346 0.264 0.133 0.079 PSNR*↑ 21.25 24.32 26.54 21.67 30.23 FPS↑ 205 0.47 0.68 0.21 135 Street Gaussians"
- **`2403.06845` (2024, DriveDreamer-2: LLM-Enhanced World Models for Diverse Driving Vid):** "Following [59,61], we preprocess the nuScenes dataset to calculate 12Hz annotations."
- **`2405.17398` (2024, Vista: A Generalizable Driving World Model with High Fidelity and):** "8 Ground Truth ground Action1 L2 Error: 0.94 Reward: 0.88 truth Action2 L2 Error: 1.36 Reward: 0.90 with 1 prior with 2 priors with 3 priors Figure 10: [Left]: Average reward on Waymo Figure 11: Effect of dynamic priors."
- **`2410.18238` (2024, CARLA2Real: a tool for reducing the sim2real appearance gap in CA):** "This tool enhances the output of CARLA in near real-time, achieving a frame rate of 13 FPS, translating it to the visual style and realism of real-world datasets such as Cityscapes, KITTI, and Mapillary Vistas."
- **`2412.01718` (2024, HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulator fo):** "We apply 50% we evaluate on are used as training sequences for QD-3DT."
- **`2308.01898` (2023, UniSim: A Neural Closed-Loop Sensor Simulator):** "In practice, we optimize 95% of the rays within each batch LiDAR simulation: LiDAR point clouds encode 3D that have smallest depth error."
- **`2309.09777` (2023, DriveDreamer: Towards Real-world-driven World Models for Autonomo):** "To further validate the generation quality, we extract and pedestrian crossing) corresponding to 12Hz frames, 4K traffic conditions (from the nuScenes training set) to which are then projected onto the image plane."
- **`2309.17080` (2023, GAIA-1: A Generative World Model for Autonomous Driving):** "To further reduce the sequence length of our world model we temporally subsample videos from 25Hz to 6.25Hz."
- **`2310.02601` (2023, MagicDrive: Street View Generation with Diverse 3D Geometry Contr):** "BEV map 3D box Camera pose + + = Sunny ☀ Rainy 🌧 ..."

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2507.00236` (2025, Sim2Real Diffusion: Leveraging Foundation Vision Language Mo):** "However, existing sim2real transfer methods struggle to address the autonomy-oriented arXiv:2507.00236v4 [cs.RO] 18 Sep 2026 requirements of balancing: (i) conditioned domain adaptation, (ii) robust performance with limi"
- **`2507.00603` (2025, World4Drive: End-to-End Autonomous Driving via Intention-awa):** "The selector employs recon- gies [13, 16], we employ displacement error (L2) and collistruction loss between the selected latent and the actual latent to sion rate (CR) as evaluation metrics for the predicted trajecself-"
- **`2401.01339` (2024, Street Gaussians: Modeling Dynamic Urban Scenes with Gaussia):** "The explicit representation allows easy composition of object vehicles and background, which in turn allows for scene editing operations and render- ing at 135 FPS (1066 * 1600 resolution) within half an hour of training"
- **`2403.06845` (2024, DriveDreamer-2: LLM-Enhanced World Models for Diverse Drivin):** "With a frame rate of 12Hz, this accumulates to around 1 million video frames available for training."
- **`2405.17398` (2024, Vista: A Generalizable Driving World Model with High Fidelit):** "2 shows, Vista acquires the ability to anticipate realistic futures at 10 Hz and 576×1024 pixels, and obtains versatile action controllability across various levels of granularity."
- **`2410.18238` (2024, CARLA2Real: a tool for reducing the sim2real appearance gap ):** "This tool enhances the output of CARLA in near real-time, achieving a frame rate of 13 FPS, translating it to the visual style and realism of real-world datasets such as Cityscapes, KITTI, and Mapillary Vistas."
- **`2412.01718` (2024, HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulat):** "1 HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulator for Autonomous Driving Hongyu Zhou Longzhong Lin Jiabao Wang Yichong Lu Dongfeng Bai Bingbing Liu Yue Wang Andreas Geiger Yiyi Liao Abstract—In the past fe"
- **`2308.01898` (2023, UniSim: A Neural Closed-Loop Sensor Simulator):** "This also enables using a smaller codes instance-specific geometry and appearance, while the f , which significantly reduces the inference time [72,74]."
- **`2309.09777` (2023, DriveDreamer: Towards Real-world-driven World Models for Aut):** "The videos have a frame rate of 12Hz, re- izations are in supplement)."
- **`2309.17080` (2023, GAIA-1: A Generative World Model for Autonomous Driving):** "To further reduce the sequence length of our world model we temporally subsample videos from 25Hz to 6.25Hz."

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2507.00236` (2025, Sim2Real Diffusion: Leveraging Foundation Vision Language Mo):** "7: Results of sim2real transfer of the end-to-end driving algorithms trained using simulation-only data without any augmentations: (a-e) exemplar instances where the vehicle fails to traverse the path when sim2real diffu"
- **`2507.00603` (2025, World4Drive: End-to-End Autonomous Driving via Intention-awa):** "Ppad: Iterative interactions of prediction and door scenes."
- **`2510.19195` (2025, Rethinking Driving World Model as Synthetic Data Generator f):** "While direct insertion improves performance over real data alone, its results remain inferior to our generative method due to missing realism, such as shadows and reflections."
- **`2401.01339` (2024, Street Gaussians: Modeling Dynamic Urban Scenes with Gaussia):** "This paper introduced Street Gaussians, an explicit scene representation for modeling dynamic urban street scenes."
- **`2403.06845` (2024, DriveDreamer-2: LLM-Enhanced World Models for Diverse Drivin):** "Using the 1st frame image (row 1) as a condition, the diversity of the generated second frame (row 3) is constrained, which closely resembles the ground truth second frame (row 2)."
- **`2405.17398` (2024, Vista: A Generalizable Driving World Model with High Fidelit):** "As an early endeavor, Vista still exhibits some limitations with respect to computation efficiency, quality maintenance, and training scale."
- **`2410.18238` (2024, CARLA2Real: a tool for reducing the sim2real appearance gap ):** "We also compared the effect of the proposed approach with that of a SotA method that does not utilize additional information generated by the game engine."
- **`2412.01718` (2024, HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulat):** "However, strate strong performance on real data."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Offline / Cloud ONLY:** `GAIA-1`, `Vista`, `DriveDreamer`/`v2`, `MagicDrive`, `OccWorld`, `Street Gaussians`, `DrivingGaussian`, `NeuRAD`, `HUGSIM`, `UniSim`, and `CARLA` are **cloud training/validation assets** — never onboard Silver 02's 110 W compute.
- **Practical immediate wins:** Use `CARLA2Real` and Sim2Real lane/domain adaptation to bridge Lagos Sim V3/V4 + `terrain.npy` (`654 × 2547`, 75 m grid) + `silver_env.py` renders toward real dashcam/test-lane imagery.
- **Data flywheel:** As Silver 02 logs `18.9 GB/h` compressed video from its 7 cameras during manual test drives (`151.2 GB / 8 h`), 3DGS (`Street Gaussians` / `DrivingGaussian`) can reconstruct replayable Lagos test-lane twins for closed-loop corner-case testing.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/08_world_models_sim2real/`.*
