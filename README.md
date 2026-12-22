# Silver 02 — Software, Engineering Audit & Autonomy Starter

> Two-seat urban EV for Lagos, Nigeria (**2500 × 1500 × 1650 mm**, **1690 mm wheelbase**, **582 / 742 kg**, **102.4 V / 78 Ah LFP**, **8 kW cont / 12 kW peak**, adaptive hand controls, rear solar, **45 km/h manual**, separate **≤10 km/h automated test-lane trial**).
>
> **Status:** Concept engineering verification & simulation software — **NOT released for road use or fabrication.**

## What’s Verified & Included
- **Complete recalculation & cross-document audit** → [`docs/RECALCULATION_REPORT.md`](docs/RECALCULATION_REPORT.md) (recomputes `Mass`, `Road`, `Energy`, `Stopping`, `E02`–`E16` and flags **12 discrepancies/risks** across the Design Book, Drawings, Engineering Study, and XLSX).
- **VCU & adaptive hand-control core** (`silver02/vcu/`) — exact **E10** state machine (`OFF→CHECK→READY→MANUAL→TRIAL→STOP`, `CHARGE`), dual-channel rocker A/B plausibility, brake override, reverse-at-stop, door-latch interlock, **E12** freshness/replay validator, torque/TCS/thermal derating.
- **Independent non-AI safety monitor** (`silver02/safety/monitor.py`) — 50 Hz heartbeat watchdog, stopping-envelope (`d = vt + v²/2a + 2 m`), curvature speed cap, geofence, veto latch.
- **Autonomy & perception contracts** (`silver02/perception/`, `silver02/autonomy/`) — exact **E13** D02→rear-axle coordinate bridge, **E11** camera register & ground-intercept audit, conservative occluded-track retention (**E15**), geofenced ≤10 km/h planner stub (accounting for the **2.095 m** front bumper offset!), **E10** shadow-mode logger, and pure-Python `Autoware` `Control.msg` / `Lateral.msg` / `Longitudinal.msg` + ROS 2 Humble QoS profiles.
- **Semantic CAN DBC** (`can/silver02.dbc`, `can/generate_dbc.py`) — 8 messages validated with `cantools`.
- **ROS 2 Humble bringup** (`ros2_ws/src/silver02_bringup/`) — exact `silver02.urdf` (7 cameras + 5 radars + IMU), `robot_localization` EKF config, `Nav2` Ackermann config, launch file.
- **Physics simulator & Range ML baseline** (`silver02/engineering/physics_sim.py`, `silver02/ml/range_soc_baseline.py`).
- **Embedded C firmware (PlatformIO-ready, STM32 & ESP32)** (`firmware/vcu_stm32/`, `firmware/safety_monitor/`) — compiled cleanly with `gcc -Wall -Wextra -Werror -O2` and verified against E10/E12/E19 tests (`firmware/tests/test_firmware.c`).
- **Full 2D closed-loop autonomy simulator** (`silver02/sim/closed_loop_2d.py`, `hmi/sim_2d_replay.html`) — 8/8 scenarios passed with **0 collisions** (nominal straight, tight 5 m curve, emerging pedestrian, wet stop, door open, heartbeat loss, sensor dropout, geofence exit).
- **Real Battery SoH/RUL ML & BMS Anomaly Detector** (`silver02/ml/bms_soh_and_anomaly.py`, `docs/ml_battery_report.json`) — trained on Apache-2.0 Kaggle datasets (`nasa-battery-cycle-level-dataset`: **R² 0.9731 SoH / 0.9881 RUL**; `ev-battery-degradation-and-charge` LFP slice: **R² 0.9679, MAE 0.321%**).
- **Ready-to-push Kaggle GPU Suite** (`kaggle_jobs/silver02_gpu_suite/`) — Apache-2.0 `RT-DETR` FP32/FP16 latency benchmark vs E14 50 ms budget + battery ML + 500-trip Monte-Carlo sim.
- **Complete open-source software matrix** → [`docs/COMPLETE_OSS_MATRIX.md`](docs/COMPLETE_OSS_MATRIX.md) (every subsystem, Dec 2026 verified licenses, copyleft/NC gotchas, and Solo-Builder Picks).
- **Procedural Blender 4.0.2 3D CAD model** (`blender/build_silver02.py`, `blender/render_views.py`, `blender/outputs/silver02.glb` **1.02 MB**, 4 studio renders) — 221 mesh parts matching A01 `2.50 × 1.50 × 1.65 m` (`2.525 × 1.504 × 1.649 m` bbox), 8 articulated nodes (`Wheel_*`, `Door_L/R`, `Steer_*`), Option A LFP pack, 8-island solar, orange HV cables, seats, dash, C1–C7 cams & 5 radars.
- **Real-world environment, weight, weather & Lagos traffic simulation** (`silver02/sim/environment.py`, `silver02/sim/traffic.py`, `silver02/sim/world_sim.py`, `docs/world_sim_report.json`) — 6 weather presets (rain/wet `μ`/puddle, wind, temp→HVAC/R/cooling, sun→PV, haze/glare cam visibility, radar attenuation), 1–2 occupants & cargo CG/SSF, potholes, mixed Lagos actors (`car`, `okada`, `danfo_bus`, `keke`, `pedestrian`), RT-DETR/YOLOPv2/ByteTrack GT export; **5/5 presets PASS with 0 collisions**.
- **Interactive 3D WebGL simulator** (`hmi/silver02_3d_sim.html`) — Three.js loads `silver02.glb` (with procedural fallback), live weather/rain/wind/sun, Lagos traffic, sliding doors, C1–C7 FOV cones, stopping envelope, and fault controls.
- **External GPU simulator bridges** (`sim_external/`) — Gazebo Harmonic SDF, CARLA weather/traffic/camera client (`--dry-run` verified), and SUMO Lagos mixed-traffic XMLs.
- **Interactive cabin HMI simulator** (`hmi/dashboard.html`) matching `03-Cabin.png` & Book 10.
- **Colab / Kaggle GPU notebook** (`notebooks/silver02_perception_colab.ipynb`) using **Apache-2.0 `RT-DETR` + MIT `YOLOPv2` / `ByteTrack`**.
- **License-aware open-source stack** → [`docs/OPEN_SOURCE_STACK.md`](docs/OPEN_SOURCE_STACK.md)
- **Cloud VM vs Colab/Kaggle vs On-Car guide** → [`docs/CLOUD_VS_CAR_GUIDE.md`](docs/CLOUD_VS_CAR_GUIDE.md)

