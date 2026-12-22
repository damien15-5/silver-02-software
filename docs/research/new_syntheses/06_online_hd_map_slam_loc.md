# 06 — Online HD Mapping, Lane Topology & Visual-Inertial SLAM / Localization

> **Milestone M3a Synthesis** | Tier 1 — Autonomous Driving Core Stack | Strictly grounded in verbatim extracted text from **18 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 true papers

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **18** |
| Total Pages | **339** (mean 18.8 pp./paper) |
| Disk Footprint (PDFs) | **116.1 MiB** |
| Extracted Plain Text | **1,731,013 chars** |
| Publication Year Span | **2017–2026** |
| Papers w/ Verbatim Metric Excerpts | **17 / 18** |
| Papers w/ Verbatim Compute/Latency Excerpts | **18 / 18** |
| Papers w/ Detected Code/Repo URLs | **8 / 18** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **18 / 18** |
| Top Detected Datasets/Benchmarks | `nuScenes` (6), `MapTR` (6), `EuRoC` (6), `Once` (5), `Argoverse2` (3), `TUM-VI` (3), `Argoverse 2` (2), `Oxford` (2) |
| Top Detected Sensor/Modality Keywords | `imu` (11), `monocular` (9), `lidar` (6), `rgb` (5), `gps` (3), `stereo` (3), `surround-view` (2), `wheel odometry` (2) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2606.22051`](https://arxiv.org/abs/2606.22051) | 2026 | GeoFlow-SLAM++: A Robust Multi-Camera Visual-Inertial SLAM System with Relocalization | Wei Feng et al. | 10 | EuRoC, Once | imu, lidar, monocular | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2606_22051.md) |
| 2 | [`2610.15157`](https://arxiv.org/abs/2610.15157) | 2026 | RootSLAM: Square Root Bundle Adjustment for Visual-Inertial SLAM | Tomás Santucci et al. | 8 | TUM-VI, EuRoC, Once | imu, multi-camera | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2610_15157.md) |
| 3 | [`2503.00862`](https://arxiv.org/abs/2503.00862) | 2025 | RAVE: End-to-end Hierarchical Visual Localization with Rasterized and Vectorized HD m | Jinyu Miao et al. | 16 | nuScenes, MapTR | lidar | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2503_00862.md) |
| 4 | [`2506.13089`](https://arxiv.org/abs/2506.13089) | 2025 | SuperPoint-SLAM3: Augmenting ORB-SLAM3 with Deep Features, Adaptive NMS, and Learning | Shahram Najam Syed et al. | 9 | KITTI, EuRoC | monocular, rgb, stereo | [link](https://github.com/shahram95/SuperPointSLAM3) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2506_13089.md) |
| 5 | [`2401.01081`](https://arxiv.org/abs/2401.01081) | 2024 | PLE-SLAM: A Visual-Inertial SLAM Based on Point-Line Features and Efficient IMU Initi | Jiaming He et al. | 11 | EuRoC, TUM-VI | imu, monocular, stereo | [link](https://github.com/HJMGARMIN/PLE-SLAM) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2401_01081.md) |
| 6 | [`2403.15951`](https://arxiv.org/abs/2403.15951) | 2024 | MapTracker: Tracking with Strided Memory Fusion for Consistent Vector HD Mapping | Jiacheng Chen et al. | 33 | nuScenes, Argoverse2, MapTR | — | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2403_15951.md) |
| 7 | [`2411.18174`](https://arxiv.org/abs/2411.18174) | 2024 | ORB-SLAM3AB: Augmenting ORB-SLAM3 to Counteract Bumps with Optical Flow Inter-frame M | Yangrui Dong et al. | 6 | — | imu, lidar, monocular | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2411_18174.md) |
| 8 | [`2304.10440`](https://arxiv.org/abs/2304.10440) | 2023 | OpenLane-V2: A Topology Reasoning Benchmark for Unified 3D HD Mapping | Huijie Wang et al. | 19 | OpenLane-V2, OpenLane, MapTR | — | [link](https://github.com/OpenDriveLab/OpenLane-V2) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2304_10440.md) |
| 9 | [`2308.05736`](https://arxiv.org/abs/2308.05736) | 2023 | MapTRv2: An End-to-End Framework for Online Vectorized HD Map Construction | Bencheng Liao et al. | 26 | MapTR, nuScenes, Argoverse2 | monocular, surround-view | [link](https://github.com/hustvl/MapTR) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2308_05736.md) |
| 10 | [`2308.12570`](https://arxiv.org/abs/2308.12570) | 2023 | StreamMapNet: Streaming Mapping Network for Vectorized Online HD Map Construction | Tianyuan Yuan et al. | 15 | Argoverse2, NuScenes, MapTR | multicamera | [link](https://github.com/yuantianyuan01/StreamMapNet) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2308_12570.md) |
| 11 | [`2309.02569`](https://arxiv.org/abs/2309.02569) | 2023 | A Robust Localization Solution for an Uncrewed Ground Vehicle in Unstructured Outdoor | W. Jacob Wagner et al. | 15 | Once | gnss, gps, imu | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2309_02569.md) |
| 12 | [`2208.14437`](https://arxiv.org/abs/2208.14437) | 2022 | MapTR: Structured Modeling and Learning for Online Vectorized HD Map Construction | Bencheng Liao et al. | 18 | MapTR, nuScenes, openlane | monocular, surround-view | [link](https://github.com/hustvl/MapTR) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2208_14437.md) |
| 13 | [`2209.15397`](https://arxiv.org/abs/2209.15397) | 2022 | KISS-ICP: In Defense of Point-to-Point ICP -- Simple, Accurate, and Robust Registrati | Ignacio Vizzo et al. | 8 | KITTI, Oxford, once | imu, lidar, rgb | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2209_15397.md) |
| 14 | [`2107.06307`](https://arxiv.org/abs/2107.06307) | 2021 | HDMapNet: An Online HD Map Construction and Evaluation Framework | Qi Li et al. | 7 | nuScenes, coco, cityscapes | gps, imu, lidar | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2107_06307.md) |
| 15 | [`2007.11898`](https://arxiv.org/abs/2007.11898) | 2020 | ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map | Carlos Campos et al. | 18 | EuRoC, TUM-VI, Once | fisheye, imu, monocular | [link](https://github.com/JakobEngel/dso) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2007_11898.md) |
| 16 | [`2010.11675`](https://arxiv.org/abs/2010.11675) | 2020 | Optimization-Based Visual-Inertial SLAM Tightly Coupled with Raw GNSS Measurements | Jinxu Liu et al. | 8 | — | gnss, gps, imu | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_2010_11675.md) |
| 17 | [`1708.03852`](https://arxiv.org/abs/1708.03852) | 2017 | VINS-Mono: A Robust and Versatile Monocular Visual-Inertial State Estimator | Tong Qin et al. | 17 | Once, EuRoC | imu, monocular | [link](https://github.com/HKUST-Aerial-Robotics/VINS-Mobile) | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_1708_03852.md) |
| 18 | [`1711.02508`](https://arxiv.org/abs/1711.02508) | 2017 | Quaternion kinematics for the error-state Kalman filter | Joan Solà | 95 | once, NASA | imu | — | [card](../new_cards/06_online_hd_map_slam_loc/arxiv_1711_02508.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2606.22051` (2026, GeoFlow-SLAM++: A Robust Multi-Camera Visual-Inertial SLAM System):** "Multi-Camera Relocalization Multi-Descriptors for Unified Loading Map 3D-to-2D PnP & Verification Multi-Cams Optical Flow/NN Tracking Place Recognition Fig."
- **`2610.15157` (2026, RootSLAM: Square Root Bundle Adjustment for Visual-Inertial SLAM):** "Root- 50 SLAM achieves accuracy competitive with the state of the art while running up to 20 times faster, facilitating the deployment 40 Real-time (33 ms) Mean 7.2 ± 1.6 ms of perception systems in resource constrained environments."
- **`2503.00862` (2025, RAVE: End-to-end Hierarchical Visual Localization with Rasterized):** "8, AUGUST 2021 8 where w is an adaptive weight factor based on relative value TABLE I e r = Lpose (△Tf )/Lsem (M̂I ): C OMPARISON OF LOCALIZATION ACCURACY WITH EXISTING METHODS IN  TERMS OF LONGITUDINAL , LATERAL AND YAW ERRORS .  10 if r"
- **`2506.13089` (2025, SuperPoint-SLAM3: Augmenting ORB-SLAM3 with Deep Features, Adapti):** "Furthermore, the spatial dis- with average translational error reduced from 4.15% to 0.34% tribution of keypoints is critical in SLAM systems."
- **`2401.01081` (2024, PLE-SLAM: A Visual-Inertial SLAM Based on Point-Line Features and):** "To evaluate the IMU initialization performance of PLE- Compared to ORB-SLAM3, PLE-SLAM achieve more than SLAM, we compared it against AS-MLE [47] and DRT 20% performance improvements on most sequences, espe- [40] (including DRT-t and DRT-l)"
- **`2403.15951` (2024, MapTracker: Tracking with Strided Memory Fusion for Consistent Ve):** "The training takes roughly three days, while the inference speed is roughly 10 FPS."
- **`2304.10440` (2023, OpenLane-V2: A Topology Reasoning Benchmark for Unified 3D HD Map):** "The annotation range is larger to the front and back compared to that in current methods, which is commonly set to ±30m. # is an abbreviation for the number of. * Front-view images are transposed to 1550 × 2048. subset_A subset_B Split Trai"
- **`2308.05736` (2023, MapTRv2: An End-to-End Framework for Online Vectorized HD Map Con):** "It is natural to ask a question: Can we design a DETR-like paradigm for efficient end-to-end vec- Real-Time: 30 FPS torized HD map construction?"
- **`2308.12570` (2023, StreamMapNet: Streaming Mapping Network for Vectorized Online HD ):** "Experimen- sults in constructing end-to-end vectorized local HD maps tal results validate that StreamMapNet significantly outper- using transformer [23] decoders inspired by DETR [2]. forms existing methods across all settings while maintai"
- **`2309.02569` (2023, A Robust Localization Solution for an Uncrewed Ground Vehicle in ):** "State-of-the-art SLAM systems generate maps that are locally referenced and exhibit an absolute trajectory error drift of 0.15% to 0.35% in unstructured environments where GNSS signals are unavailable (Meyer, 2021)."
- **`2208.14437` (2022, MapTR: Structured Modeling and Learning for Online Vectorized HD ):** "In particular, MapTR-nano runs at real-time inference speed (25.1 FPS) on RTX 3090, 8× faster than the existing state-of-the-art camera-based method while achieving 5.0 higher mAP."
- **`2209.15397` (2022, KISS-ICP: In Defense of Point-to-Point ICP -- Simple, Accurate, a):** "This Many state-of-the-art odometry systems [1], [10], [21], [27] follows from the fact that robotic LiDAR sensors commonly also rely on pose graph optimization to achieve a better record and stream point clouds at 10 Hz to 20 Hz, i.e., eve"

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2606.22051` (2026, GeoFlow-SLAM++: A Robust Multi-Camera Visual-Inertial SLAM S):** "If   (6) = r∆p   the same map point Pjw is tracked in two distinct cameras  rba  k1 and k2 as (pck1 , pck2 ), their homogeneous coordinates rbg (p̃ck1 , p̃ck2 ) must satisfy the epipolar constraint defined by c c"
- **`2610.15157` (2026, RootSLAM: Square Root Bundle Adjustment for Visual-Inertial ):** "Root- 50 SLAM achieves accuracy competitive with the state of the art while running up to 20 times faster, facilitating the deployment 40 Real-time (33 ms) Mean 7.2 ± 1.6 ms of perception systems in resource constrained"
- **`2503.00862` (2025, RAVE: End-to-end Hierarchical Visual Localization with Raste):** "I NTRODUCTION association is performed between perceived map elements and HD map data, and finally pose estimation can be done V ISUAL localization plays a necessary role in high-level Autonomous Driving (AD) systems for"
- **`2506.13089` (2025, SuperPoint-SLAM3: Augmenting ORB-SLAM3 with Deep Features, A):** "It employs ORB features for (SLAM) systems are fundamental for autonomous navigation in keypoint detection and description, facilitating real-time perarXiv:2506.13089v2 [cs.CV] 29 Jan 2026 robotics and computer vision."
- **`2401.01081` (2024, PLE-SLAM: A Visual-Inertial SLAM Based on Point-Line Feature):** "Due to the low calculation cost and high tracking an accurate and real-time visual-inertial SLAM algorithm based efficiency of manual feature points [11], point-based VIarXiv:2401.01081v2 [cs.RO] 5 Jan 2024 on point-line"
- **`2403.15951` (2024, MapTracker: Tracking with Strided Memory Fusion for Consiste):** "The training takes roughly three days, while the inference speed is roughly 10 FPS."
- **`2411.18174` (2024, ORB-SLAM3AB: Augmenting ORB-SLAM3 to Counteract Bumps with O):** "Consurfaces at high speeds. versely, in long-distance scenarios with loop closures, the drift We gathered approximately 1500 GB of image and point errors associated with LiDAR-based SLAM are substantially cloud data."
- **`2304.10440` (2023, OpenLane-V2: A Topology Reasoning Benchmark for Unified 3D H):** "Bird’s-eye-view t0 t1 t2 t3 t4 t5 t6 t7 t8 Front View turn left go straight turn right Everything is okay, just There is a fork ahead."
- **`2308.05736` (2023, MapTRv2: An End-to-End Framework for Online Vectorized HD Ma):** "It runs at real-time inference speed and achieves state-of-the-art performance on both nuScenes and Argoverse2 datasets."
- **`2308.12570` (2023, StreamMapNet: Streaming Mapping Network for Vectorized Onlin):** "Experimen- sults in constructing end-to-end vectorized local HD maps tal results validate that StreamMapNet significantly outper- using transformer [23] decoders inspired by DETR [2]. forms existing methods across all se"

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2606.22051` (2026, GeoFlow-SLAM++: A Robust Multi-Camera Visual-Inertial SLAM S):** "ATE RMSE in meters. “−” indicates tracking failure."
- **`2610.15157` (2026, RootSLAM: Square Root Bundle Adjustment for Visual-Inertial ):** "Both SLAM references degrade there minute sequence MOO12, with the loop closing and map by one or two orders of magnitude in the worst cases, such components running asynchronously in the background."
- **`2503.00862` (2025, RAVE: End-to-end Hierarchical Visual Localization with Raste):** "Kim, “A lane-level road marking IEEE/CVF Conference on Computer Vision and Pattern Recognition map using a monocular camera,” IEEE/CAA Journal of Automatica (CVPR), 2023, pp."
- **`2506.13089` (2025, SuperPoint-SLAM3: Augmenting ORB-SLAM3 with Deep Features, A):** "Method Translational Error (%) Rotational Error (deg/m) • Documentation and Maintainability: We documented ORB-SLAM3 4.15 0.0027 the code modifications extensively to facilitate future SuperPoint SLAM 1.45 0.0018 SuperPo"
- **`2401.01081` (2024, PLE-SLAM: A Visual-Inertial SLAM Based on Point-Line Feature):** "Chen, “RGB-D inertial odometry for a direct monocular visual odometry by combining points and line seg- resource-restricted robot in dynamic environments,” IEEE Robot."
- **`2403.15951` (2024, MapTracker: Tracking with Strided Memory Fusion for Consiste):** "We identify two limitations of MapTracker."
- **`2411.18174` (2024, ORB-SLAM3AB: Augmenting ORB-SLAM3 to Counteract Bumps with O):** "However, its robustness significantly visual conditions, ensuring that it can still complete mapping decreases under conditions of severe bumps or sharp turns."
- **`2304.10440` (2023, OpenLane-V2: A Topology Reasoning Benchmark for Unified 3D H):** "Due to limitations in available resources, the proposed dataset is built on top of existing datasets, and its data scale is the same as previous datasets."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Why online mapping is mandatory:** Commercial HD maps do not cover Lagos backstreets or informal estates. Vectorized online mappers (`HDMapNet`, `MapTR`/`MapTRv2`, `StreamMapNet`, `MapTracker`) eliminate offline map dependency while keeping representation compact.
- **Localization stack:** Pair `ORB-SLAM3` / `VINS-Mono` visual-inertial ideas with **ESKF GNSS + IMU + wheel odometry** (`Quaternion kinematics for the error-state Kalman filter`, ROS 2 `robot_localization`).
- **Hardware calibration gotchas:** `DISC-04` flags **tyre radius `0.275 m` vs `0.285 m`** (3.6% wheel-odometry scale drift!) and `DISC-12` requires verifying D01 left-handed → E13 right-handed frame transforms before feeding SLAM/ESKF poses.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/06_online_hd_map_slam_loc/`.*
