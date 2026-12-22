# Silver 02 — Verified Open-Source Software, Models & Datasets

> Every repository, license, and status below was scouted live as of **December 2026** so Silver 02 does **not** rebuild proven automotive/robotics infrastructure from scratch.
> Note: Several popular tools (`ultralytics`, `boxmot`, `yolov9`) use **AGPL-3.0 / GPL-3.0** — permissive alternatives (`Apache-2.0`, `MIT`, `BSD-3-Clause`) are called out for any future commercial vehicle build.

---

## 1. Autonomy, Control & Localization (Test-Lane `TRIAL` Mode ≤10 km/h)

| Repo | License | Status | Best Use in Silver 02 |
|---|---|---|---|
| [ros-navigation/navigation2](https://github.com/ros-navigation/navigation2) | Apache-2.0 / BSD-3 / LGPL-2.1 *(check pkg)* | Very active | **Top fit for 10 km/h test lane** — lighter than full Autoware; Ackermann planners (`Smac`) + `RegulatedPurePursuit` / `MPPI` + collision monitor. |
| [cra-ros-pkg/robot_localization](https://github.com/cra-ros-pkg/robot_localization) | BSD-3-Clause / Apache-2.0 | Very active | Fuses wheel encoders + IMU + GNSS into smooth EKF pose (`ekf_node`). Config included in `ros2_ws/`. |
| [autowarefoundation/autoware_msgs](https://github.com/autowarefoundation/autoware_msgs) | Apache-2.0 | Active | Standard `Control.msg`, `Lateral.msg`, `Longitudinal.msg` referenced by Sheet E20. |
| [autowarefoundation/autoware](https://github.com/autowarefoundation/autoware) / [autoware_universe](https://github.com/autowarefoundation/autoware_universe) | Apache-2.0 | Very active | Full AD stack if scaling beyond Nav2 later (heavy: 8-core, 16 GB RAM + NVIDIA GPU). |
| [autowarefoundation/AWSIM](https://github.com/autowarefoundation/AWSIM) | Code Apache-2.0; Assets **CC BY-NC** | Active | Unity digital-twin simulator (camera/radar/LiDAR/IMU/GNSS). Watch CC BY-NC on assets. |
| [commaai/openpilot](https://github.com/commaai/openpilot) | MIT | Very active | *Poor fit* for custom low-speed EV — built around production highway cars & comma hardware. |

---

## 2. Perception, Drivable-Space & Tracking Models

| Repo | License | Status | Notes for Silver 02 |
|---|---|---|---|
| [lyuwenyu/RT-DETR](https://github.com/lyuwenyu/RT-DETR) | **Apache-2.0** | Active | **Recommended commercial-safe detector** (RT-DETR / RT-DETRv2, ONNX/TensorRT export, NMS-free). |
| [CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) / [hustvl/YOLOP](https://github.com/hustvl/YOLOP) | **MIT** | Research archive | Single network doing **object detection + drivable-area segmentation + lanes** — huge help on unmarked Lagos roads. |
| [FoundationVision/ByteTrack](https://github.com/FoundationVision/ByteTrack) | **MIT** | Research archive | Fast Kalman + IoU tracker (clean permissive association logic; wrapped in `silver02/perception/tracker_adapter.py`). |
| [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | **AGPL-3.0** *(or paid Enterprise)* | Very active | Great for fast R&D benchmarks, **do NOT ship in closed commercial build without Enterprise license**. |
| [mikel-brostrom/boxmot](https://github.com/mikel-brostrom/boxmot) | **AGPL-3.0** | Very active | Multi-tracker suite — R&D only unless open-sourcing your stack. |
| [WongKinYiu/yolov9](https://github.com/WongKinYiu/yolov9) | **GPL-3.0** | Low activity | Prefer RT-DETR (Apache-2.0). |

---

## 3. Public Driving Datasets (Pre-training & R&D Only!)

| Dataset | Link | License Note | Fit for Silver 02 |
|---|---|---|---|
| **IDD (Indian Driving Dataset)** | [idd.insaan.iiit.ac.in](https://idd.insaan.iiit.ac.in/) | Registration required; check terms | **Closest public match to Lagos mixed traffic** — 10,003 images, 34 classes incl. auto-rickshaws, motorcycles, pedestrians, animals, and unmarked road shoulders! |
| **BDD100K** | [github.com/bdd100k/bdd100k](https://github.com/bdd100k/bdd100k) | Code BSD-3; **Data non-commercial** | 100K keyframes with drivable area, lanes, day/night/rain weather. Great for R&D fine-tuning. |
| **nuScenes-mini** | [nuscenes.org](https://www.nuscenes.org/nuscenes) | **CC BY-NC-SA 4.0** | 10 scenes (camera + radar + LiDAR + IMU/GPS) — great for smoke-testing multi-sensor fusion. |
| **KITTI** | [cvlibs.net/datasets/kitti](https://www.cvlibs.net/datasets/kitti/) | **CC BY-NC-SA 3.0** | Good lightweight unmarked-road (`uu`) benchmark. |

> **Important:** For any commercial Silver 02 production weights, always fine-tune and validate on **your own collected Lagos / private test-lane dataset**.

---

## 4. CAN Bus, EV Powertrain, Diagnostics & Simulation

| Repo | License | Status | Best Use in Silver 02 |
|---|---|---|---|
| [cantools/cantools](https://github.com/cantools/cantools) | MIT | Very active (v46) | Master `.dbc` parser/encoder/decoder + C packer generation (`can/generate_dbc.py`). |
| [hardbyte/python-can](https://github.com/hardbyte/python-can) | LGPL-3.0 | Very active | Hardware-agnostic SocketCAN/USB-CAN/SLCAN interface & BLF/ASC/CSV logging. |
| [collin80/SavvyCAN](https://github.com/collin80/SavvyCAN) | MIT | Active | Laptop GUI for live CAN sniffing, DBC decoding, reverse engineering supplier PCBs. |
| [lichtblick-suite/lichtblick](https://github.com/lichtblick-suite/lichtblick) | MPL-2.0 | Very active | **Active open-source fork of archived `foxglove/studio`** — live 3D, camera, plots & MCAP replay! |
| [openvehicles/Open-Vehicle-Monitoring-System-3](https://github.com/openvehicles/Open-Vehicle-Monitoring-System-3) | MIT | Very active | Ready-made ESP32 3-CAN telematics gateway with native **DBC vehicle support**, 4G, GPS, MQTT. |
| [foxBMS/foxbms-2](https://github.com/foxBMS/foxbms-2) | BSD-3-Clause | Active | Architecture reference for precharge timing, contactor checks, and IMD isolation monitoring. |
| [OpenEVSE/openevse_esp32_firmware](https://github.com/OpenEVSE/openevse_esp32_firmware) | GPL-3.0 | Active | Wall/home AC EVSE firmware with solar-excess (Eco) charging & OCPP. |
| [jsphuebner/stm32-sine](https://github.com/jsphuebner/stm32-sine) | Open source | Active | OpenInverter STM32 motor firmware (only if using compatible power stage / ZombieVerter). |
| [pybamm-team/PyBaMM](https://github.com/pybamm-team/PyBaMM) | BSD-3-Clause | Very active | Physics-based LFP battery thermal/voltage-sag/degradation simulation offline. |
| [ros-controls/ros2_control](https://github.com/ros-controls/ros2_control) | Apache-2.0 | Very active | Hardware abstraction for ROS 2 drive-by-wire actuation (not needed for simple manual VCU). |

---

## 5. Cabin HMI, Offline Maps, Weather & Cameras

| Repo | License | Status | Best Use in Silver 02 |
|---|---|---|---|
| [lvgl/lvgl](https://github.com/lvgl/lvgl) | MIT | Very active | Safety-separated **primary instrument cluster** (<1 s boot on MCU/Linux DRM: speed, SoC, PRND, faults). |
| [maplibre/maplibre-gl-js](https://github.com/maplibre/maplibre-gl-js) | BSD-3-Clause | Very active | Center infotainment map with offline Lagos **PMTiles** vector tiles. |
| [open-meteo/open-meteo](https://github.com/open-meteo/open-meteo) | AGPL-3.0 (API free for non-commercial) | Very active | Lagos weather, rain alerts & solar irradiance (`shortwave_radiation`) with local caching & age badge. |
| [GStreamer/gstreamer](https://github.com/GStreamer/gstreamer) | LGPL | Very active | Low-latency reverse/blind-spot camera streams & rolling recording on Linux SBC. |
