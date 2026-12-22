# Hardware, Software & BOM Mapping (Phase-Gated MVP → Production)

> **Source Grounding:** Mapped directly to `/home/antigravity/silver-02-oss/oss_cloned_inventory.csv` (58 cloned repos), `/home/antigravity/silver-02-synthesis/05_OSS_AND_DATASETS_AUDIT.md`, and `/home/antigravity/silver-02-synthesis/SILVERPOD_2_TO_3_EVOLUTION_AND_SYNTHESIS.md`.
> **Hardware Safety Flag:** Neither `Cheap-FOCer-2` (`50.4 V / 12S / 35 A`) nor `Libre-Solar-BMS-C1` (`16S` max) can run Silver 02 Pack A (`102.4 V nom / 116.8 V max / 32S / 118–184.5 A`). They are **excluded** from HV traction.

---

## 1. Subsystem Hardware ↔ OSS Repository Mapping

| Subsystem | Recommended Hardware Class | Key Specs (A01/B01 Baseline) | Mapped Cloned OSS Repo(s) (`silver-02-oss/`) | License Tier |
|---|---|---|---|---|
| **Traction Battery Pack (Option A)** | `32S` prismatic/blade **LFP** underfloor pack (`370 mm` floor) + active air/liquid BTMS | `102.4 V` nom (`80.0–116.8 V`), `78 Ah`, `7.99 kWh` gross (`6.79 kWh` usable) | `battery/PyBaMM` (`BSD-3-Clause`), `battery/FASTSim` (`Apache-2.0`) | `GREEN` |
| **BMS (32S HV Master/Slave)** | Multi-module automotive BMS (e.g., `foxBMS 2` HW/FW class) | Cell OV `3.65 V`, UV `2.50 V`, OT/regen taper `>40 °C`, CAN telemetry | `embedded/foxbms-2` (`BSD-3-Clause` FW / `CC-BY-4.0` HW), `embedded/Libre-Solar-BMS-firmware` (`Apache-2.0`, SW ref) | `GREEN` |
| **Rear Motor & Inverter** | Commercial `8 kW` cont / `12 kW` peak (30 s) PMSM/BLDC + `102–144 V` SVPWM/FOC inverter | `55 N·m` peak, `~10:1` diff, `10 kHz` PWM (`03-182` benchmark) | `powertrain/ElectroMechanicalDrives` (`BSD-3-Clause` model); `powertrain/OpenInverter-stm32-sine` (`GPL-3.0`) | `GREEN` / `RED-REF-ONLY` |
| **VCU & Safety Monitor MCU** | Dual-domain automotive MCU (e.g., `STM32F4/H7` or `NXP S32K3` class) | `200 Hz` hand-control sample, `100 Hz` CAN, `50 Hz` watchdog, `8 km/h` reverse cap, door interlock | `embedded/FreeRTOS-Kernel` (`MIT`), `embedded/platformio-core` (`Apache-2.0`); `embedded/Stm32-vcu` (`GPL-3.0`) | `GREEN` / `RED-REF-ONLY` |
| **CAN Bus & Wiring** | `500 kbit/s` classic CAN (twisted pair, `120 Ω` term) + optional `CAN-FD` / `1000BASE-T1` | `156 kbit/s` (`31.2%` load), `signals_e12` | `can/cantools` (`MIT`), `can/SavvyCAN` (`MIT`), `can/opendbc` (`MIT`), `can/python-can` (`LGPL-3.0`), `can/can-utils` (`GPL-2.0` CLI) | `GREEN` / `AMBER` / `RED-REF-ONLY` |
| **AC Charging (OBC) & Solar** | Brownout-tolerant `880 W–2 kW` AC OBC + `8`-island rear VIPV MPPT (`0.6204 m²`) | `124.08 Wp` PV, `+66.12 Wh/day` net; `~3.8 h` plug-in charge | `charging/EVerest` (`Apache-2.0` ref); `charging/OpenEVSE` (`GPL-3.0`) | `GREEN` / `RED-REF-ONLY` |
| **Autonomy Edge Compute** | Phase A: `Jetson Orin NX` / `AGX Orin` class (`30–60 W`)<br>Phase B: `AGX Orin` / `J6` (`60–110 W` cap) | `≤250 ms` E2E latency, `≤110 W` thermal/power ceiling | `autonomy/{navigation2,robot_localization,autoware_msgs,rosbag2,mcap}`, `perception/{RT-DETR,YOLOPv2,ByteTrack}`, `ad_models/{CRN,FlashOcc,MapTR}` | `GREEN` (`nav2` `AMBER` audit) |
| **Sensors (`7-Cam + 5-Radar`)** | `7×` automotive HDR `1080p30` GMSL2 cams (`C1–C7`, fisheye `C2`/`C7`) + `5×` mmWave radars + IMU + GNSS | `6.53 Gbit/s` raw / `42 Mbit/s` comp; `C7` static mask (`12/153`) | `perception/{image_pipeline,kalibr}` (`BSD-3-Clause`), `ad_models/nuscenes-devkit` (`Apache-2.0`) | `GREEN` |
| **HMI, Telematics & OTA** | Curved wide dash display + ESP32 telematics module + `4G/Wi-Fi` | Offline Lagos map, SOC, rear cam, A/B rollback | `hmi/{lvgl,PMTiles,maplibre-gl-js,lichtblick}`, `embedded/OVMS3` (`MIT`), `ota/rauc` (`LGPL-2.1`) | `GREEN` / `AMBER` |
| **Simulation & HIL** | Linux x86 workstation (GPU for synthetic perception training) | `Lagos Sim V3 + V4 terrain.npy`, drive-cycle regression | `sim/{gz-harmonic,sumo}`, `ad_models/{waymo-open-dataset,waymax}` | `GREEN` / `AMBER` / `RED-NC-R&D` |

