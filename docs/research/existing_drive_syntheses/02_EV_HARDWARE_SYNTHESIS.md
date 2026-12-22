# Collection 02 Synthesis — EV Hardware (`02_EV_Hardware`)

> **Corpus Scope:** **`275`** local PDFs indexed in `/home/antigravity/silver-02-research/index/existing_drive_read_catalog.csv` | **`34`** deeply read papers with grounded cards in `existing_drive_cards/02_EV_Hardware/` (`2016–2026`; `21` published in `2025–2026`).
> **Evidence Profile (34 deeply read):** Strong empirical/bench hardware grounding — includes the **#1 highest-scoring paper in the entire 1,088-PDF library (`02-408`, score `100.0`)**!
> **Target Vehicle Context:** Silver 02 / Silverpod 3 (`Option A`: `32S 102.4 V / 78 Ah = 7,987.2 Wh` LFP, `8 kW cont / 12 kW peak` RWD, `582/742 kg`, `124.08 Wp` rear solar, `880 W` AC / `2.89 kW` worst-case LV pulse `DISC-08`, `370 mm` floor `DISC-01`, Lagos `29–40 °C+` ambient).

---

## 1. Key Hardware Themes & Verified Evidence

### 1.1 Closest Physical Micro-EV & Solar-Assisted Prototypes
| Paper ID | Year / pp. | Evidence | Verified Specs & Measurements | Silver 02 / Silverpod 3 Comparison |
|---|---:|---|---|---|
| **`02-408`** (`10.56578/mits050304`) | 2026 / 19p | **`road/field+bench/HIL`** | **Hybrid Solar-Electric Cart (DBTE prototype):** `2 kW / 72 V` BLDC mid-drive, dual `72 V 22 Ah` **LiFePO4** (`1,584 Wh` ea.), `300 W` PV + MPPT boost (`82–84 V`, `2.5–3.5 A` @ `800–1,000 W/m²`). Measured across 5 trials: **`40.2 km` avg range** (`38.5–41.8`), **`39.4–39.6 Wh/km`** indicative, `180 kg` payload, **`5.6 m` turning radius**, `30%→90%` SOC in **`3.6 h`** tropical sun. | **Best benchmark in Drive for low-speed LFP + MPPT integration!** *Key gaps flagged by authors:* **braking distance, strain, slope-climbing, and fatigue were NOT instrumented.** Note Silver 02 has `4×` motor power, `2.5×` pack energy, `~2.98 m` turning radius, and `0.4×` PV (`124 Wp` vertical vs. `300 W` rooftop). |
| **`02-066`** (`10.3390/su12219254`) | 2020 / 19p | `road/field+sim` | Lightweight single-speed micro-EV (`2.5 × 1.25 × 1 m`, `77 kg` excl. driver, `0.96 kWh`, `40 km/h`, `5,200 rpm` motor) with `10 Hz` GPS+V+I+T logger (`TUCer`). | Validates **exact Silver 02 footprint (`2.5 × 1.5 m`) & `40–45 km/h` single-speed class** + minimalist `10 Hz` instrumentation recipe. |
| **`02-333`** (`10.1109/access.2026.3753369`) | 2026 / 37p | `sim+field` | Lightweight compact EV body/aero/welding methodology: powertrain module mass cut **`25 kg → 9.8 kg`** (`15.2 kg` saved → `0.261–0.360 Wh` KE saved from rest @ `40–47 km/h`); CFD **`Cd = 0.284`, `Cl = 0.098`**. | Directly supports Silver 02 **`DISC-11`** mass-budget discipline and laser-welded aluminum space-frame fabrication study. |
| **`02-199`** (`10.11591/ijpeds.v7.i3.pp1012-1022`) | 2016 / 11p | `prototype` | `500 kg` solar EV target (`60 km/h`, `<30 s` `0–60`, IRAMY inverter). | Comparable `500–582 kg` curb-mass bracket; dated IGBT hardware. |

