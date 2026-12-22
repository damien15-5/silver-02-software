# Silver 02 / Silverpod 3 — Exact Model Recommendations

> **Grounding Rule:** Every repository name, license, and risk tier below is verified against `/home/antigravity/silver-02-oss/oss_cloned_inventory.csv` (58 cloned repos). EV powertrain/BMS/braking findings come from `/home/antigravity/silver-02-research/existing_drive_syntheses/` (`1,088` PDFs, `134` deep-read). External compute/TOPS/VRAM figures are marked `[EXT]`.

---

## 1. Car Dynamics, EV Powertrain, BMS & Solar Modeling

| Subdomain | Primary Exact Model / Repo | License | Input → Output Contract | Compute / Memory Footprint | Edge-Deployment & Fallback |
|---|---|---|---|---|---|
| **Vehicle Dynamics & Range** | **`FASTSim`** (`NatLabRockies/fastsim`, `battery/FASTSim`) | `Apache-2.0` | Drive cycle (`EPA` + custom Lagos `v(t)`, grade) + vehicle params (`742 kg`, `8/12 kW`, `r=0.275 m`) → `Wh/km`, SOC, motor/battery losses | CPU-only (Rust+Python); `<50 MB` RAM | Offline/CI range validation; fallback to `silver02/sim/` Python model. |
| **Motor / Inverter / Gearbox Loss** | **`ElectroMechanicalDrives`** (`powertrain/ElectroMechanicalDrives`) | `BSD-3-Clause` | Torque/speed demand → Modelica efficiency map & thermal loss | CPU-only (OpenModelica) | Offline loss lookup tables exported to `FASTSim` & VCU C structs. |
| **LFP Cell Electrochemistry & Aging** | **`PyBaMM`** (`battery/PyBaMM`) | `BSD-3-Clause` | Current profile + ambient temp (`25–45 °C`) + LFP params → voltage sag, core temp, SEI aging | CPU-only; `100–500 MB` RAM | Offline parameterization; **do not run on MCU**. |
| **Onboard BMS SOC/SOH Estimator** | **`2-RC ECM + FFRLS/EKF`** (implemented in `foxBMS 2` C architecture, `embedded/foxbms-2`) | `BSD-3-Clause` | `32S` cell voltages (`2.5–3.65 V`), pack current, NTC temps → `SOC`, `SOH`, `SOP` (power limits) | **`~1 ms` loop, `<1 MB` RAM** (`01-090`, `01-430`) | **Runs natively on BMS MCU**; ML/LSTM (`0.15–2.44 s`) is **off-loop only (`0.1–1 Hz`)**. |
| **BMS Telemetry / Protections Ref** | **`Libre-Solar-BMS-firmware`** (`embedded/Libre-Solar-BMS-firmware`) | `Apache-2.0` | Cell/pack measurements → CAN alerts, balancing, UV/OV/OT cutoffs | MCU (Zephyr/C, `<64 KB` flash) | Reference structure only (hardware board `C1` is `16S` max; pack is `32S`). |
| **AC Charging & EVSE Interop** | **`EVerest`** (`charging/EVerest`) | `Apache-2.0` | Pilot PWM / `ISO 15118` / `OCPP` → charge current setpoint (`880 W–2 kW` AC) | Linux ARM/x86 (`~200 MB` RAM) | Charging station/testbed; MCU handles onboard brownout-tolerant OBC pilot. |
| **Rear Solar VIPV** | **Multi-string Perturb & Observe / Incremental Conductance MPPT** (embedded C) | Project | 8-island `V, I` arrays (`0.6204 m²`, `124.08 Wp`) → DC-DC duty cycle (`12 V` / HV trickle) | MCU (`<1 ms`, `<16 KB` flash) | Graceful fallback to `5 W` standby-offset trickle; never propulsive. |

---

## 2. HD/SD Maps, Lane Topology & Localization (Lagos / GPS-Denied Robust)

