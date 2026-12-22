# Collection 03 Synthesis — Road, Hardware & Software Integration (`03_Road_HW_SW_Integration`)

> **Corpus Scope:** **`179`** local PDFs indexed in `/home/antigravity/silver-02-research/index/existing_drive_read_catalog.csv` | **`38`** deeply read papers with grounded cards in `existing_drive_cards/03_Road_HW_SW_Integration/` (`2011–2026`; `25` published in `2025–2026`).
> **Reading-Guide Anchors Verified Locally:** `03-001` (`10.3390/en18102422`), `03-232` (`10.3390/vehicles7040154`), `03-039` (`10.3390/wevj15060249`), `03-069` (`10.3390/atmos14030488`)!
> **Target Vehicle Context:** Silver 02 / Silverpod 3 (`582/742 kg`, RWD single rear motor `8/12 kW`, `0.6 g` design decel / `69.5%` front hydraulic bias, `r_loaded = 0.275 m`, `45 km/h` manual / `≤10 km/h` automated trial, `500 kbit/s` CAN, `30 ms` freshness).

---

## 1. Key Integration Themes & Verified Evidence

### 1.1 Regenerative–Friction Brake Blending, RWD Stability & Road Adhesion
| Paper ID | Year / pp. | Evidence | Verified Finding / Numeric Metric | Silver 02 / Silverpod 3 Implication |
|---|---:|---|---|---|
| **`03-001`** *(Guide Anchor)* (`10.3390/en18102422`) | 2025 / 22p | `review` (89 papers) | Most effective initial braking speed for regen is **`20–50 km/h`**; recovery reaches **`79%`** for gentle braking (`1–2 m/s²`), dropping to **`29%`** for medium braking (`3–4 m/s²`). Flags environmental factors & RBS component aging as open gaps. | **Silver 02's `45 km/h` urban ceiling sits dead-center in the `20–50 km/h` sweet spot!** Tune gentle braking (`1–2 m/s²`) for regen; let front/rear hydraulics absorb `>2–3 m/s²`. |
| **`03-065`** (`10.3390/app152010926`) | 2025 / 22p | `road/field+bench` | **Directly analyzes RWD EV stability under regenerative braking!** Tests `40–50 km/h`, `3.2–5°` steering, and low-grip **`µ = 0.25`** road — shows aggressive rear regen induces yaw/oversteer instability unless capped/coordinated with ABS/ESP. | **#1 safety warning for Silver 02's RWD layout on wet/sandy Lagos roads!** Cap rear regen torque tightly during cornering & wet grip (`µ < 0.4`). |
| **`03-009`** (`10.3390/act14070347`) | 2025 / 34p | `review` | Realistic regen range extension by mass class: **`<100 kg` = `5–10%`**, **`1,000–2,500 kg` = `10–25%`**, **`>5,000 kg` = up to `30%`**. Notes shallow DoD from regen lowers Li-plating risk (`~10%` fade after `100k km` optimized). | **Set honest Silver 02 budget (`582/742 kg`): `~8–15%` urban range gain** — never quote `25–30%` bus/car numbers! |
| **`03-223`** *(Preview)* (`10.3389/fmech.2026.2005334`) | 2026 / 9p | `review` | Explicitly separates simulation vs. cell/HW/vehicle tests. Core rule: **battery current/voltage/temp & wheel-slip safety limits MUST override regen torque.** | Mirrors Silver 02's *command vs. measured response* safety separation. |
| **`03-250`** (`10.3390/en15228382`) | 2022 / 17p | `simulation` | AEBS coordinating RBS + HBS: **once stopped, RBS drops to `0` immediately while HBS holds pressure `≥2 s`** to prevent rollback on steep slopes. | **Adopt `≥2 s` hydraulic hill-hold rule** (matches `01-387` rollback risk & Silver 02 `20%` grade hold spec `1,427.5 N`). |
| **`03-312`** (`10.55041/ijsrem63863`) | 2026 / 4p | `bench/HIL+sim` | E2W regen survey: **thermal-aware regen cuts current when cell temp `>40 °C`**; recommends logging **wheel-lock event rate per `100 km`**. | **Adopt `40 °C` cell-temp regen taper** for Lagos afternoons! |
| **`03-080`** (`10.3390/machines14040416`) | 2026 / 33p | `sim` | DDPG RL torque-split enforces dynamic battery SoP limits up to `−4 m/s²` deceleration. | Concept transfer only (enforce deterministic C-code SoP/slip clamp around any learned policy). |
| **`03-089`** (`10.1186/s10033-024-00997-8`) | 2024 / 12p | `bench/HIL+sim` | Integrated active suspension + ABS (`<0.1 ms` LABCAR cycle): **ABS deactivates below `5 km/h`**. | Matches `01-030` (`6–7 km/h`) and `01-069` (`3 m/s`) low-speed regen/ABS exit band. |
| **`03-028`** (`10.3390/en10111875`) | 2017 / 19p | `road/field+bench` | Multi-input fuzzy regen tested across soft (`0.1 g`), moderate (`0.3 g`), and severe (`0.9 g`) braking. | Soft braking `≤0.1–0.2 g` = regen-dominant; severe `≥0.6 g` = friction-dominant! |
| **`03-013`** (`10.3390/en4091461`) | 2011 / 17p | `bench/HIL+sim` | `16-bit / 50 MHz` MCU fuzzy RBS with temperature-dependent current derating (`I/3` at `0 °C`). | Proves low-cost MCU suffices for fuzzy RBS; invert derating focus for Lagos heat (`>40 °C`). |
| **`03-216`** (2025, 35p) & **`03-283`** (2026, 20p) | 2025–26 | `field/bench` | `03-283`: `60 V / 1.2 kW` retrofit BLDC measured `1.3 A / 78 W` regen peak (`~6.5%` of rated motor power). `03-216`: Q-learning RBS reports `+15.3%` energy recovery (`132.8 vs 115.2 kWh` — *check paper units carefully, likely cumulative multi-cycle/bus-scale!*). | **Sanity check:** `03-283`'s `60 V` retrofit bench is grounded, while `03-216`'s `132.8 kWh` figure flags why raw ML paper claims must be scaled/audited. |

