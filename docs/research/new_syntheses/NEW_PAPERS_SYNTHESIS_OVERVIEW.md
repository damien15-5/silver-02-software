# New Open-Access Research Corpus — Synthesis Overview (Silver 02 / Silverpod 3)

> **Milestone M3a** (`worker_additional_research`) | **219 genuinely NEW, verified open-access arXiv PDFs** (**3,465 pages**, **1435.3 MiB**, **18,494,564 extracted text chars**).
> **Strict Deduplication:** **0 overlap** with `/home/antigravity/silver-02-synthesis/existing_corpus_dedup_keys.json` (`1,542` Drive EV papers: `1,088` local PDFs + `454` link-only) and **0 cross-category duplicates**.
> **Combined Silver 02 Corpus Total:** `1,542 + 219` = **`1,761` unique indexed papers** (`1,088 + 219` = **`1,307` local verified PDFs**).

## 1. Coverage Matrix Across All 14 M2 Gap Domains
| Category | Tier | Prior Drive Coverage (M2) | New PDFs | Pages | MiB | Metrics | Compute | Code URLs | Synthesis |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `01_e2e_vla_diffusion_driving` | Tier 1 | 0 true papers (1 FP: BEV adoption) | **26** | 478 | 293.9 | 26 | 25 | 20 | [read](01_e2e_vla_diffusion_driving.md) |
| `02_waymo_benchmarks_forecasting` | Tier 1 | 0 true papers | **19** | 306 | 56.1 | 19 | 17 | 9 | [read](02_waymo_benchmarks_forecasting.md) |
| `03_bev_occupancy_edge_perception` | Tier 1 | 0 true papers (BEV = Battery EV in Drive) | **25** | 319 | 168.5 | 24 | 25 | 22 | [read](03_bev_occupancy_edge_perception.md) |
| `04_camera_radar_fusion_fisheye` | Tier 1 | 0 true papers (1 FP: wireless-charging FOD) | **18** | 201 | 148.6 | 18 | 17 | 10 | [read](04_camera_radar_fusion_fisheye.md) |
| `05_chinese_av_stacks` | Tier 1 | 0 true papers | **14** | 210 | 51.1 | 14 | 14 | 11 | [read](05_chinese_av_stacks.md) |
| `06_online_hd_map_slam_loc` | Tier 1 | 0 true papers | **18** | 339 | 116.1 | 17 | 18 | 8 | [read](06_online_hd_map_slam_loc.md) |
| `07_unstructured_lagos_pothole_vru` | Tier 2 | 0 perception papers (5 EV policy/adoption) | **18** | 196 | 143.6 | 17 | 17 | 4 | [read](07_unstructured_lagos_pothole_vru.md) |
| `08_world_models_sim2real` | Tier 2 | 0 true papers | **18** | 338 | 259.7 | 18 | 16 | 12 | [read](08_world_models_sim2real.md) |
| `09_sotif_runtime_safety_cbf` | Tier 2 | 0 SOTIF papers (1 ISO 26262 powertrain) | **17** | 288 | 47.8 | 16 | 15 | 4 | [read](09_sotif_runtime_safety_cbf.md) |
| `10_ackermann_mpc_low_speed` | Tier 2 | 6 true papers (3 local PDFs; 38 FPs were battery MPC) | **12** | 206 | 42.3 | 12 | 12 | 6 | [read](10_ackermann_mpc_low_speed.md) |
| `11_tropical_lfp_bms_thermal` | Tier 3 | 3 LFP papers (0 tropical LFP) | **12** | 310 | 43.0 | 12 | 10 | 2 | [read](11_tropical_lfp_bms_thermal.md) |
| `12_vipv_curved_solar_mppt` | Tier 3 | 3 VIPV/partial-shade papers | **8** | 108 | 35.4 | 8 | 8 | 1 | [read](12_vipv_curved_solar_mppt.md) |
| `13_hand_controls_accessibility` | Tier 3 | 0 true hand-control papers | **8** | 93 | 22.1 | 7 | 8 | 2 | [read](13_hand_controls_accessibility.md) |
| `14_time_sync_gptp_autonets` | Tier 3 | 3 CAN papers (0 gPTP/Ethernet sync) | **6** | 73 | 7.0 | 6 | 6 | 1 | [read](14_time_sync_gptp_autonets.md) |
| **TOTAL** | **Tiers 1–3** | **Near-0% AV/Lagos/SOTIF** | **`219`** | **`3,465`** | **`1435.3`** | **`214`** | **`208`** | **`112`** | — |

**Publication Year Distribution:** `2016: 1`, `2017: 4`, `2018: 6`, `2019: 3`, `2020: 8`, `2021: 11`, `2022: 31`, `2023: 47`, `2024: 37`, `2025: 39`, `2026: 32`

## 2. How This Corpus Closes Every Silver 02 / Silverpod 3 Gap