---

## 2. Phase-Gated Roadmap (Gate 0 → Production)

| Gate | Scope | Key Hardware | Key OSS / Validation Exit Criteria |
|---|---|---|---|
| **Gate 0 — Stationary Buck** | Unpowered seating, transfer (`800 mm` plug-and-slide door), hand-control ergonomics | Plywood/tube buck, `480 mm` seats, rocker A/B mockup | Seated reach, brake override, door clearance verified (`NEW-B01-03`). |
| **Gate 1 — LV Bench & HIL** | `FreeRTOS` VCU, `foxBMS 2` `32S` sim/bench, `can/silver02.dbc`, `Lagos Sim V3+V4` | Bench PSU, MCU dev board, CAN analyzer (`SavvyCAN`), `FASTSim`/`PyBaMM` | Fix `dynamics.js:43` (`8/12 kW` + `8 km/h` rev cap). Target HIL `<5%` torque error, `<10 ms` lag, `<0.1%` SOC error. |
| **Gate 2 — Manual Prototype** | Rolling chassis (`370 mm` floor, `8/12 kW` rear EDU, `32S` LFP Option A, `0.6 g` hydraulic brakes, `C7` rear cam) | Full EV chassis + `LVGL` dash + `OVMS3` | Closed-course stopping distance, `20%` grade hill-hold (`≥2 s`), Lagos thermal soak (`<40 °C` regen taper). |
| **Gate 3 — `≤10 km/h` Trial Autonomy** | Private test-lane automated trial with safety driver & Simplex override | `7-cam + 5-radar`, `Orin` edge box (`≤110 W`), `kalibr` calibrated rig | `RT-DETR` + `ByteTrack` + `robot_localization` + `nav2`/MPC; door-latch interlock verified; `MCAP` replay logged. |
| **Gate 4 — Phase B Perception & Shadow E2E** | Expanded urban ODD testing (shadow mode only for E2E) | Active BTMS validated, `CRN` + `FlashOcc` + `MapTR` quantized INT8 | `SparseDrive`/`DiffusionDrive` shadow metrics vs. human driver; `RAUC` A/B OTA rollback verified. |