### 1.2 Road Surface Adhesion Estimation & Friction/Slip Physics
- **`03-232`** *(Guide Anchor)* (`10.3390/vehicles7040154`, 2025, 21p, sim-only): **SR-UKF road adhesion estimator** (7-DOF + modified Dugoff tire) tested across **`µ = 0.85 → 0.5`** step transitions at `20–40 km/h`. *Caveat:* simulation-only on 4WID; simplify to RWD + front free-rolling wheel speeds!
- **`03-039`** *(Guide Anchor)* (`10.3390/wevj15060249`, 2024, 24p, sim-only): Federal Kalman Filter + antlion optimization (`µ = 0.5` DLC @ `35 km/h`, `2 ms` sample rate, `<0.3%` reported error). *Caveat:* simulation-only, authors explicitly suggest **fusing with camera** in future work — aligned with Silver 02's `7-cam + 5-radar` stack!
- **`03-183`** (`10.3390/sym16070792`, 2024, 22p, sim): Sensorless PMSM rotor-speed TRFC estimation converges in **`<0.5 s`** with `<0.015` error under non-Gaussian noise.
- **`03-262`** (`10.21122/2227-1031-2024-23-2-151-162`, 2024, 12p, bench+sim): Low adhesion **`µ = 0.3`** cuts acceleration sensitivity to torque-ramp rate by ~50% vs `µ = 0.8`; `<5%` sim vs. real NEDC distance error (`272.14` vs `285 km`).
- **`03-004`** (2017, PLoS ONE, sim) & **`03-140`** (2025, Sensors, HIL+sim, **`833 kg` mass** — very close to Silver 02's `742 kg` gross! `10 ms` RTW C loop, vision+dynamics TRFC fusion!) & **`03-076`** (2021, Vehicles, decoupled BBW `200 mm/s` pedal speed) & **`03-057`** (2024, CES, SMC vs PID ABS+RBS).

### 1.3 Hardware-Software Integration: Inverter, CAN, Diagnostics, Grade & Edge Compute
- **Inverter & ADC Bench Reference:**
  - **`03-182`** (`10.18618/rep.e202557`, 2025, 13p, **bench**): **`144 V DC / 133 Arms` SVPWM FOC inverter** on **`TMS320F28069M`** (`10 kHz` switching, `1 kHz` ADC RC anti-aliasing filter, `40 °C` cold plate, `10–15 kW` competition limit)! **Closest inverter bench blueprint in the entire corpus to Silver 02 (`102.4 V / 168.9–184.5 A / 8–12 kW`)!**
- **CAN, Diagnostics & Signal-Rate Reality:**
  - **`03-226`** (`10.3390/act15070362`, 2026, 23p, HIL+sim): Signal-rate benchmark: **driver inputs `1 kHz`, CAN actuator commands `500 Hz`, EMB feedback `10 kHz`**; lateral MPC-AD error `0.932 m` vs LQR `1.372 m`. → **Check Silver 02's `100 Hz` CAN command rate vs. brake/EPS stability margin (`DISC-08`).**
  - **`03-106`** (`10.17577/ijertv9is090500`, 2020, 9p): CAN BMS contactor interlocks — **CRITICAL chemistry trap caught:** paper trips outside `2.5–4.5 V` (**NMC!**); **Silver 02 LFP MUST use `~2.5–3.65 V`!**
  - **`03-217`** (`10.15294/jte.v18i1.41900`, 2026, 6p, bench): Arduino CAN OBD-II scanner (`~97%` accuracy, **`±100 ms` PID latency**) — strictly diagnostic/telemetry, NOT safety control!
  - **`03-231`** (`10.5281/zenodo.25099255`, 2026, 11p, review): ESP32 + `ADXL345` (`3.2 kHz` SPI vibration) + `ADS1115`/`INA226` PdM — **warns ESP32 internal ADC is nonlinear near rails & chip-variable** (use external calibrated ADC!).
- **Road Grade, Digital Twin & Edge Perception Latency:**
  - **`03-139`** (`10.3390/vehicles8030044`, 2026, 30p, **dynamo+sim**): Gradient crushes range — **`0%` → `278.7 km` vs. `4%` → `104.76 km` (`>62%` drop!)**. Directly corroborates Silver 02 `DISC-03` (upgrading `6 kW → 8 kW` cont for `5%` grade @ `45 km/h`!).
  - **`03-066`** (`10.1109/access.2026.3728532`, 2026, 13p, **field+Unity-Simulink**): Real-time digital twin energy validation (`1.147 kWh` sim vs `1.16 kWh` real, **`~1.1%` error** — neglects thermal R!).
  - **`03-249`** (`10.1109/access.2026.3734519`, 2026, 21p, HIL+sim): Auxiliaries-aware eco-driving (CAN-WiFi `0.5 s` twin loop, `200 m` GPS preview) saves **`7.8%` energy** when auxiliaries hit `20%` of pack use (mirrors Lagos AC load!).
  - **`03-112`** (`10.1007/s44465-026-00025-0`, 2026, 30p, review): Bridges EV + AV — flags `DETR3D` (`50–200 ms`, `~10¹⁰` FLOPs) exceeds `100 ms` budget vs. lightweight `PointPillars`-class detectors!
  - **`03-069`** *(Guide Anchor)* (`10.3390/atmos14030488`, 2023, 18p, dynamo): Brake-wear particle instrumentation (`200–245 °C` rotor range) — useful non-exhaust test instrumentation, NOT stopping distance proof.
  - **`03-051`** (2025, 28p, sim): Fault-tolerant steer-by-wire trajectory tracking (ADRC `0.40 m` vs LQR `0.57 m` @ `72 km/h`).

---

## 2. Concrete Integration Rules for Silver 02 / Silverpod 3
1. **RWD Regen Safety Envelope:** Because Silver 02 is **rear-wheel-drive**, restrict regen to **gentle braking (`≤1–2 m/s²`, `03-001`)**, taper above **`40 °C` cell temp (`03-312`)** & **`85–90%` SOC**, **drop to `0` below `6–7 km/h` or during wheel slip/cornering on wet/sandy roads (`µ < 0.4`, `03-065`)**, and enforce **`≥2 s` hydraulic hill-hold (`03-250`)**.
2. **Adopt `03-182` Inverter Bench Architecture:** `144 V / 133 Arms` SVPWM `TMS320F28069M` @ `10 kHz` with `1 kHz` ADC RC filters is the closest actionable bench template for Silver 02's `102.4 V / 8–12 kW` motor drive.
3. **Strict Chemistry & Signal Hygiene:** Verify BMS contactor cut-offs are **`2.5–3.65 V` LFP** (never `4.5 V` NMC from `03-106`), avoid bare ESP32 ADCs (`03-231`), keep OBD/telemetry (`±100 ms`, `03-217`) strictly off the `100–500 Hz` safety control bus (`03-226`), and upgrade wheel-speed/friction loop sampling (`03-140`, `02-275`).
4. **Realistic Range & Grade Modeling:** Expect `8–15%` urban regen range gain (`03-009`), model AC/auxiliaries explicitly (`03-249`), and test `4–5%` grades early on chassis dynamo (`03-139`, `DISC-03`).