### 1.2 LFP Battery Pack, Thermal Management & Housing Mass Sensitivity
- **`02-293`** (`10.5281/zenodo.21804067`, 2026, 10p, sim): Compares 5 BTMS strategies (forced air, cold-plate liquid, direct liquid, PCM, PCM+liquid). Highlights exponential **Arrhenius degradation (~`2×` per `10 °C` above `15–45 °C`)** and warns **unoptimized air cooling at `1 C` discharge from `25 °C` ambient climbed to `82 °C`!** → **CRITICAL warning for Silver 02's sealed underfloor `Option A` pack in `30–40 °C` Lagos ambient heat.**
- **`02-040`** (`10.1007/s10973-026-15364-z`, 2026, 34p, review): Liquid cooling cuts peak battery temperature by **`15–30%`** vs. conventional air cooling.
- **`02-060`** (`10.1109/access.2025.3599627`, 2025, 34p, IEEE Access): Power electronics & pack cooling review — warns **passive PCM loses effectiveness steeply once fully melted** (in continuous Lagos heat, PCM alone saturates!). Reports aluminum-matched fin performance (`41 W/m²·°C` HTC @ `5 cm`).
- **`02-034`** (`10.3390/electricity6040063`, 2025, 18p, bench+sim): Practical battery module + **BDU (Battery Disconnect Unit)** mechanical/safety packaging blueprint (`INR-21700-50G` case study; transfer BDU contactor/fuse/isolation discipline to Silver 02 prismatic LFP!).
- **`02-160`** (`10.3390/ma19132808`, 2026, 40p, review): Battery housing materials & circularity — cites **energy reduction value (`ERV`) = `0.069 Wh/(kg·km)`**. For Silver 02 (`+160 kg` passenger payload `582 → 742 kg`), that predicts **`~11 Wh/km` sensitivity** (plus rolling/grade deltas). Notes copper spot-heat-sink pins (`398 W/m·K`).
- **`02-415`** (2024, 16p, HIL+sim) & **`02-412`** (2026, 13p, review) & **`02-178`** (2023, 24p, Batteries): Cell-level adaptive optimization and BMS fault constraints (`02-178` cites `4.35 V` NMC cut-off — **do NOT apply to LFP `3.65 V`!**).
- **`02-427`** (`10.3390/en18112995`, 2025, 25p, bench): Hot-climate radiator fan thermal inertia study (`50 s` time constant, dual fans decouple cooling from `30–100 km/h` vehicle speed) — useful insight for Silver 02 crawling at `≤10–25 km/h` in Lagos traffic with minimal ram-air!

### 1.3 Motors, Inverters, Power Class Match & Fault Tolerance
| Paper ID | Year / pp. | Power / Voltage Class | Verified Finding | Applicability |
|---|---:|---|---|---|
| **`02-395`** (`10.56741/jnest.v5i01.1324`) | 2026 / 8p | **`1–10 kW` BLDC + SiC inverter** (`DSP/FPGA`) | **Exact Silver 02 power class (`8/12 kW`)!** Dynamometer-tested control smooths torque ripple from **`0.7–1.3 N·m` → `1.0–1.1 N·m`**. | **Direct reference** for inverter switching/torque-ripple damping & low-power SiC/MOSFET evaluation. |
| **`02-355`** (`10.54963/neea.v4i1.1073`) | 2025 / 21p | `1.5 kW` LEV PMBLDC | Light-EV motor drive modeling methodology (force → torque → speed → drive cycle). | Useful scaling template; smaller than Silver 02 `8 kW` cont. |
| **`02-276`** (`10.51483/ijaiml.6.3.2026.203-219`) | 2026 / 17p | `800 V / 350 kW` SiC (Class 8 truck) | `98.46%` eff @ `250 kW` with liquid-cooled low-inductance busbar. | **Huge scale mismatch** — transfer busbar layout principles only. |
| **`02-350`** (`10.5281/zenodo.23882546`) | 2026 / 5p | WBG review (SiC/GaN) | Flags SiC gate-oxide stability & short-circuit robustness; GaN (`650 V`) suited to OBC/LV DC-DC. | Supports **Si MOSFET / GaN-helper or proven SiC** for `102.4 V` traction (do not over-buy `1,200 V` modules!). |
| **`02-325`** (`10.3389/fmech.2026.1948698`) | 2026 / 8p | In-wheel motor review | Summarizes wheel-end diameter (`280–400 mm`), sealing & **unsprung mass** trade-offs. | Validates Silver 02 choosing **chassis-mounted rear motor + half-shafts** over IWMs for Lagos potholes! |
| **`02-092`** (`10.1109/tte.2020.2997354`) | 2020 / 10p | Dual-motor OEWIM (`D4WD`) | Interrupt-free fault-tolerant operation after single inverter failure. | Out of Silver 02 single-motor budget, good reference for limp-home diagnostics. |
| **`02-390`** (`10.3390/su18178838`) | 2026 / 26p | EoL EV motors in **SSA microgrids** | Evaluates circular repurposing of EV traction motors in Sub-Saharan Africa. | Supports **local serviceability & second-life** planning in Lagos. |

