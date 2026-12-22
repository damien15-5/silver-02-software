# Silver 02 / Silverpod 3 — End-to-End Architecture

> **Source Grounding:** Workspace-verified specs from `/home/antigravity/silver-02-synthesis/SILVERPOD_2_TO_3_EVOLUTION_AND_SYNTHESIS.md` (Silverpod 2 → Silverpod 3 → Silver 02 A01/B01), `LAGOS_SIMULATIONS_V1_TO_V4_ANALYSIS.md`, `05_OSS_AND_DATASETS_AUDIT.md`, `/home/antigravity/silver-02-oss/oss_cloned_inventory.csv` (58 cloned OSS repos), and `/home/antigravity/silver-02-research/existing_drive_syntheses/EXISTING_LIBRARY_DEEP_READ_OVERVIEW.md` (1,088 local PDFs, 134 deep-read).
> **Scope Exclusion:** Earlier concepts prior to Silverpod 2 are completely excluded.
> **Validation Notice:** All vehicle figures are *concept study baselines* (A01/B01). No road approval, crash certification, or safety-case sign-off is claimed. External industry figures are explicitly tagged `[EXT]`.

---

## 1. Platform Baseline & Operational Design Domain (ODD)

| Parameter | Silver 02 / Silverpod 3 Baseline (A01 / B01) | Operational Implication |
|---|---|---|
| **Exterior Envelope** | `2,500 × 1,500 × 1,650 mm` nominal (B01 evaluated mesh: `2.586 × 1.587 × 1.630 m`) | Tight urban footprint; `C2` protrudes `62.7 mm` forward of nominal `X=0` nose (`NEW-B01-01`). |
| **Wheelbase / Track** | `1,690 mm` WB / `1,300 mm` track / `405 mm` overhangs | `36°` inner lock → `2.976 m` turning radius; full-lock speed cap `7.61 km/h` for `1.5 m/s²` lat accel. |
| **Mass (Curb / GVW)** | `582 kg` / `742 kg` (`48.8% F / 51.2% R` Option A) | Light micro-EV; `SSF = 1.11` (Option A underfloor). |
| **Traction Pack (Option A)** | `32S` LFP, `102.4 V` nom (`89.6–116.8 V`), `78 Ah`, `7,987.2 Wh` gross (`6,789.12 Wh` usable @ 85%) | Underfloor `X [760,1740] Y [-480,480] Z [200,350]`; floor raised to **`370 mm`** (`DISC-01`). |
| **Powertrain** | Rear single transverse motor, **`8 kW` cont / `12 kW` peak (30 s)**, `55 N·m` peak, `~10:1` reduction | Loaded `r = 0.275 m` → `434.1 rpm` wheel / `4,341 rpm` motor @ `45 km/h` (`DISC-03`, `DISC-04`). |
| **Braking** | Dual hydraulic circuits, `0.6 g` (`4,367.4 N`, **`69.5%` front**), `20%` grade hold (`1,427.5 N`) | Regen supplemental only; fade `7 → 6 km/h`, off `<3 m/s` on ABS/emergency; `≥2 s` hill-hold. |
| **Solar (Rear VIPV)** | 8 flexible islands, `0.6204 m²`, `124.08 Wp`, `186.12 Wh/day` gross / **`66.12 Wh/day` net** (5 W standby) | Standby offset only — plug-in `2 kW` AC (`~3.8 h`) is the primary charge baseline (`DISC-02`/`DISC-10`). |
| **Manual / Auto Ceilings** | **`45 km/h`** manual ceiling (`8 km/h` reverse cap) / **`≤10 km/h`** automated test-lane trial | Adaptive hand controls: dual-channel rocker A/B (`200 Hz` sample, `0.08` mismatch tol) + brake override. |
| **Sensor Suite** | **7 cameras (C1–C7)** `1080p30` 12-bit + **5 radars** (1 front + 4 corner) + IMU + GNSS | `6.53 Gbit/s` raw / `42 Mbit/s` compressed (`18.9 GB/h`). B01 exports C1–C7 (`C7` has `12/153` occlusion hits). |
| **Target Cost** | `<$10,000` retail target (`$9,499` illustrative base vehicle; autonomy priced separately) | Mandates compute-efficient edge stack and permissive OSS. |

