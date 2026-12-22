# `05_OSS_and_Datasets` Audit: Overlap, Net-New Assets, Ratings & License Risks

> **Source Directory:** `/home/antigravity/silver-02-drive/05_OSS_and_Datasets/` (14 extracted archives totaling `209.43 MB` compressed / `663.89 MB` uncompressed / `18,593` files, plus `Open EV Designs and Datasets - Archive Inventory.csv` & `.tsv` cataloging **24** total items: 14 archived + 10 link-only).
> **Comparison Baselines:** `/home/antigravity/silver-02-software/docs/COMPLETE_OSS_MATRIX.md` and `/home/antigravity/silver-02-oss/` (`52` cloned repositories as of 2026-12-22T17:19Z).

---

## 1. Summary Breakdown of the 14 Archived ZIPs

| Status vs. Existing Repo/Matrix | Count | Archives |
|---|---:|---|
| **Already cloned in `/home/antigravity/silver-02-oss/`** | **2** | `foxBMS-2` (`embedded/foxbms-2`), `PyBaMM` (`battery/PyBaMM`) |
| **In `COMPLETE_OSS_MATRIX.md` (NOT yet cloned into `silver-02-oss/`)** | **2** | `OpenEVSE`, `OpenInverter-firmware` (`jsphuebner/stm32-sine`) |
| **COMPLETELY NET-NEW (neither in Matrix nor cloned!)** | **10** | `OpenPodcar-selected-hardware`, `Cheap-FOCer-2`, `Libre-Solar-BMS-C1`, `Libre-Solar-BMS-firmware`, `EVerest`, `ElectroMechanicalDrives`, `FASTSim`, `VESC-firmware`, `VESC-hardware`, `EPA Drive Cycles` |

*(Strict word-boundary regex audit confirmed `COMPLETE_OSS_MATRIX.md` has `0` entries for `EPA`, `UDDS`, `NYCC`, `HWFET`, `FASTSim`, `EVerest`, `VESC`, `OpenPodcar`, `Libre Solar`, `Cheap FOCer`, or `ElectroMechanicalDrives`.)*

---

## 2. Full Item-by-Item Audit (14 Downloaded & Extracted Archives)

