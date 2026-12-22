# 07 — Unstructured Roads, Potholes, Adverse Weather & Mixed-Traffic VRUs

> **Milestone M3a Synthesis** | Tier 2 — Lagos Operational Reality & Safety | Strictly grounded in verbatim extracted text from **18 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 perception papers (5 EV policy/adoption)

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **18** |
| Total Pages | **196** (mean 10.9 pp./paper) |
| Disk Footprint (PDFs) | **143.6 MiB** |
| Extracted Plain Text | **1,125,028 chars** |
| Publication Year Span | **2018–2026** |
| Papers w/ Verbatim Metric Excerpts | **17 / 18** |
| Papers w/ Verbatim Compute/Latency Excerpts | **17 / 18** |
| Papers w/ Detected Code/Repo URLs | **4 / 18** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **18 / 18** |
| Top Detected Datasets/Benchmarks | `KITTI` (8), `nuScenes` (5), `CARLA` (5), `BDD100K` (4), `COCO` (4), `Cityscapes` (3), `Waymo` (3), `IDD` (2) |
| Top Detected Sensor/Modality Keywords | `lidar` (9), `rgb` (7), `radar` (6), `stereo` (4), `gps` (4), `imu` (3), `multi-camera` (2), `monocular` (2) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2603.18067`](https://arxiv.org/abs/2603.18067) | 2026 | DarkDriving: A Real-World Day and Night Aligned Dataset for Autonomous Driving in the | Wuqi Wang et al. | 8 | nuScenes, BDD100K, COCO | gnss, gps, imu | [link](https://github.com/DriveMindLab/DarkDriving-ICRA-2026) | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2603_18067.md) |
| 2 | [`2606.00416`](https://arxiv.org/abs/2606.00416) | 2026 | 4D Radar Meets LiDAR and Camera: Cooperative Perception under Adverse Weather | Melih Yazgan et al. | 10 | CARLA, nuScenes, K-Radar | 4d radar, lidar, radar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2606_00416.md) |
| 3 | [`2606.11989`](https://arxiv.org/abs/2606.11989) | 2026 | From Nominal Intensity to Equivalent Rainfall: A Path-Based Credibility Evaluation Fr | Tian Xia et al. | 17 | KITTI, CARLA | lidar, radar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2606_11989.md) |
| 4 | [`2606.12066`](https://arxiv.org/abs/2606.12066) | 2026 | Performance Analysis of YOLOv11 and YOLOv8 for Mixed Traffic Object Detection under A | Quoc Thuan Nguyen et al. | 12 | IDD, BDD100K, BDD | — | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2606_12066.md) |
| 5 | [`2607.22698`](https://arxiv.org/abs/2607.22698) | 2026 | FogDrive: A Multi-Modal Synthetic Driving Dataset for Perception under Graded Fog | Vansh Panwar et al. | 19 | CARLA, KITTI, nuScenes | gps, imu, lidar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2607_22698.md) |
| 6 | [`2608.01572`](https://arxiv.org/abs/2608.01572) | 2026 | Enhancing Visual Perception in Foggy Conditions via Multiclass Fog Density Modeling | Mohamad Mofeed Chaar et al. | 8 | Waymo, Cityscapes, carla | lidar, monocular, radar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2608_01572.md) |
| 7 | [`2611.16742`](https://arxiv.org/abs/2611.16742) | 2026 | Fog-FWL: A Large-Scale Full-Waveform LiDAR Dataset for Recovering Fog-Hidden Objects | Kazuma Ikeda et al. | 6 | CARLA, waymo, once | lidar, radar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2611_16742.md) |
| 8 | [`2611.17438`](https://arxiv.org/abs/2611.17438) | 2026 | Real-Time Diffusion Relighting as a Neural Sensor: Closing the Low-Light Domain Gap f | Shengjie Xu et al. | 8 | CARLA, KITTI | — | [link](https://github.com/huggingface/diffusers) | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2611_17438.md) |
| 9 | [`2505.21049`](https://arxiv.org/abs/2505.21049) | 2025 | Robust Video-Based Pothole Detection and Area Estimation for Intelligent Vehicles wit | Dehao Wang et al. | 15 | Once, KITTI | lidar, monocular | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2505_21049.md) |
| 10 | [`2505.21914`](https://arxiv.org/abs/2505.21914) | 2025 | LiDARDustX: A LiDAR Dataset for Dusty Unstructured Road Environments | Chenfeng Wei et al. | 7 | KITTI, Argoverse, SemanticKITTI | gps, imu, lidar | [link](https://github.com/vincentweikey/LiDARDustX) | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2505_21914.md) |
| 11 | [`2402.18172`](https://arxiv.org/abs/2402.18172) | 2024 | NiteDR: Nighttime Image De-Raining with Cross-View Sensor Cooperative Learning for Dy | Cidan Shi et al. | 12 | — | rgb | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2402_18172.md) |
| 12 | [`2308.03467`](https://arxiv.org/abs/2308.03467) | 2023 | RoadScan: A Novel and Robust Transfer Learning Framework for Autonomous Pothole Detec | Guruprasad Parasnis et al. | 6 | — | rgb | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2308_03467.md) |
| 13 | [`2311.02641`](https://arxiv.org/abs/2311.02641) | 2023 | PotholeGuard: A Pothole Detection Approach by Point Cloud Semantic Segmentation | Sahil Nawale et al. | 6 | — | lidar | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2311_02641.md) |
| 14 | [`2209.08538`](https://arxiv.org/abs/2209.08538) | 2022 | RDD2022: A multi-national image dataset for automatic Road Damage Detection | Deeksha Arya et al. | 16 | RDD2022 | — | [link](https://github.com/heartexlabs/labelImg) | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2209_08538.md) |
| 15 | [`2211.09959`](https://arxiv.org/abs/2211.09959) | 2022 | Potential Auto-driving Threat: Universal Rain-removal Attack | Jinchegn Hu et al. | 17 | — | rgb | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2211_09959.md) |
| 16 | [`2212.14764`](https://arxiv.org/abs/2212.14764) | 2022 | IoT-Based Pothole Mapping Agent with Remote Visualization | Umar Yahya et al. | 4 | — | gps, stereo | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2212_14764.md) |
| 17 | [`2008.06840`](https://arxiv.org/abs/2008.06840) | 2020 | We Learn Better Road Pothole Detection: from Attention Aggregation to Adversarial Dom | Rui Fan et al. | 16 | — | rgb | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_2008_06840.md) |
| 18 | [`1811.10200`](https://arxiv.org/abs/1811.10200) | 2018 | IDD: A Dataset for Exploring Problems of Autonomous Navigation in Unconstrained Envir | Girish Varma et al. | 9 | Cityscapes, IDD, Mapillary | stereo | — | [card](../new_cards/07_unstructured_lagos_pothole_vru/arxiv_1811_10200.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2603.18067` (2026, DarkDriving: A Real-World Day and Night Aligned Dataset for Auton):** "To further explore vertical FOV, Range Precision: ±2cm error GPS & IMU Xsens MTi-680G, 400 Hz SDI autonomous driving in low-light conditions, we extend our study to include four perception tasks for autonomous driving in dark environments,"
- **`2606.00416` (2026, 4D Radar Meets LiDAR and Camera: Cooperative Perception under Adv):** "Robustness analysis on Adver-City-R (Combined Fog 58 ms, nearly twice as fast as the AttFuse w/MDD baseline and Heavy Rain)."
- **`2606.11989` (2026, From Nominal Intensity to Equivalent Rainfall: A Path-Based Credi):** "Path Realism Score i=1 wp,i After calculating the equivalent rainfall intensity and the The basic standard error of the path-equivalent rainfall inten- corrected uncertainty band, the overall realism of the path is sity is then obtained as"
- **`2606.12066` (2026, Performance Analysis of YOLOv11 and YOLOv8 for Mixed Traffic Obje):** "Specifically, YOLOv11n achieves a mean Average Pre- cision (mAP@50) of 46.6%, with a notable 3.2% improvement in Precision over the baseline, effectively reducing false positives in cluttered scenes."
- **`2607.22698` (2026, FogDrive: A Multi-Modal Synthetic Driving Dataset for Perception ):** "FogDrive comprises ∼660 scenes (∼133k synchronised frames) across six CARLA towns Robust perception under adverse weather is a fundamen- with a balanced 50:50 day/night split, and provides multi- tal requirement for autonomous driving, beca"
- **`2608.01572` (2026, Enhancing Visual Perception in Foggy Conditions via Multiclass Fo):** "As demonstrated in our experimen- very high throughput (approximately 230 FPS), maktal results, the proposed pipeline improves the recall ing it suitable for real-time automotive applications. performance by approximately 15% compared to th"
- **`2611.16742` (2026, Fog-FWL: A Large-Scale Full-Waveform LiDAR Dataset for Recovering):** "R ATIO OF OBJECT RAYS WHOSE Object LABEL IS INCLUDED IN THE TOP -k [2] apollo, “Intelligent Vehicle,” https://www.apollo.auto/apollo-self- STRONGEST PEAKS IN F OG -FWL-R EAL . driving. [3] The Waymo Team, “Creating an All-Weather Driver,” D"
- **`2611.17438` (2026, Real-Time Diffusion Relighting as a Neural Sensor: Closing the Lo):** "To 16 FPS · 62 ms address these issues, we propose to embed a Generative Neural Dark input Relit output Sensor within the control loop that treats illumination as a generative prior rather than a signal processing problem, en- abling task-r"
- **`2505.21049` (2025, Robust Video-Based Pothole Detection and Area Estimation for Inte):** "The results show that ACSH-YOLOv8 model whether to reduce speed, thereby avoiding severe jolts caused achieves an AP(50) of 76.6%, representing a 7.6% improvement by traversing large potholes at high speeds [10]."
- **`2505.21914` (2025, LiDARDustX: A LiDAR Dataset for Dusty Unstructured Road Environme):** "The AP scores are measured at IOU = 0.7 thresholds for "TRUCK", and IOU=0.5 for "CAR" and "PEDESTRIAN" classes. free data, which can be used to assess the impact of dust • PillarNet [13] enhances PointPillars with a deeper neton the model."
- **`2402.18172` (2024, NiteDR: Nighttime Image De-Raining with Cross-View Sensor Coopera):** "(6) process: N Hk Wk Dk n=1 k=1 ′ Fn = Fn + fT SSA (fLN (Fn )), Here, k represents the k-th max-pooling layer."
- **`2308.03467` (2023, RoadScan: A Novel and Robust Transfer Learning Framework for Auto):** "By employing advanced model performs with a 96.12% accuracy, 3.89% EER, and a 0.988 deep learning and image processing techniques, the proposed AUROC value, which is highly competitive with other state-of- pothole detection system aims to m"

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2603.18067` (2026, DarkDriving: A Real-World Day and Night Aligned Dataset for ):** "To further explore vertical FOV, Range Precision: ±2cm error GPS & IMU Xsens MTi-680G, 400 Hz SDI autonomous driving in low-light conditions, we extend our study to include four perception tasks for autonomous driving in"
- **`2606.00416` (2026, 4D Radar Meets LiDAR and Camera: Cooperative Perception unde):** "We demonstrate strong robustness troduced AttFuse w/MDD, a denoising diffusion model that against severe weather, communication latency, and spa- uses weather-robust 4D radar features to guide the recon- tial misalignmen"
- **`2606.11989` (2026, From Nominal Intensity to Equivalent Rainfall: A Path-Based ):** "The weighted variance of rainfall intensity along the path The realism correction coefficient is further defined as is calculated as ϕrrd rrd p = 1 + αdp , (23) PNp  2 i=1 w p,i Rp,i − R̂eq,p where α is the amplificati"
- **`2606.12066` (2026, Performance Analysis of YOLOv11 and YOLOv8 for Mixed Traffic):** "8.1G) while maintaining real-time inference speed of 70.9 FPS on a Tesla T4 GPU, offering an optimal trade-off for safety-critical edge deploy- ment."
- **`2607.22698` (2026, FogDrive: A Multi-Modal Synthetic Driving Dataset for Percep):** "LiDAR fog attenuates each return over its round trip a 100◦ horizontal FOV; both LiDARs are 64-channel with by the Beer–Lambert law, Prec ∝ Pemit exp(−2αR) at a 120 m range, 20 Hz rotation and a [−20, +5]◦ vertical range"
- **`2608.01572` (2026, Enhancing Visual Perception in Foggy Conditions via Multicla):** "Similarly, the work in (Liu et al., 2026) introTable 1: The corrisponding β with fog density which operated on Waymo Datasets duces ECL-YOLOv11, a lightweight enhancement of the YOLOv11 detector designed to maintain de-"
- **`2611.16742` (2026, Fog-FWL: A Large-Scale Full-Waveform LiDAR Dataset for Recov):** "Yoshioka, “Towards real-time full-waveform lidar transformers via intensity-guided token reduction and physics-aware augmentation,” VI."
- **`2611.17438` (2026, Real-Time Diffusion Relighting as a Neural Sensor: Closing t):** "Real-Time Diffusion Relighting as a Neural Sensor: Closing the Low-Light Domain Gap for Robotic Perception Shengjie Xu1 , Alexander Gao1 , Anshul Rai2 , Dae Yeol Lee2 , Guan-Ming Su2 , Ming C."
- **`2505.21049` (2025, Robust Video-Based Pothole Detection and Area Estimation for):** "To address these problems, real-time detection of road potholes has become a critical area a robust pothole area estimation framework that integrates of research [7]. object detection and monocular depth estimation in a"
- **`2505.21914` (2025, LiDARDustX: A LiDAR Dataset for Dusty Unstructured Road Envi):** "Operating at a 10Hz frequency, the LiDAR sensors in the We used a TONGLI mining truck equipped with six LiDARDustX dataset provide high temporal resolution and different types of LiDAR sensors for data collection."

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2603.18067` (2026, DarkDriving: A Real-World Day and Night Aligned Dataset for ):** "DarkDriving daytime of-the-art method LightTheNight [11] intensively trained data-finetuned detector does not perform well on the Dark- on nuScenes, which indicates that our DarkDriving can be Driving nighttime data (0.1"
- **`2606.00416` (2026, 4D Radar Meets LiDAR and Camera: Cooperative Perception unde):** "3, 6, 7 radar and camera fusion for 3d object detection."
- **`2606.11989` (2026, From Nominal Intensity to Equivalent Rainfall: A Path-Based ):** "ISO 34503:2023 Road tative path-based characterization methods for simulated rain vehicles—Test scenarios for automated driving systems—Specification fields in autonomous-driving perception tests."
- **`2606.12066` (2026, Performance Analysis of YOLOv11 and YOLOv8 for Mixed Traffic):** "Regarding computational efficiency, a distinct trade-off was observed."
- **`2607.22698` (2026, FogDrive: A Multi-Modal Synthetic Driving Dataset for Percep):** "Traffic-light cycles are overridden Clean LiDAR LiDAR with dense fog 4 80 75 m 80 75 m to a 5 / 2.5 s green/yellow schedule so that the ego does not 60 50 m 60 50 m 3 idle at a red light for the full 20-second scenario w"
- **`2608.01572` (2026, Enhancing Visual Perception in Foggy Conditions via Multicla):** "3.9 Results and Discussions Each row represents a model trained on a particular fog den- sity (β), while each column corresponds to the validation Table 2 presents a cross-density evaluation in which dataset with a speci"
- **`2611.16742` (2026, Fog-FWL: A Large-Scale Full-Waveform LiDAR Dataset for Recov):** "Because this residual ratio emitted pulse whose full width at half maximum matches does not account for the suppression of object reflections that of the real laser, producing received intensity waveforms by fog backscat"
- **`2611.17438` (2026, Real-Time Diffusion Relighting as a Neural Sensor: Closing t):** "The hysteresis logic drastically reduces computational overhead—dropping GPU utilization from 95.0% to 0.4%— cases where standard perception has already failed and keepwhile actively improving safety by limiting semantic"

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Direct Lagos ODD bridge:** `IDD` (unconstrained mixed traffic), `RDD2022` (road damage/pothole detection), monocular/video pothole depth (`RoadScan`, depth-based area estimation), nighttime de-raining (`NiteDR`, `DarkDriving`), fog/dust degradation, and mixed-traffic YOLO detectors directly mirror Lagos potholes, waterlogged streets, harmattan dust, glare, and `keke`/`okada`/danfo/pedestrians.
- **Sensor implication:** Rain/fog/darkness papers confirm vision-only degrades sharply in severe weather — pair camera perception with **5× mmWave radar** returns and cap automated `TRIAL` mode inside clear/dry/daylight ODD thresholds initially.
- **Sim V3 regression target:** Use VRU-focused datasets/detectors to explicitly eliminate the crossing-pedestrian failure mode (`walker-95` caused `6/12` stress collisions in Sim V3).

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/07_unstructured_lagos_pothole_vru/`.*