| Silver 02 / Silverpod 3 Constraint | Key Evidence Added by M3a | Recommended Design Direction (for M5 Mapping) |
|---|---|---|
| **7 cams + 5 radars, NO LiDAR** (`E11/E13`) | Cats `03` & `04` (`FlashOcc`, `Fast-BEV`, `StreamPETR`, `Sparse4D v1–v3`, `CRN`, `CenterFusion`, `HVDetFusion`, `SMURF`, `Simple-BEV`, `WoodScape`, `FisheyeDetNet`, `OccTrack360`, `QSRadar`) | Build camera+radar BEV/occupancy + fisheye-native pipeline (`C2`/`C7` 190°); drop all LiDAR branches. Fix B01 `C2` (`−62.7 mm`) & `C7` (`12/153` solar ray hits). |
| **110 W compute / 50 ms inference / 15 fps/cam** (`A01`) | Verbatim compute/latency evidence in `208/219` papers; edge detectors (`RT-DETR/v2`, `YOLOPv2`, `ByteTrack`, `FlashOcc`, `Sparse4D`, `Fast-BEV`) | Run lightweight 2D+tracking+radar-fusion+sparse BEV/occupancy onboard; keep VLMs (`EMMA`, `DriveVLM`, `OmniDrive`) & world models (`GAIA-1`, `Vista`, `DriveDreamer`) **cloud/offline only**. |
| **Waymo / Tesla / Chinese AV benchmark ideas** | Cats `01`, `02`, `05` (`UniAD`, `VAD`, `SparseDrive`, `DiffusionDrive`, `EMMA`, `OpenEMMA`, `ChauffeurNet`, `Waymo Open/WOMD`, `Waymax`, `VectorNet`, `MultiPath++`, `Wayformer`, `MTR/MTR++`, `MotionLM`, `SMART`, `NAVSIM`, `Bench2Drive`, `PDM`, `Apollo EM`, `DriveTransformer`, `SparseOcc`, `Senna`, `DriveMLM`) | Adopt closed-loop benchmarking (`NAVSIM`/`Bench2Drive`/`PDM`) rather than open-loop L2 alone; borrow decoupled optimization + sparse query E2E ideas while staying on **ROS 2 Jazzy**. |
| **No commercial HD maps in Lagos** | Cat `06` (`HDMapNet`, `MapTR/v2`, `StreamMapNet`, `OpenLane-V2`, `MapTracker`, `ORB-SLAM3`, `VINS-Mono`, `KISS-ICP`, `ESKF`) | Online vectorized lane/topology estimation + ESKF GNSS/IMU/wheel odometry (`DISC-04`: verify `0.275` vs `0.285 m` tyre radius). |
| **Unstructured Lagos ODD, potholes, floods, VRUs** | Cat `07` (`IDD`, `RDD2022`, `RoadScan`, `NiteDR`, `DarkDriving`, mixed-traffic YOLO, rain/fog/dust perception) | Pre-train/fine-tune on `IDD`/`RDD2022` + synthetic Lagos twins; enforce clear/daylight ODD gating until radar+vision adverse-weather tests pass. |
| **Sim V3 failures (`12/12` stress collisions, `6/12` walker-95)** | Cats `08` & `09` (`CARLA`, `CARLA2Real`, `Street Gaussians`, `DrivingGaussian`, `NeuRAD`, `HUGSIM`, `RSS`, `SFF`, `PeSOTIF`, `DriveSOTIF`, `CP-NCBF`, OOD occupancy/seg) | Wrap ALL policies in Silver 02's **50 Hz non-AI safety monitor** (`d = vt + v²/2a + 2 m`), formal RSS/CBF stopping checks, OOD monitor, and `C5/C6` door-open `TRIAL` lockout. |
| **Low-speed Ackermann & wet grip (`μ=0.35`)** | Cat `10` (`NMPCB`, single-shooting NMPC, `MAP2`, Pure Pursuit/Stanley/MPC comparisons, hardware Ackermann benchmark) | Account for `1.69 m` wheelbase + `2.095 m` front overhang swept path + `1,304 N` wet-grip TCS ceiling; fix Sim V3 `dynamics.js:43` 2× wheel torque bug & missing `8 km/h` reverse cap. |
| **32S `102.4 V / 78 Ah` LFP in 35–42 °C Lagos** | Cat `11` (flat-OCV Dual EKF, Fisher-info adaptive estimation, SEI growth, degradation-aware EV thermal management) | Deploy flat-OCV-aware EKF + voltage-sensor fault tolerance on **`foxBMS-2`** (32S HV BMS); model hot-ambient derating in **PyBaMM**. |
| **8-island curved rear solar (`124 Wp`, `66 Wh/day` net)** | Cat `12` (VIPV LCA, partial-shading MPPT, MMC distributed MPPT, non-uniform irradiation control) | Use distributed/PSC-resilient MPPT with `<5 W` standby draw; keep **`2 kW` AC OBC (`~3.8 h`)** as the true charge baseline. |
| **Hand controls & wheelchair-transfer accessibility** | Cat `13` (`AVD`, `SAATT Nav`, wheelchair odometry, `DEV` adaptive automation, drive-by-wire transition) | Complete stationary mockup ergonomics + dual-channel rocker (`0.08` mismatch, `0.05` deadband, brake override) verification before any live actuator trial. |
| **Sync drift (`20 ms = 250 mm @ 45 km/h`) & `250 ms` latency** | Cat `14` (IEEE 802.1AS gPTP evaluation, TSN/V-TSN, QoS scheduling, time-sync surveys) | Add gPTP hardware timestamping across 7 cameras + 5 radars; isolate safety VCU/veto messages on `500 kbit/s` CAN (`31.2%` load) or CAN-FD. |

## 3. Verification & Integrity Guarantee
- Every PDF was fetched politely from `https://arxiv.org/pdf/<id>` (`>=1.05 s` spacing), verified **HTTP 200**, **`%PDF-` magic header**, **size `>20 KB`**, **`pdfinfo` exit code `0`**, and real **SHA-256** digest.
- Every reading card in `new_cards/<cat>/<paper_id>.md` contains **verbatim extracted sentences** from that PDF's text (`pdftotext -layout` / `pymupdf` fallback) — **zero hallucinated scores or citations**.
- Full machine-readable catalog: `/home/antigravity/silver-02-research/index/new_papers_catalog.csv` and `new_papers_manifest.json`.

---
*Scope note: Silver 02 / Silverpod 3 remains a concept study — not released for road use or fabrication. Academic preprints inform engineering design and simulation; they do not substitute for ISO 26262 / ISO 21448 / UNECE homologation.*
