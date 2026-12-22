# Existing Drive EV Research Library — Deep-Read Overview & Silver 02 / Silverpod 3 Adoption Plan

> **Master Catalog:** `/home/antigravity/silver-02-research/index/existing_drive_read_catalog.csv` (**`1,088` local PDFs**, **`22,549` real `pdfinfo` pages**, **`84,050,141` extracted characters**, **`0` page discrepancies vs. Drive CSV**, **`0` unreadable PDFs**, **`1,087/1,088` titles verified inside PDF text**).
> **Deep-Read Cards:** **`134` grounded Markdown cards** in `/home/antigravity/silver-02-research/existing_drive_cards/` — every abstract, method highlight, numeric finding, conclusion, and limitation extracted **verbatim** from the actual source PDFs (absent fields marked `"Not reported in extracted text"`).
> **Companion Collection Syntheses:** `01_EV_SOFTWARE_SYNTHESIS.md` | `02_EV_HARDWARE_SYNTHESIS.md` | `03_ROAD_HW_SW_INTEGRATION_SYNTHESIS.md` | `04_BROADER_EV_RESEARCH_SYNTHESIS.md`.

---

## 1. Corpus-Wide Quantitative Profile (All 1,088 Local PDFs)

| Collection | Local PDFs | Deeply Read Cards | Min/Max Score (Read) | Deep-Read Completeness (`abs / meth / num / concl / lim`) | Primary Strengths |
|---|---:|---:|---:|---|---|
| **`01_EV_Software`** | `275` | **`34`** | `51.85–77.60` | `34 / 34 / 29 / 31 / 25` | Regen fuzzy/MPC, LFP EKF/FFRLS, HIL timing, MCU compute limits |
| **`02_EV_Hardware`** | `275` | **`34`** | `46.20–100.00` | `34 / 34 / 32 / 31 / 25` | Solar-LFP micro-EV prototype, BTMS heat risks, `1–10 kW` BLDC/SiC, OBC/LV DC-DC |
| **`03_Road_HW_SW_Integration`** | `179` | **`38`** | `55.25–88.60` | `38 / 38 / 35 / 37 / 30` | RWD regen stability, SR-UKF adhesion, `144 V` FOC bench, CAN/grade/EMB loops |
| **`04_Broader_EV_Research`** | `359` | **`28`** | `38.40–85.85` | `28 / 28 / 24 / 26 / 20` | Nigeria/SSA grid & policy, LEV Wh/km & trips, VIPV vs. LFP aging |
| **TOTAL** | **`1,088`** | **`134`** | `38.40–100.00` | **`134 / 134 / 120 / 125 / 100`** | **EV hardware/software/road-interface foundation** |

