# OEM Benchmark Matrix: Waymo, Tesla & Chinese AV Makers vs. Silver 02 / Silverpod 3

> **Methodology Note:** Industry figures marked `[EXT]` reflect publicly disclosed architecture descriptions (not workspace-measured data). Cloned open-source references live in `/home/antigravity/silver-02-oss/`. Silver 02 targets a **`<$10,000` urban EV (`45 km/h` manual / `≤10 km/h` auto trial, `≤110 W` compute)** — therefore, **Adopt / Defer / Reject** decisions optimize for cost, safety, power, and Lagos unstructured-road reality.

---

## 1. Strategic Architecture Comparison

| Dimension | **Waymo** `[EXT]` (Waymo Driver / EMMA) | **Tesla** `[EXT]` (FSD v12/v13) | **Chinese AV Leaders** `[EXT]` (Huawei ADS, XPeng XNGP, NIO, Momenta, Baidu Apollo, BYD, Li Auto) | **Silver 02 / Silverpod 3 Decision** |
|---|---|---|---|---|
| **Sensor Philosophy** | Multi-sensor redundancy: **LiDAR + 4D/Imaging Radar + Cameras + Audio** | **Vision-only** (`8` cameras, radar removed) | Hybrid: **1–3 LiDAR** (Huawei/NIO/Li Auto) OR **vision + 4D radar** (XPeng/BYD/entry tiers) | **ADOPT Hybrid Lite:** `7` cameras (`C1–C7`) + `5` radars (front + 4 corner). **REJECT** roof spinning LiDAR for production cost (`<$10k`), keep optional for **Phase A mapping/R&D**. |
| **Perception Backbone** | 3D multi-modal fusion + temporal tracking | Surround-view **BEV + 3D Occupancy Networks** | **BEV + Occupancy + Sparse4D / StreamPETR** (`Horizon`, `OpenDriveLab`) | **ADOPT:** `RT-DETR` + `ByteTrack` (Phase A) → **`CRN` (cam+radar BEV) + `FlashOcc` (3D occupancy)** (Phase B). |
| **Mapping Strategy** | High-definition **pre-mapped HD maps** + real-time updates | **Map-free** (online vision + SD navigation) | **Transitioning HD → "Mapless" online vectorized maps** (`MapTR` / `OpenLane`) + SD nav | **ADOPT Map-Light:** Offline **`PMTiles` SD map** (`roads.ndjson.gz`) + online **`MapTR`** local geometry. **REJECT** city-wide HD map maintenance in Lagos (fast-changing potholes/construction). |
| **Planning Architecture** | Modular + ML (`MotionTransformer`/MTR) & research **EMMA** (MLLM E2E) | **End-to-End Neural Net** (photons-in → controls-out) | **Hybrid / Two-stage:** Modular safety envelope + E2E / **VLM+FastNet** (`DriveVLM`, `DiffusionDrive`, `UniAD`, `SparseDrive`) | **ADOPT Modular Safety Envelope + Shadow E2E:** Rule-based/MPC on actuators (`≤10 km/h` trial); run `SparseDrive`/`DiffusionDrive` in **shadow mode**. **REJECT** unguarded E2E on public roads. |
| **Simulation & Data Loop** | **Waymax** (JAX), massive real+sim fleet (`WOD`) | Massive shadow-mode fleet + neural world sim | **`Bench2Drive` / `NAVSIM` / `Apollo` sim** + VLM auto-labeling | **ADOPT:** **Lagos Sim V3 + V4 `terrain.npy`** + `Gazebo Harmonic` + `SUMO` + **`MCAP`** logs. Use `Waymo Open Dataset` (`Apache-2.0`) & `nuScenes` (`Apache-2.0`) for pre-training (`Waymax` = R&D only, NC license). |
| **Compute Envelope** | `[EXT]` Multi-hundreds W to >1 kW redundant trunk | `[EXT]` Custom FSD HW4 (~`150–300 W` dual SoC) | `[EXT]` Single/dual **Orin-X** (`254–508 TOPS`) or **Horizon J5/J6** (`~35–100+ W`) | **ADOPT Single Edge Box (`≤110 W` cap):** Phase A `30–60 W` (`40–100 TOPS`); Phase B `60–110 W` (`100–254 TOPS`). |
| **Safety Redundancy** | Full fail-operational dual steering/braking/power | Driver-supervised L2+ (`HW4` dual SoC) | L2++ / NOA with DMS + fallback MRC; Apollo safety checks | **ADOPT:** **Independent `FreeRTOS` Safety MCU (Simplex)** with brake-override, door-latch interlock, `8 km/h` reverse cap, and `50 Hz` watchdog. |