### Coordinate Frame Contract (Mandatory Single-Source Transform)
Three coordinate frames exist across workspace artifacts; every ROS 2 node **must** normalize to the **ROS 2 / E13 rear-axle frame**:
- **A01 Body (`D01`, `vehicle_a01.yaml`):** Origin at nose ground, `+X` aft (mm), `+Y` right (mm), `+Z` up (mm). Rear axle `X = 2,095 mm`.
- **B01 Blender (`Silver-02-Sensors-B01.json`):** Origin midway between axles (`A01 X = 1,250 mm`), `+X` aft (m), `+Y` right (m), `+Z` up (m). OpenCV optical conversion: postmultiply `camera_to_world_rows` by `diag(1, −1, −1, 1)`.
- **ROS 2 / E13 Control Frame (Canonical):** Origin at **rear axle**, `+x` forward (m), `+y` left (m), `+z` up (m):
  - `x_m = (2095 - X_a01_mm) / 1000`, `y_m = -Y_a01_mm / 1000`, `z_m = Z_a01_mm / 1000`.

---

## 2. Layered End-to-End Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 7: FLEET, TELEMETRY, HMI & OTA                                        │
│  OVMS3 (ESP32, MIT) | LVGL Cluster (MIT) | MapLibre + PMTiles (BSD-3)       │
│  Lichtblick (MPL-2.0) | MCAP + rosbag2 (MIT/Apache-2.0) | RAUC (LGPL-2.1)  │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ Ethernet / 4G / Wi-Fi (async, non-safety)
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 6: SIMULATION, HIL & DATA LOOP (Offline / R&D)                        │
│  Lagos Sim V3 + V4 terrain.npy | Gazebo Harmonic (Apache-2.0)               │
│  SUMO (EPL-2.0 via TraCI) | FASTSim (Apache-2.0) | PyBaMM (BSD-3)           │
│  Waymo Open Dataset / nuScenes / Waymax (R&D only)                          │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ Replay / HIL injection
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 1: PERCEPTION (Edge Compute — 10–30 Hz)                               │
│  7× Cameras (C1–C7, GMSL2/MIPI) + 5× Radars (CAN-FD/Eth)                    │
│  Phase A: RT-DETR (Apache-2.0) + YOLOPv2 (MIT*) + ByteTrack (MIT)           │
│  Phase B: CRN (MIT) Camera-Radar BEV + FlashOcc (Apache-2.0)                │
│  Static C7 occlusion mask (12/153 PV/lamp rays)                             │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ autoware_msgs / ROS 2 CycloneDDS
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 2: LOCALIZATION & MAPS (20–100 Hz)                                    │
│  robot_localization EKF (wheel + IMU + GNSS, BSD-3-Clause)                  │
│  Online local map: MapTR (MIT) vectorized lane/curb/drivable                │
│  Offline SD map: PMTiles + OSM Lagos graph (roads.ndjson.gz, 457,774 edges) │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ Localized Ego + Tracked Objects + Local Map
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 3: PREDICTION, DECISION & PLANNING (10–20 Hz)                         │
│  Modular Safety Envelope (Phase A/B): Nav2 (AMBER audit) / Lattice+Frenet   │
│  + Rule-based VRU/danfo/keke/okada/flooded-road ODD gate                    │
│  R&D / Shadow Mode (Phase C): SparseDrive (MIT) / DiffusionDrive (MIT) /    │
│  VAD (Apache-2.0) — NEVER direct-to-actuator without safety monitor         │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ Trajectory / (v_ref, κ_ref)
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 4: CONTROL, ACTUATION & SAFETY MONITOR (100–1000 Hz)                  │
│  Dual-channel Hand Controls (200 Hz sample, 100 Hz eval, brake override)    │
│  Lateral/Longitudinal: Ackermann MPC / Stanley / PID (≤10 km/h auto cap)    │
│  Independent Simplex / Safety Monitor MCU (FreeRTOS, MIT): door latch       │
│  interlock, 8 km/h reverse cap, ≥2 s hill-hold, watchdog heartbeat (50 Hz)  │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ 500 kbit/s Classic CAN (signals_e12, 31.2%)
┌──────────────────────────────────▼───────────────────────────────────────────┐
│ LAYER 5: POWERTRAIN, BMS, SOLAR & VCU (Real-Time MCU)                       │
│  32S LFP Pack A BMS: foxBMS 2 (BSD-3-Clause) + 2-RC FFRLS/EKF (~1 ms)       │
│  BMS Telemetry Ref: Libre-Solar-BMS-firmware (Apache-2.0)                   │
│  Motor Inverter: 8/12 kW 102–144 V class (SVPWM/FOC, 10 kHz PWM)            │
│  Charging: 2 kW AC OBC (EVerest Apache-2.0 ref) + 8-island VIPV MPPT        │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Compute, Power & Latency Budgets