**Corpus-wide evidence-type breakdown (all 1,088 PDFs):** `policy/survey/LCA` (`264`), `bench/HIL+simulation` (`202`), `simulation` (`168`), `review` (`128`), `simulation+policy/survey/LCA` (`112`), `analytical/other` (`58`), `road/field+bench/HIL` (`48`), `bench/HIL+policy/survey/LCA` (`30`), `road/field+simulation` (`27`), `bench/HIL` (`25`), `road/field+policy/survey/LCA` (`21`), `road/field` (`5`).
*(Crucial finding: only **`~101` of `1,088` PDFs (~`9.3%`)** contain on-road/field evidence — validating the Drive's own reading-guide rule never to treat simulation or bench numbers as proof of road stopping or certification!)*

**Top cross-corpus topic tags (`1,088` PDFs):** `cost_grid_tco` (`687`), `empirical_evidence` (`519`), `vcu_embedded` (`329`), `range_energy` (`312`), `urban_cycle` (`297`), `battery_aging_safety` (`261`), `soc_soh` (`238`), `steering_mpc` (`235`), `inverter_powerelec` (`195`), `solar_vipv` (`185`), `vehicle_dynamics` (`168`), `chassis_mass` (`163`), `bms` (`137`), `motor_control` (`128`), `regen_braking` (`126`), `thermal_mgmt` (`123`), `sensors_fusion` (`121`), `hil_bench` (`85`), `wet_slip_abs` (`84`), `lfp_battery` (`59`), `tropical_climate` (`59`), `road_adhesion` (`58`), `africa_nigeria` (`40`), `rough_roads_mixed` (`38`), `can_network` (`18`), `safety_autosar` (`10`).

---

## 2. Top 10 "Adopt Now" Decisions for Silver 02 / Silverpod 3 (Evidence-Backed)

| # | Action / Design Rule | Exact Quantitative Basis | Anchor Papers | Target Spec / `DISC` |
|---|---|---|---|---|
| **1** | **Keep `32S 102.4 V / 78 Ah` LFP & SKIP V2G** | LFP has lower LCA impact (`34–246 kg CO₂-eq/kWh`) & safer thermal/aging profile; V2G costs **`3.9 yr` life (LFP)** vs `12.5 yr` (NMC); trickle VIPV cuts grid charging **`23%`** & yr-1 calendar aging **`9%`**. | `04-253`, `04-390`, `02-408` | `Option A` pack |
| **2** | **Upgrade Underfloor Pack Thermal Margin Before Build** | degradation ~`2×` per `10 °C`; **air cooling @ `1 C` from `25 °C` hit `82 °C`**! Liquid cuts peak **`15–30%`**; passive PCM saturates; low-speed Lagos traffic lacks ram-air. Add active fan/duct or cold-plate cooling! | `02-293`, `02-040`, `02-060`, `02-427` | `DISC-01`, `370 mm` floor |
| **3** | **Use Lightweight `2-RC + FFRLS/EKF` BMS Estimator on MCU** | Validated on aged LFP & **`25–45 °C`**; `~1 ms` (`<1 MB` RAM) vs **`0.15–2.44 s`** for LSTM+EKF! Move ML SoH off-loop (`0.1–1 Hz`). **Verify `2.5–3.65 V` LFP cutoffs** (never `4.5 V` NMC!). | `01-430`, `01-142`, `01-225`, `01-090`, `03-106` | `foxBMS 2` / `signals_e12` |
| **4** | **Enforce Conservative RWD Regenerative Braking Envelope** | `45 km/h` sits in the **`20–50 km/h` sweet spot** (`1–2 m/s²` → up to `79%` recovery), but **RWD loses stability on low-grip `µ = 0.25` turns**! Budget **`8–15%`** urban range gain; taper above **`40 °C`** & **`85–90%` SOC**; fade **`7 → 6 km/h`** (off `<3 m/s` on ABS/emergency). | `03-001`, `03-065`, `03-009`, `03-312`, `01-030`, `01-069`, `01-237` | `0.6 g`, `69.5%` front bias |
| **5** | **Enforce `≥2 s` Hydraulic Hill-Hold & Zero Regen at Stop** | Stops rollback (`−1.07 m/s²` observed unassisted on slope) and guarantees RBS drops to `0` at standstill. | `03-250`, `01-387` | `20%` grade (`1,427.5 N`) |
| **6** | **Adopt `102–144 V` Inverter & `≥2 kW` LV DC-DC Bench Templates** | Closest real benchmarks: **`144 V / 133 Arms` SVPWM `TMS320F28069M`** (`10 kHz` PWM, `1 kHz` ADC filter), **`1–10 kW` BLDC+SiC**, **`1 kW` HV→12 V buck** (`0.042 V` ripple), **`360 W` PFC+ZVS LLC OBC**. | `03-182`, `02-395`, `02-314`, `02-361` | `8/12 kW`, `DISC-03`, `DISC-08` |
| **7** | **Separate Safety Control Loops from Diagnostics / Bare ADCs** | Driver inputs `1 kHz`, CAN brake `500 Hz`, wheel-speed **`≥100–200 Hz`** (`80 ms` oscillation!), VCU friction UKF **`5 ms / 20 ms`**, thermal NMPC `0.5–2 s`. Keep Arduino/OBD (`±100 ms`) & nonlinear ESP32 internal ADCs out of safety path! | `03-226`, `02-275`, `01-428`, `01-008`, `03-217`, `03-231` | `signals_e12`, `500 kbit/s` CAN |
| **8** | **Keep Chassis-Mounted Rear Motor & Honest Range/Solar Targets** | Avoid IWMs (unsprung mass/sealing on potholes). Real micro-EVs: **Twizy `67.8`, Tazzari `87.9 Wh/km`**, **`0.069 Wh/(kg·km)`** mass penalty, **`−23%` aged/aux range**, **`>62%` range loss @ `4%` grade**. Treat `124 Wp` vertical PV as **standby offset**, NOT rooftop `+12–22 km/day`! | `02-325`, `04-513`, `02-160`, `04-580`, `03-139`, `04-479` | `DISC-02`, `DISC-10`, `DISC-11` |
| **9** | **Design for Lagos Grid Outages & Second-Life Pack Resale** | `<5` public chargers / `100k` pop, brownouts across SSA, `>50%` 3-yr depreciation. Pair brownout-tolerant **`880 W` AC OBC** with optional **`1–2 kWp` external solar carport** + removable pack for stationary second life. | `04-390`, `04-395`, `04-486`, `04-467`, `04-113`, `04-148` | `<$10,000` target |
| **10** | **Execute Staged Bench/HIL Validation Before Closed-Course Trial** | Instrument **braking distance, strain, slope, fatigue** (explicitly missing in `02-408`!). Target HIL-vs-sim **`<5%` torque error, `<10 ms` dynamic lag, `<0.1%` SOC error**; log wheel-lock events / `100 km`. | `02-408`, `01-296`, `01-287`, `03-312`, `03-066` | `Gate 0 → Gate 1 → Gate 2` |

---

## 3. Critical Traps & Scale Mismatches Caught During Deep Reading
1. **Cell Chemistry Trap (`03-106`, `02-178`):** Papers quote `4.35–4.5 V` overvoltage cut-offs for **NMC/LCO** — using those on Silver 02's **LFP (`3.65 V` max)** would be catastrophic!
2. **Voltage/Power Class Trap (`02-276`, `01-423`):** `800 V / 350 kW` truck inverters and `12 V / 2 Ah` hobby ESP32 BMS boards appear in search results; only `03-182` (`144 V`), `02-395` (`1–10 kW`), and `02-408` (`72 V LFP`) sit in Silver 02's bracket.
3. **Solar Scaling Trap (`04-479`):** `+12–22 km/day` assumes full horizontal rooftop solar, NOT Silver 02's `0.6204 m² / 124.08 Wp` vertical curved rear panel (`66.12 Wh/day` net).
4. **Regen Scaling Trap (`03-009`, `03-216`):** Passenger-car/bus `20–30%` regen gains overstate a `582/742 kg` `45 km/h` pod (`8–15%` realistic).
5. **Autonomy Stack Absence (Bridged by M3a):** Confirmed across all 1,088 local PDFs — **zero** Waymo/Tesla/Chinese AV, BEV/occupancy, camera-4D-radar fusion, online HD map, SOTIF, Lagos pothole/mixed-traffic perception, or wheelchair hand-control papers exist in the Drive library. Pair this M3b EV-engineering base with **M3a's `new_syntheses/`** for the full Silver 02 autonomous + hardware blueprint!