## Quick Start (Verified in Python 3.12 + GCC + Blender 4.0.2)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Regenerate CAN DBC, recalculations, 2D/world sims, and run all 35 tests (incl. GCC C firmware & GLB/XML checks)
python can/generate_dbc.py
python -m silver02.engineering.recalculate
python -m silver02.sim.closed_loop_2d
python -m silver02.sim.world_sim
pytest
```

### Push Kaggle GPU Job (once your Kaggle account clears the new-account cooldown)
```bash
kaggle kernels push -p kaggle_jobs/silver02_gpu_suite
kaggle kernels status <username>/silver02-gpu-suite
kaggle kernels output <username>/silver02-gpu-suite -p outputs/
```

## Key Safety & Architecture Rules (from Silver 02 A01)
1. **No single neural network has direct actuator authority** — the independent non-AI safety monitor vetoes any unsafe or stale plan.
2. **Manual steering linkage and hydraulic braking** must remain usable after computer loss.
3. **Avoid AGPL-3.0/GPL-3.0 lock-in** for proprietary production weights — prefer `RT-DETR` (Apache-2.0), `YOLOPv2` (MIT), `ByteTrack` (MIT), `Nav2`, `robot_localization`, `Lichtblick` (MPL-2.0), `OVMS3` (MIT), `LVGL` (MIT), `MapLibre` (BSD-3).
4. **Separate manual and autonomous configs** — run perception in **shadow mode** before closing any actuation loop.