| Subdomain | Primary Exact Model / Repo | License | Input → Output Contract | Compute / Footprint | Edge / Fallback |
|---|---|---|---|---|---|
| **State Estimation (Localization)** | **`robot_localization`** EKF/UKF (`autonomy/robot_localization`) | `BSD-3-Clause` | Wheel encoders (`≥100 Hz`), IMU (`100–200 Hz`), GNSS (`10 Hz`) → `odom → base_link` (`x, y, yaw, v`) | CPU-only, `<5%` 1 core, `<50 MB` RAM | **Primary real-time localization.** Survives Lagos urban-canyon/bridge GPS dropouts via dead-reckoning. |
| **Online Vectorized Local Map** | **`MapTR`** (`hustvl/MapTR`, `ad_models/MapTR`) | `MIT` | 6–7 surround camera frames (`C1–C7` rectified) → vectorized lane dividers, road edges, crosswalks | `[EXT]` ~`15–25 TOPS` FP16 / `~3–5 GB` VRAM (Orin-class) | Phase B only. **Fallback (Phase A / GPS-denied):** drivable-area mask from `YOLOPv2` + radar corridor. |
| **Offline SD Vector Map** | **`PMTiles`** (`hmi/PMTiles`) + **`maplibre-gl-js`** (`hmi/maplibre-gl-js`) | `BSD-3-Clause` | Lagos OSM extract (`roads.ndjson.gz`, `457,774` directed edges) → tiled vector map + Dijkstra route | `<200 MB` RAM, zero cloud dependency | **Works 100% offline** during cellular outages. |
| **Extrinsic Calibration** | **`kalibr`** (`perception/kalibr`) | `BSD-3-Clause` | Checkerboard/AprilTag + IMU bag → `T_cam_imu`, intrinsics (incl. fisheye `C2`/`C7`) | Offline workstation / Docker | Run once per hardware build & after stalk bump (`NEW-B01-01`). |

---

## 3. Camera / Vision / Multi-Modal Perception (`7-Cam + 5-Radar`)

| Phase / Role | Exact Model / Repo | License | Input → Output Contract | Compute / Footprint `[EXT]` | Lagos / Edge Notes |
|---|---|---|---|---|---|
| **Phase A — 2D Object Detection** | **`RT-DETR`** (`lyuwenyu/RT-DETR`, `perception/RT-DETR`) | `Apache-2.0` | `C1–C7` RGB (`640×384`–`1280×720`) → NMS-free 2D boxes (`car, bus, danfo, keke, okada, person, pothole`) | ~`10–20 TOPS` INT8 / `~1–2 GB` VRAM | **Commercial-safe Apache-2.0.** NMS-free avoids crowded-market latency spikes. |
| **Phase A — Drivable Area & Lane** | **`YOLOPv2`** (`CAIC-AD/YOLOPv2`, `perception/YOLOPv2`) | `MIT` code *(weights BDD100K NC caveat)* | Front `C1` (+ `C2`) RGB → drivable mask, lane lines, det boxes | ~`5–10 TOPS` FP16 / `<1 GB` VRAM | **Retrain on custom/permissive Lagos data** before commercial release due to BDD100K NC weights. |
| **Phase A — Multi-Object Tracking** | **`ByteTrack`** (`FoundationVision/ByteTrack`, `perception/ByteTrack`) | `MIT` | 2D boxes → persistent track IDs & velocity vectors | **CPU-only**, `<2 ms`/frame | Survives brief occlusion behind `danfo`/`keke`. |
| **Phase B — Camera-Radar BEV Fusion** | **`CRN`** (`youngskkim/CRN`, `ad_models/CRN`) | `MIT` | `6–7` cameras + `5` radars (`range, az, vr`) → 3D BEV boxes + velocities | ~`40–80 TOPS` INT8 / `~4–8 GB` VRAM | **Best match for Silver 02's 7-cam + 5-radar suite** (`nuScenes` layout is 6-cam + 5-radar!). Handles rain/night/harmattan dust far better than camera-only. |
| **Phase B — 3D Semantic Occupancy** | **`FlashOcc`** (`Yzichen/FlashOcc`, `ad_models/FlashOcc`) | `Apache-2.0` | Multi-cam BEV features → compact 3D voxel occupancy (no heavy 3D convs) | ~`30–50 TOPS` INT8 / `~3–6 GB` VRAM | Detects **general/unlabeled obstacles** (potholes, barriers, floodwater debris, wheelbarrows). |
| **Fallback / Research Alternatives** | `BEVFormer` (`Apache-2.0`), `StreamPETR` (`Apache-2.0`), `Sparse4D` (`MIT`), `bevfusion` (`Apache-2.0`), `BEVDet` (`Apache-2.0`) | Permissive | Multi-view / multi-sensor → 3D boxes | `[EXT]` `40–150 TOPS` | Cloned in `silver-02-oss/ad_models/` for benchmarking; `CRN` + `FlashOcc` are primary edge targets. |

