# Collection 01 Synthesis — EV Software (`01_EV_Software`)

> **Corpus Scope:** **`275`** local PDFs indexed in `/home/antigravity/silver-02-research/index/existing_drive_read_catalog.csv` | **`34`** deeply read papers with grounded cards in `existing_drive_cards/01_EV_Software/` (`2015–2026`; `18` published in `2025–2026`).
> **Evidence Profile (34 deeply read):** Predominantly `bench/HIL+simulation` and `simulation`, with several `road/field` and `review` surveys — **NO whole-vehicle road certification claims**.
> **Target Vehicle Context:** Silver 02 / Silverpod 3 (`32S 102.4 V / 78 Ah` LFP, `8 kW cont / 12 kW peak` RWD, `582/742 kg`, `r_loaded = 0.275 m`, `45 km/h` manual / `≤10 km/h` automated trial, `500 kbit/s` CAN, Lagos tropical urban duty).

---

## 1. Key Technical Themes & Verified Evidence

### 1.1 Regenerative Braking Control, Low-Speed Fade-Out & SOC Windowing
| Paper ID | Year / pp. | Evidence | Verified Finding / Control Rule | Silver 02 / Silverpod 3 Mapping |
|---|---:|---|---|---|
| **`01-296`** (`10.3390/pr14071049`) | 2026 / 21p | `bench/HIL+sim` | PSO-optimized 3-input fuzzy controller (brake demand, SOC, speed) on `TMS320F28335` VCU: NEDC regen eff. `+10.48%` vs. ideal (`+2.45%` vs. FC); WLTC `+8.95%` (`+2.32%` vs. FC). HIL vs. sim: **`<5%` torque error**, **`<10 ms` dynamic deviation**, `0.0518` / `0.0675` pp SOC error (`<0.08%` rel.). | **High fit algorithm** for embedded VCU (`TMS320`-class). Retune for RWD (`69.5%` front friction bias!) rather than paper's FWD car. |
| **`01-030`** (`10.1007/s11465-019-0546-x`) | 2019 / 14p | `bench/HIL+sim` | Single-pedal urban regen strategy: **fade regen starting at `7 km/h`**, full exit at **`6 km/h`** (varies with pedal travel). Notes `>25%` kinetic energy recyclable in urban cycles (passenger car). | **Adopt low-speed fade-out rule.** Silver 02 automated trial runs `≤10 km/h`, so friction brakes must take over smoothly below `~6–7 km/h`. |
| **`01-069`** (`10.1109/access.2020.3024918`) | 2020 / 14p | `bench/HIL+sim` | Coordinated RBS + ABS via logic-threshold + phase-plane control: **motor exits braking when speed `< 3 m/s` (`10.8 km/h`)**. | **Safety guardrail:** Disable regen during ABS/lock risk and below `~10 km/h` emergency stops so friction hydraulics own stopping distance. |
| **`01-237`** (`10.3390/modelling7020069`) | 2026 / 23p | `simulation` | Dynamic mass estimation (`TVIMM-UKF`) + regen braking **clamped to `15–85%` SOC** to balance recovery and cell life. | **Adopt SOC clamp concept** (e.g., taper regen above `85–90%` SOC on LFP) and account for Silver 02 `582 → 742 kg` (`+27.5%` payload swing!). |
| **`01-125`** (`10.3390/vehicles7040119`) | 2025 / 29p | `bench/HIL+sim` | Electro-hydraulic composite braking for IWM EV (`40/80/100 km/h`, `z = 0.2–0.7`) using simplified HCU without pressure-reducing valve. | Reference architecture only (Silver 02 uses single rear motor + dual hydraulic circuits, not 4IWMs). |
| **`01-271`** (`10.3390/wevj15110512`) | 2024 / 22p | `simulation` | Ring-coupled synchronization for coaxial IWMs cuts torque fluctuation from `−13/+8 N·m` to `−4/+3 N·m` at `30–60 km/h`. | Not directly needed on Silver 02's single transverse rear motor + mechanical diff, but illustrates yaw-torque sensitivity under asymmetric regen. |
| **`01-416`** (`10.15625/0866-7136/24010`) | 2026 / 12p | `bench/HIL+sim` | Regen spikes push DC-link voltage (`360 → 364.8 V` HDC, `361.7 V` RHUDC). | **Important hardware-software link:** Monitor DC bus overvoltage (`>116.8 V` upper corner on Silver 02 `32S` LFP!) during regen pulses. |