---

## 2. Specific Cloned Open-Source Proxies per OEM

| OEM Inspiration | What We Actually Cloned in `/home/antigravity/silver-02-oss/` | License / Status | Action for Silver 02 |
|---|---|---|---|
| **Waymo** | `ad_models/waymo-open-dataset` (`Apache-2.0`), `ad_models/waymax` (`RED-NC-R&D`) | `Apache-2.0` / NC | Use `WOD` for motion/3D eval; keep `waymax` strictly for offline R&D. |
| **Tesla (BEV/Occ/E2E)** | `ad_models/BEVFormer`, `BEVDet`, `Occ3D`, `FlashOcc`, `autonomy/openpilot` (comma.ai L2 proxy) | `Apache-2.0` / `MIT` | Use `FlashOcc` for pothole/debris occupancy; `openpilot` for L2 UX/DBC patterns. |
| **Chinese AV (OpenDriveLab / Hustvl / Horizon / Baidu)** | `UniAD`, `VAD`, `SparseDrive`, `MapTR`, `Sparse4D`, `DiffusionDrive`, `DriveLM`, `StreamPETR`, `CRN`, `apollo` (sparse) | `Apache-2.0` / `MIT` | **`CRN` + `MapTR` + `FlashOcc`** = core Phase B stack; `apollo` sparse = planning/control reference. |
| **Motional / Academic Multi-Sensor** | `ad_models/nuscenes-devkit` (`Apache-2.0`), `ad_models/bevfusion` (`Apache-2.0`) | `Apache-2.0` | Closest sensor-layout match (`6-cam + 5-radar` ≈ Silver 02 `7-cam + 5-radar`). |

---

## 3. Adopt / Defer / Reject Summary for Silver 02

- **ADOPT NOW (Phase A — Manual EV + Closed-Course `≤10 km/h` Trial):**
  - `7-cam + 5-radar` sensor mounting envelope (reconciled B01/A01 rig with `C7` mask).
  - `RT-DETR` (`Apache-2.0`) + `ByteTrack` (`MIT`) + `robot_localization` EKF (`BSD-3-Clause`).
  - Offline `PMTiles` SD map + `MapLibre` (`BSD-3-Clause`).
  - Modular `navigation2`/MPC planner + independent `FreeRTOS` Simplex safety monitor.
- **DEFER (Phase B — Expanded Edge Perception & Shadow Mode):**
  - `CRN` camera-radar BEV fusion (`MIT`), `FlashOcc` 3D occupancy (`Apache-2.0`), `MapTR` online vectorized mapping (`MIT`).
  - Shadow-mode `SparseDrive` / `DiffusionDrive` evaluation via `MCAP` replay.
- **REJECT (Out of Scope / Cost / Safety Risk for `<$10k` Micro-EV):**
  - Vision-only perception with zero radar (unsafe in Lagos heavy rain, night glare, harmattan dust).
  - Multi-LiDAR Waymo-class roof dome (exceeds vehicle cost and power budgets).
  - City-wide pre-built HD maps (unsustainable maintenance in Lagos).
  - Unguarded end-to-end neural control directly on physical steering/brake actuators.
  - On-vehicle large VLM/VLA models (exceed `110 W` budget & `250 ms` latency cap).