### 3.1 Real-Time Latency Budget (`250 ms` A01 End-to-End Target)

| Stage | Target Budget | Loop Rate | Hardware Domain | Workspace Basis |
|---|---:|---:|---|---|
| Camera capture + ISP + sync | `≤ 33 ms` | `30 Hz` | Edge SoC (GMSL2/CSI) | A01 `1080p30`; `20 ms` sync error = `250 mm` @ `45 km/h` (E13) |
| Radar frame + CAN-FD parse | `≤ 20 ms` | `50 Hz` | Edge SoC / Radar | 5× radars (1 front + 4 corner) |
| Perception (detect + track + road) | `≤ 70 ms` | `15–20 Hz` | Edge GPU/NPU | `RT-DETR` / `CRN` / `ByteTrack` |
| Localization (`EKF` wheel+IMU+GNSS) | `≤ 10 ms` | `50–100 Hz` | Edge CPU | `robot_localization` + `~1 ms` LFP EKF (`01-090`) |
| Prediction & planning + ODD gate | `≤ 60 ms` | `10 Hz` | Edge CPU/NPU | `SilverEnv` default action rate = `10 Hz` (`ticks=3`) |
| Control (`MPC`/Stanley) + CAN tx | `≤ 10 ms` | `100 Hz` | Safety MCU / SoC | `signals_e12`: `12 msgs × 100 Hz × 130 bits = 156 kbit/s` |
| Brake/throttle actuator response | `≤ 47 ms` | `200–500 Hz` | VCU / Brake ECU | `03-226`: `500 Hz` CAN brake, `≥100–200 Hz` wheel speed |
| **TOTAL (Sensor → Actuator)** | **`≤ 250 ms`** | — | — | **Matches A01 `250 ms` budget** |

### 3.2 Electrical Power & Thermal Budget

| Subsystem | Nominal Power | Peak Power | Notes / Workspace Evidence |
|---|---:|---:|---|
| Traction motor (rear, `8/12 kW`) | `2.5–6.0 kW` (urban) | `12.0 kW` (30 s) | `45 km/h` @ 5% grade needs `7.18 kW` shaft / `8.16 kW` DC (`DISC-03`). |
| LV DC-DC & base vehicle aux | `150–650 W` | `2.0 kW` | `DISC-08`: coincident LV pulse + `880 W` AC can hit `2.89 kW / 184.5 A`. |
| Manual-mode compute (VCU + BMS + cluster + OVMS) | `15–25 W` | `40 W` | Low standby target `<1.5 W` deep-sleep (`DISC-02`/`DISC-10`). |
| Autonomy compute box (Trial / Phase B) | `60–90 W` | **`110 W` cap** | Sized to preserve Silver 02 range (~`90–130 Wh/km` baseline). |
| Sensors (7× cameras + 5× radars + IMU/GNSS) | `25–35 W` | `45 W` | `~3–4 W`/camera + `~2–3 W`/radar. |
| Rear 8-island solar VIPV | **`+124.08 Wp` peak** | `186.12 Wh/day` | Net `+66.12 Wh/day` after `5 W` standby; **not** a propulsion source. |

