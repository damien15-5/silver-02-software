# Where Every Piece of Silver 02 Software Runs

Honest breakdown of what **works right now in the cloud VM / GitHub Actions** vs what needs **GPU cloud (Colab/Kaggle)** vs what needs **physical EV hardware**.

| Module | Cloud VM / CI (Right Now) | Colab / Kaggle GPU | Physical Hardware (Car / Bench) |
|---|---|---|---|
| **Engineering Recalculations** (`recalculate.py`) | ✅ Runs & verified in seconds | — | Re-run with real weighed masses & supplier curves |
| **Physics & Drive-Cycle Sim** (`physics_sim.py`) | ✅ Runs & verified | Optional PyBaMM thermal sweeps | Calibrate Crr, CdA, rolling radius from road tests |
| **VCU State Machine, Inputs & Torque Ctrl** (`silver02/vcu/`) | ✅ Full Python logic + E19 fault tests | — | Port core logic to STM32/ESP32 (C/FreeRTOS) for deterministic 100 Hz |
| **Independent Safety Monitor** (`silver02/safety/`) | ✅ Unit-tested veto & latch logic | — | Flash onto separate MCU on independent 12 V safety rail |
| **CAN DBC** (`can/silver02.dbc`) | ✅ Validated with `cantools` | — | Remap IDs/scaling to bought BMS/INV/OBC/MPPT DBCs; test w/ SavvyCAN |
| **ROS 2 Humble Bringup & URDF** (`ros2_ws/`) | ✅ Configs & pure-Python msg contracts verified | — | Run via Docker / Ubuntu 22.04 + `ros2_control` + real Jetson Orin |
| **Range & Energy ML Baseline** (`range_soc_baseline.py`) | ✅ Trains & evaluates in ~1 s | Upgrade w/ real drive CSVs | Deploy quantized model / lookup table |
| **Perception / Drivable Space** (`RT-DETR` / `YOLOPv2` / `ByteTrack`) | ❌ No GPU (CPU smoke tests only) | ✅ **Use `notebooks/silver02_perception_colab.ipynb` on T4/L4 GPU** | Export TensorRT FP16/INT8 onto onboard edge GPU (110 W budget, E07) |
| **Cabin HMI Preview** (`hmi/dashboard.html`) | ✅ Opens directly in browser as interactive simulator | — | Split: **LVGL** cluster on independent path + **MapLibre/GStreamer** center screen |
| **Black Box & Diagnostics** (`silver02/logging/`) | ✅ Ring buffer & fault snapshots tested | — | Write compressed streams via `rosbag2`/MCAP (~18.9 GB/h for 7 cams) |