| Archive (Snapshot Rev.) | Files / Uncomp. | Key Contents Verified | Overlap Status | License & Copyleft Risk | **Silver 02 (32S / 102.4 V / 184.5 A peak) Suitability** |
|---|---:|---|---|---|---|
| **`foxBMS-2`** (`73dbde6`) | 3,012 / 29.65 MB | Full BMS hardware/docs + firmware (`BSD-3-Clause.txt`, `CC-BY-4.0.txt`, `LICENSE.md`) | **Cloned** (`embedded/foxbms-2`) + Matrix | **Permissive** (`BSD-3-Clause` FW / `CC BY 4.0` HW+docs) | **HIGH — Primary BMS candidate** for multi-module 32S HV LFP Pack A (`102.4 V` nom / `116.8 V` max) |
| **`PyBaMM`** (`caa534a`) | 1,614 / 27.88 MB | Physics-based battery electrochemistry/thermal simulation (`LICENSE.txt`) | **Cloned** (`battery/PyBaMM`) + Matrix | **Permissive** (`BSD-3-Clause`) | **HIGH — Simulation/ageing** for Lagos tropical ambient LFP thermal & degradation modeling |
| **`OpenEVSE`** (`843596c`) | 536 / 22.35 MB | EVSE AC charge controller FW, board defs, CI (`COPYING`) | **In Matrix** (not cloned) | **Copyleft** (`GPL-3.0`) | **MEDIUM — Reference** for 2 kW AC charging pilot/safety (`IEC 61851` concepts); keep isolated from proprietary FW |
| **`OpenInverter-firmware`** (`1dfab85`) | 47 / 0.73 MB | STM32 sine/FOC inverter FW (`libopencm3`, `libopeninv`, `LICENSE`) | **In Matrix** (not cloned) | **Copyleft** (`GPL-3.0`) | **MEDIUM-HIGH — Reference** for traction motor inverter control; verify commercial GPL obligations before shipping |
| **`OpenPodcar-selected-hardware`** (`cd597fa7d`) | 17 / 4.14 MB | `OpenPodcar_Components_Circuit_Diagram_colored.pdf`, `billOfMaterials.xlsx`, FreeCAD/STL **VLP-16 mount, LCD support, PCB enclosure**, `OSH LICENSE`, `LICENSE` | **NET-NEW** | **Mixed copyleft/weak** (`CERN-OHL-W` HW / `GPL-2.0` SW) | **MEDIUM — Packaging reference** (small research podcar wiring & sensor brackets; NOT automotive crash/road certified) |
| **`Cheap-FOCer-2`** (`c6852fb`) | 1,315 / 193.27 MB | KiCad source, **`Schematic.pdf`, `gerber.zip`, `bom.csv`, `5XBomLcsc.csv`, `cpl.csv`**, ordering/assembly guides, FW | **NET-NEW** | **Share-alike** (`CC BY-SA 4.0` HW; note VESC-derived FW GPL-3.0!) | **⚠ INCOMPATIBLE FOR TRACTION — Voltage/Current Mismatch!** Verified README rating: **`50.4 V (12S)` max, `35 A` cont / `70 A` peak**. Silver 02 Pack A is **`102.4 V` nom / `116.8 V` max, `118.2 A` cont / `168.9–184.5 A` peak**! Use ONLY for low-voltage bench/door/actuator prototyping |
| **`Libre-Solar-BMS-C1`** (`7c2dcc1`) | 102 / 19.48 MB | KiCad PCB, `build/bms-c1.pdf`, `bms-c1_bom.csv`, housing, testing (`LICENCE`) | **NET-NEW** | **Weak reciprocal** (`CERN-OHL-W 2.0` HW / `CC BY-SA 4.0` docs) | **⚠ PARTIAL / STACKING REQUIRED!** Formerly **`BMS 16S100 SC`** (max **16S** per board!). Cannot monitor 32S Pack A as a single board without isolated HV redesign or 2-module master-slave topology; prefer **foxBMS 2** for 32S HV traction |
| **`Libre-Solar-BMS-firmware`** (`a253ae1`) | 169 / 0.46 MB | Zephyr/C BMS FW, Kconfig, CMake, tests (`LICENSE`) | **NET-NEW** | **Permissive** (`Apache-2.0`) | **HIGH — Clean-licensed reference** for SOC/SOH reporting, protections & CAN telemetry structure |
| **`EVerest`** (`15c3194`) | 6,428 / 71.81 MB | Full modular EV charge-station interoperability stack (ISO 15118, OCPP, PWM; `LICENSE`) | **NET-NEW** | **Permissive** (`Apache-2.0`) | **HIGH — Interop & OBC/EVSE testing** reference for AC charging compliance (`IEC 61851` / future OCPP station testbed) |
| **`ElectroMechanicalDrives`** (`7dcc6dd`) | 124 / 0.78 MB | Modelica electric drive library (`LICENSE`) | **NET-NEW** | **Permissive** (`BSD-3-Clause`) | **MEDIUM-HIGH — System modeling** of motor/gearbox/inverter losses in OpenModelica |
| **`FASTSim`** (`6a07d4d`) | 332 / 20.11 MB | NREL/NatLabRockies Rust+Python vehicle powertrain & drive-cycle simulator (`Cargo.toml`, `LICENSE`) | **NET-NEW** | **Permissive** (`Apache-2.0`) | **HIGH — Drive-cycle range validation!** Cross-check Silver 02 A01 `90–180 Wh/km` range bracket against EPA cycles + custom Lagos cycle |
| **`VESC-firmware`** (`87253a9`) | 4,594 / 247.49 MB | `vedderb/bldc` motor-controller FW + `ChibiOS_3.0.5` *(README badge: GPL v3)* | **NET-NEW** | **Copyleft** (`GPL-3.0`) | **MEDIUM — FOC reference & telemetry**, keep isolated from closed commercial firmware; verify board HV rating separately |
| **`VESC-hardware`** (`f1c6501`) | 297 / 25.70 MB | `vedderb/bldc-hardware` KiCad schematic/PCB/BOM (`layout_4.12.png`, datasheets) | **NET-NEW** | **Share-alike** (`CC BY-SA 4.0`) | **LOW-MEDIUM — Reference only** (typical VESC 4.12 is ≤12S/50 V, far below 116.8 V Pack A) |
| **`EPA Drive Cycles`** (`NYCC/UDDS/HWFET/US06/SC03`) | 6 / 0.04 MB | Unchanged U.S. EPA text schedules: `NYCC` (`601` rows), `UDDS` (`1,370`), `HWFET` (`766`), `US06` (`601`), `SC03` (`601`), `Sources and notes.txt` | **NET-NEW** | **Public domain / U.S. Gov.** (retain source & units) | **HIGH — Standard benchmark cycles** for FASTSim/PyBaMM; pair with *synthetic/measured Lagos stop-go cycle* (NOT a Lagos calibration!) |