> **Thermal Warning (`02-293`, `02-040`):** Existing deep-read PDFs show unoptimized air cooling on a battery pack @ `1 C` from `25 °C` reached **`82 °C`**, and degradation doubles roughly every `10 °C`. In Lagos tropical ambient (`25–40 °C`), the underfloor `370 mm` Option A pack **must** include active forced-air ducting or a cold-plate liquid cooling loop, plus regen taper above **`40 °C`** (`03-312`).

---

## 4. Middleware & Software Stack Choices

| Layer | Selected Technology | License | Rationale |
|---|---|---|---|
| **Robotics Middleware** | **ROS 2 Humble** + **CycloneDDS** | `Apache-2.0` / `EPL-2.0` | Matches existing `silver-02-software` bringup configs and `autoware_msgs`. |
| **Standard Message Contracts** | `autoware_msgs` + `can/silver02.dbc` | `Apache-2.0` / project | Decouples perception/planning from vehicle-specific CAN frames. |
| **CAN Tooling** | `cantools` (MIT), `python-can` (LGPL-3.0 dynamic), `can-utils` (CLI-only) | Mixed | `signals_e12`: `500 kbit/s` classic CAN (`31.2%` load); keep `can-utils` strictly CLI. |
| **Data Logging & Replay** | `rosbag2` + **`MCAP`** (`foxglove/mcap`) | `Apache-2.0` / `MIT` | Indexed multi-sensor logs (`18.9 GB/h` compressed); inspect via `Lichtblick` (`MPL-2.0`). |
| **RTOS / Safety MCU** | **`FreeRTOS-Kernel`** (LTS) + C firmware | `MIT` | Deterministic `100–1000 Hz` loops for VCU, brake override, door-latch interlock. |
| **Build & CI** | `platformio-core` (`Apache-2.0`), `pytest` | `Apache-2.0` | Reproducible firmware & Python simulation regression (`35/35` existing tests). |
| **OTA Updates** | **`RAUC`** (`A/B` atomic rootfs slots) | `LGPL-2.1` | Standalone daemon for safe rollback on intermittent Lagos cellular links. |

---

## 5. Critical Engineering Guardrails (From M2 + M3b Evidence)

1. **Fix Sim V3 `dynamics.js:43` before training RL/E2E policies:** Current bug applies `9,900 W` / `328 N·m` **per rear wheel** (`19.8 kW` / `656 N·m` total — `2.475×` A01 continuous) and lacks the `8 km/h` reverse cap.
2. **Door-latch interlock (`DISC-06`):** Lock out automated `≤10 km/h` trial mode whenever plug-and-slide door latch is unconfirmed (doors can occlude `C5`/`C6`).
3. **Never embed `RED-REF-ONLY` copyleft firmware into proprietary builds:** `Stm32-vcu`, `OpenEVSE`, `OpenInverter-stm32-sine`, `VESC-firmware` are `GPL-3.0` reference-only; `can-utils` is CLI-only.
4. **LFP-only voltage limits (`03-106` trap):** Use **`2.50–3.65 V`/cell** (`80.0–116.8 V` pack). Never copy `4.35–4.50 V` NMC cutoffs from literature.
5. **Reconcile `C2` & `C3/C4` before physical integration:** `Silver-02-Sensors-B01.json` differs from A01 `cameras_e11.yaml` by `ΔX = −82.7 mm` (`C2`) and `ΔY = ±90.2 mm` (`C3/C4`). Keep static occlusion mask for `C7` (`12/153` rays).