### 1.2 LFP / Battery State Estimation (SoC, SoH, SoP) & MCU Compute Budget
| Paper ID | Year / pp. | Evidence | Verified Finding | Silver 02 / Silverpod 3 Takeaway |
|---|---:|---|---|---|
| **`01-430`** (`10.3390/en8065217`) | 2015 / 17p | `bench/HIL` | Fuzzy-enhanced EKF tested specifically on **aged `LiFePO4` cells** (`120S` A123 `APR18650m1`, `1.1 Ah`, `25 °C`). | **Directly relevant to LFP flat-OCV plateau** after aging; re-parameterize for `32S 78 Ah` prismatic cells at `30–45 °C`. |
| **`01-142`** (`10.3390/batteries3020013`) | 2017 / 17p | `bench/HIL+sim` | 2-RC equivalent-circuit model for real-time MPC on LFP/PHEV (`6.2 A` avg abs current error; motor `18 rpm` / `4.4 N·m` error). | **Adopt 2-RC ECM** as Silver 02's real-time BMS/VCU pack model (`foxBMS 2` / `PyBaMM`-calibrated). |
| **`01-225`** (`10.3390/electronics11020181`) | 2022 / 15p | `bench/HIL+sim` | Co-estimation of SoC/SoH via **FFRLS + EKF** on Thevenin ECM, validated at **`25 °C` and `45 °C`**. | **Top candidate BMS estimator for Lagos!** Low compute + validated up to `45 °C` ambient. |
| **`01-090`** (`10.1109/access.2025.3600442`) | 2025 / 12p | `analytical` | Runtime benchmark: **LSTM+EKF takes `2.435 s` (1 GB RAM) to `0.1517 s` (16 GB RAM)**, whereas lightweight model runs in **`0.8–1.2 ms` (`<1 MB` RAM)** on CPU. | **Decisive architecture rule:** Never run LSTM on the safety BMS/VCU MCU (`100 Hz` loop = `10 ms`!). Keep EKF/FFRLS on MCU; run ML SoH diagnostics off-loop/cloud. |
| **`01-423`** (`10.63363/aijfr.2026.v07i02.5187`) | 2026 / 9p | `bench` *(hobby scale)* | ESP32 IoT BMS example: `±0.5 °C` temp sensor, motor **derating at `45 °C`**, **shutdown at `50 °C`**. | **Scale caution:** Tested on `12 V / 2 Ah` pack! Concept of staged derating (`45 °C` warn / `50–55 °C` cutoff) transfers, hardware (`0–26 V` INA219) does NOT. |
| **`01-166`** (`10.3390/sym17030321`) | 2025 / 21p | `review` | Comprehensive BMS algorithm survey; cites online SoP accuracy `<0.6 W MAE / 0.7 W RMSE` and TEC active cooling test cases. | Confirms moving beyond Coulomb counting alone for LFP power limits (`SoP`). |
| **`01-287`** (`10.3390/en15093221`) | 2022 / 20p | `bench/HIL+sim` | Dedicated **SOC algorithm verification platform** covering series/parallel pack topology over CAN. | Mirror this HIL test harness structure before energizing Silver 02's `32S` pack. |
| **`01-286`** (`10.3390/app14114354`) & **`01-073`** | 2024 | `policy/field` | EKF + deep learning SoH frameworks (`01-286`: `60 Ah` BMW i3 in Malaysia); `01-073` notes field cell logging at `0.05–0.1 Hz`. | Use `0.1–1 Hz` logging for slow SoH tracking; keep `10–100 Hz` CAN strictly for VCU protection. |

### 1.3 Real-Time Embedded Loops, Friction Estimation & Thermal / Path MPC
- **Motor & Thermal Control:**
  - **`01-008`** (`10.3390/electronics12214516`, 2023, 27p, HIL): Benchmarks multi-rate MPC loop timings on dSPACE (`DS1202`/`DS1104`): **motor/inverter plant `50 µs` (`20 kHz`), current loop `100 µs` (`10 kHz`), speed loop `1 ms` (`1 kHz`)**. Directly matches inverter-controller timing requirements for Silver 02.
  - **`01-350`** (`10.1038/s41598-026-37505-y`, 2026, 55p): Hybrid Gradient-Aware Neural Regulation for electric 2W hub motor thermal control: delays torque derating **up to `14%`**, improves energy efficiency **`~7.4%`**, `<2.1 °C` prediction RMSE under sensor faults, holds motor below `95 °C` critical limit (highlights `45 °C` ambient condensation/margin nuance).
  - **`01-295`** (`10.3390/wevj17050238`, 2026, 33p, sim): Centralized NMPC thermal control cuts cooling energy **up to `30%`** and peak battery temp **`2 K`**, converging at **`Ts = 0.5–2 s`** (with `20–30 s` actuator dwell constraints).
  - **`01-224`** (`10.3390/wevj13020033`, 2022, 21p, HIL+sim): Thermal-constrained adaptive MPC (`0.9–1.5 kWh` P2 HEV) cuts energy **`11.3–15.7%`** — demonstrates value of embedding thermal limits directly inside power-allocation MPC.