> **Static Occlusion Mask:** Always mask the **`12/153` rear solar/lamp rays on `C7`** (`Silver-02-Sensors-B01.json`) during both training and inference.

---

## 4. Decision-Making, Behavior Prediction & Motion Planning

| Role | Exact Model / Repo | License | Input → Output Contract | Compute / Footprint | Safety Strategy |
|---|---|---|---|---|---|
| **Phase A/B — Primary Motion Planner (On-Vehicle)** | **Modular Planner (`navigation2` / Lattice + Frenet)** (`autonomy/navigation2` + custom `silver02` safety layer) | `BSD-3-Clause` / `Apache-2.0` *(audit LGPL-2.1 sub-pkgs)* | Ego state + tracked objects + `MapTR`/SD route → collision-free `(x, y, v, κ)` trajectory (`10 Hz`) | CPU-only, `<20 ms` | **Deterministic & auditable.** Enforces hard `≤10 km/h` trial ceiling, VRU TTC buffer, flood-depth gate, door-latch interlock. |
| **Phase B/C — E2E / Shadow-Mode Benchmark** | **`SparseDrive`** (`swc-17/SparseDrive`) | `MIT` | Multi-cam + ego state → joint detection, tracking, mapping, planning | `[EXT]` ~`50–100 TOPS` | Sparse-centric (avoids dense BEV cost); run in **shadow mode** logged to `MCAP`. |
| **Phase B/C — Diffusion Trajectory Ref** | **`DiffusionDrive`** (`hustvl/DiffusionDrive`) | `MIT` | Scene tokens + route → multi-modal ego trajectories | `[EXT]` ~`40–80 TOPS` | Strong for multi-modal Lagos intersections (`okada`/`keke` cut-ins). R&D / shadow mode first. |
| **Phase C — VLM/VLA Offline Reasoning** | **`DriveLM`** (`OpenDriveLab/DriveLM`) | `Apache-2.0` | Keyframe images + question → graph-VQA scene reasoning | `[EXT]` Server GPU (`16–40 GB` VRAM) | **Offline auto-labeling & edge-case mining only** (too slow/power-hungry for `110 W` edge box). |
| **E2E Reference Baselines** | `UniAD` (`Apache-2.0`), `VAD` (`Apache-2.0`), `openpilot` (`MIT`, L2 lane-keeping ref) | Permissive | Cameras / ego → trajectory | Varies (`openpilot` ~`10 TOPS`) | `openpilot` is valuable for driver-monitoring/lane-keeping UX patterns; **do not** run unguarded E2E on actuators. |

---

## 5. Driving, Control & Low-Level Actuation

| Control Loop | Exact Model / Algorithm | Rate | Hardware Target | Key Parameters / Workspace Basis |
|---|---|---:|---|---|
| **Lateral Path Tracking** | **Kinematic/Dynamic Ackermann MPC** (fallback: **Stanley / Pure Pursuit**) | `50–100 Hz` | Edge CPU / Safety MCU | `WB = 1.690 m`, max steer `±36°` inner (`0.55 rad` central), full-lock cap `7.61 km/h`. |
| **Longitudinal Speed & Braking** | **Cascaded PID + Feedforward** with **Regen/Friction Blending** | `100 Hz` | VCU MCU (`FreeRTOS`) | `0.6 g` max decel (`69.5%` front hydraulic), regen fade `7 → 6 km/h`, off `<3 m/s` on ABS, `≥2 s` hill-hold. |
| **Motor Torque / Field-Oriented Control (FOC)** | **SVPWM / FOC** (`10 kHz` PWM, `1 kHz` current loop) | `10 kHz` | Commercial `102–144 V` Inverter | Ref: `03-182` (`144 V / 133 Arms` `TMS320F28069M`). `OpenInverter` / `VESC` are `GPL-3.0` **ref-only**. |
| **Driver Hand Controls & Safety Monitor** | **Dual-Channel Rocker A/B + Brake Override + Simplex Watchdog** | `200 Hz` sample / `100 Hz` eval | Safety MCU (`FreeRTOS`) | `0.08` mismatch tol, `0.05` deadband, `50 Hz` heartbeat, `8 km/h` reverse cap, door-latch interlock. |
| **Low-Speed Traction / Split-µ Guard** | **Wheel-speed slip limiter + RWD regen taper** | `100–200 Hz` | VCU MCU | `03-065`: RWD regen loses stability on `µ = 0.25`; taper regen on wet/slip detection & `>40 °C`. |