### 1.4 Chargers, LV DC-DC, Solar Converters & Brake/Steer Actuators
- **OBC & LV DC-DC (`DISC-08`):**
  - **`02-361`** (`10.5281/zenodo.23452830`, 2026, 6p, sim): **`360 W` LEV two-stage charger** (PFC boost `400 V` → ZVS LLC `60 V / 6 A`, stable `59.4 V` out). Easily scalable topology to Silver 02's `880 W` AC slow OBC (`102.4 V / ~8 A`).
  - **`02-314`** (`10.5281/zenodo.17573303`, 2025, 5p, sim): **`1 kW` synchronous buck HV→12 V DC-DC** (`83.33 A`, `0.0417 V` ripple) — direct benchmark for Silver 02's LV rail (`1.5 kW` nom / `2.89 kW` worst-case pulse `DISC-08`!).
  - **`02-134`** (`10.1109/access.2020.3004238`, 2020, 22p, HIL): Scalable 4-fidelity modeling of interleaved bidirectional DC-DC (`2.7–4.3%` error vs. `40–100 kHz` switching sweep).
- **Solar / PV Integration:**
  - **`02-143`** (`10.11591/ijape.v12.i3.pp255-276`, 2023, 22p, HIL+sim): SEPIC DC-DC combining grid + standalone PV (`48 V` class, `25 A`, `406–809 W` @ `97.94%` tracking).
  - **`02-093`** (`10.3390/en10070943`, 2017, 31p, sim): On-board PV bus simulation (`123.8` vs `118.9 kWh/100 km` rooftop vs full-body) — shows realistic **single-digit `%` contribution** from body PV even with huge panels!
  - **`02-402`** (2026, `100 W` PV inductive WPT, `1–3 cm` gap, `12 W` bench) & **`02-334`** (2025, PV-fed FOC drive): Concept/background only; plug-in AC remains primary for Silver 02.
- **Actuators & Sensing Hardware:**
  - **`02-275`** (`10.3390/machines13080730`, 2025, 19p, field+bench): EMB wheel-vibration study shows **`80–85 ms` wheel-speed oscillation period** → Nyquist requires **`≥25 Hz` (`≤40 ms`)**, bench uses **`200 Hz` (`5 ms`)** sampling & **`0.0025 m/s`** speed resolution!
  - **`02-401`** (`10.21831/jpvo.v7i1.79137`, 2024, 20p, field): Small-EV steer-by-wire with linear sensors tested to `40 km/h` straight-line — informative sensor feedback, **NOT certified ASIL-D** (reinforces **`DISC-08`**: keep mechanical steering column for manual driving!).

---

## 2. Concrete Hardware Recommendations for Silver 02 / Silverpod 3
1. **Thermal Design (`Gate 1 Priority`):** Do NOT assume passive sealed air is safe at `35–40 °C` Lagos ambient (`02-293` hit `82 °C` @ `1 C` from `25 °C`!) or PCM-only (`02-060` saturates). Validate actual pack C-rate (note `8 kW / 7.99 kWh ≈ 1.0 C` continuous, `12 kW ≈ 1.5 C` peak!) with **forced air/fan-assisted or cold-plate cooling** decoupled from road speed (`02-427`) + BDU protection (`02-034`).
2. **Power Electronics Right-Sizing:** Stay in the **`150–200 V` low-voltage MOSFET** or compact SiC bracket for `102.4 V` nominal / `116.8 V` max (`02-395`, `02-350`), NOT `800 V / 1,200 V` truck modules (`02-276`). Size the **HV→12 V DC-DC for `≥2.0 kW` continuous / `3.0 kW` peak** (`DISC-08`, `02-314`).
3. **PV Reality Check:** Treat `02-408`'s `300 W` MPPT boost converter architecture as clean hardware inspiration, scaled to **Silver 02's `8` narrow curved rear islands (`124.08 Wp` total, `66.12 Wh/day` net)** with **per-string/island boost MPPT + low-sleep-current shutdown (`<1.5 W` standby per `DISC-10`)**.
4. **Wheel-Speed Sampling & Unsprung Mass:** Keep **chassis-mounted rear motor** (`02-325`), instrument wheel-speed encoders at **`≥100–200 Hz` (`5–10 ms`)** (`02-275`), and instrument braking distance, strain, slope, and fatigue (`02-408` explicit gap!).