- **Onboard Tire-Road Friction & Lateral Control:**
  - **`01-428`** (`10.1109/access.2026.3711948`, 2026, 11p, bench/HIL): **Adaptive UKF nominal friction estimator** on scale EV executes in **`~5 ms` avg vs. `20 ms` sample period**! *Caveat:* restricted to negligible lateral dynamics (longitudinal-only).
  - **`01-266`** (`10.1007/s42154-022-00202-3`, 2022, 18p, sim): Real-time SQP-MPC path following runs in **`<10 ms` vs. `20 ms` sample time** across `µ = 0.4–0.8` maneuvers. *Caveat:* 4WID high-speed (`80–120 km/h`) vehicle — port solver structure, re-derive bicycle model for Silver 02 Ackermann (`≤10 km/h` trial).
  - **`01-387`** (`10.1371/journal.pone.0334519`, 2025, 27p, field+HIL): Dynamic slip-ratio ASR + AFS uphill climb (`20 km/h`, `0.5–1.5 m/s²`; notes `−1.07 m/s²` rollback without hill-start assist!). *Caveat:* idealizes steering actuator dynamics.
- **Remaining Range & Energy Prediction:** **`01-071`** (2022, `17p`, field+HIL), **`01-133`** (2024, `14p`, IEEE Access), and **`01-182`** (2026, `16p`, MPC EMS review) converge on combining physics-based load/grade models with cycle-adaptive predictors.

---

## 2. Software Gaps & Cautions Confirmed in Collection 01
1. **No Waymo/Tesla/E2E/BEV/Camera-Radar/SOTIF stack papers** appear in `01_EV_Software` (confirmed in M2 gap audit; covered by M3a!).
2. **Embedded compute reality:** Papers quoting RL (`01-296` cites Hafner), FNN (`01-296` cites Yao), or LSTM (`01-090`) **repeatedly fail low-cost MCU deadlines** unless distilled or moved off the safety loop.
3. **Hard-coded NMC / high-voltage assumptions:** Several papers test `360–432 V` packs (`01-416`, `01-430`) or `12 V` toys (`01-423`); firmware constants must be strictly parameterized from `silver-02-software/configs/vehicle_a01.yaml`.

---

## 3. Concrete Adopt-Now Recommendations for Silver 02 / Silverpod 3
1. **BMS Estimator (`MCU-safe`):** Implement **2-RC ECM + FFRLS/EKF** (`01-142`, `01-225`, `01-430`) calibrated to `32S 78 Ah` LFP cells at `25–45 °C`. Keep LSTM/ML strictly offline/cloud (`01-090`).
2. **Regen Control Policy:** Adopt **speed fade-out below `7 km/h` → `0` by `6 km/h`** (`01-030`), **hard cutoff `<3 m/s` on ABS/emergency brake** (`01-069`), **`15–85%` SOC regen clamp** (`01-237`), and **voltage ceiling check against `116.8 V`** (`01-416`). Evaluate **PSO-tuned fuzzy logic** (`01-296`) offline first, deploying fixed lookup/rules in C firmware.
3. **Multi-Rate Timing Blueprint:** `50 µs / 100 µs` motor FOC current loops (`01-008`), `10–20 ms` (`50–100 Hz`) VCU/friction estimator (`01-428`, `01-266`), `0.5–2 s` thermal supervisory loop (`01-295`), `0.1–1 Hz` cloud SoH telemetry (`01-073`).
4. **HIL Verification Gate:** Mirror `01-287` + `01-296` HIL acceptance metrics (`<5%` torque error, `<10 ms` dynamic lag, `<0.1%` SOC drift vs. model) before closed-course driving.
