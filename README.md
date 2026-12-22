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
- **Interactive cabin HMI simulator** (`hmi/dashboard.html`) matching `03-Cabin.png` & Book 10.
- **Colab / Kaggle GPU notebook** (`notebooks/silver02_perception_colab.ipynb`) using **Apache-2.0 `RT-DETR` + MIT `YOLOPv2` / `ByteTrack`**.
- **License-aware open-source stack** → [`docs/OPEN_SOURCE_STACK.md`](docs/OPEN_SOURCE_STACK.md)
- **Cloud VM vs Colab/Kaggle vs On-Car guide** → [`docs/CLOUD_VS_CAR_GUIDE.md`](docs/CLOUD_VS_CAR_GUIDE.md)

## Quick Start (Verified in Python 3.12)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Regenerate CAN DBC, full recalculation report, and run all 24 tests (incl. E19 fault injection)
python can/generate_dbc.py
python -m silver02.engineering.recalculate
pytest
```

## Key Safety & Architecture Rules (from Silver 02 A01)
1. **No single neural network has direct actuator authority** — the independent non-AI safety monitor vetoes any unsafe or stale plan.
2. **Manual steering linkage and hydraulic braking** must remain usable after computer loss.
3. **Avoid AGPL-3.0/GPL-3.0 lock-in** for proprietary production weights — prefer `RT-DETR` (Apache-2.0), `YOLOPv2` (MIT), `ByteTrack` (MIT), `Nav2`, `robot_localization`, `Lichtblick` (MPL-2.0), `OVMS3` (MIT), `LVGL` (MIT), `MapLibre` (BSD-3).
4. **Separate manual and autonomous configs** — run perception in **shadow mode** before closing any actuation loop.