---

## 3. Additional 10 Link-Only Catalog Entries (NOT Archived in `05_OSS_and_Datasets/`)

From `Open EV Designs and Datasets - Archive Inventory.csv`:
1. **Open Motors TABBY EVO** (`CC BY-SA 4.0`, chassis STEP/drawings — manufacturer page blocked automated fetch)
2. **Progetto VEAI** (`CERN-OHL-S 2.0` HW / `GPL-3.0` SW; separately copyrighted manual excluded)
3. **OpenInverter inverter hardware** (`CC BY-SA 4.0`; note CSV flags *"License file not present"* in repo!)
4. **Project Chrono** (`BSD-3-Clause` — multibody/tire-terrain sim; **strong future option for Lagos pothole/mud/water tire physics**)
5. **Eclipse SUMO** (`EPL-2.0` — already cloned in `silver-02-oss/sim/sumo`!)
6. **CARLA** (`MIT` code — heavy GPU/Unreal engine, excluded from CPU VM)
7. **Open Vehicle Monitoring System 3 (OVMS3)** (`MIT` — already cloned in `silver-02-oss/embedded/OVMS3`!)
8. **Argonne Dynamometer Database** (attribution requested — Bolt / Leaf ePlus bench data)
9. **Stanford EV pack telemetry** (`CC BY-NC 3.0`, DOI `10.17632/7vdkzpnjgj.2` — non-commercial license, link only!)
10. **UNECE GTR No. 24** (official PDF — brake-wear particle lab test procedure, NOT stopping-distance or Nigerian homologation)

---

## 4. License & GitHub Hygiene Recommendations

1. **Permissive Safe Core (safe for proprietary/commercial integration):** `foxBMS-2` firmware (`BSD-3-Clause`), `Libre-Solar-BMS-firmware` (`Apache-2.0`), `EVerest` (`Apache-2.0`), `FASTSim` (`Apache-2.0`), `PyBaMM` (`BSD-3-Clause`), `ElectroMechanicalDrives` (`BSD-3-Clause`), `EPA Drive Cycles` (public U.S. gov).
2. **Copyleft / Share-Alike Quarantine (`GPL-3.0` / `GPL-2.0` / `CERN-OHL` / `CC BY-SA 4.0`):** `OpenInverter-firmware`, `OpenEVSE`, `VESC-firmware`, `OpenPodcar`, `Cheap-FOCer-2`, `Libre-Solar-BMS-C1`, `VESC-hardware`. Keep as separate reference/external processes; disclose source if modified and distributed.
3. **Do NOT commit the 14 raw ZIPs (`209 MB`) or `18,593` extracted files (`664 MB`) to GitHub** (`silver-02-software`). Reference them via Drive ID + SHA-256 manifest from `Archive Inventory.csv`. Note especially `Cheap-FOCer-2.zip` (`89.47 MB`) exceeds GitHub size caps.
4. **Top 3 Net-New Repos to Add to `COMPLETE_OSS_MATRIX.md` (for M7/M5):** `FASTSim` (`Apache-2.0`), `EVerest` (`Apache-2.0`), and `Libre-Solar-BMS-firmware` (`Apache-2.0`) — plus `EPA Drive Cycles` (tiny `40 KB` public data, useful directly in CI range tests!).
