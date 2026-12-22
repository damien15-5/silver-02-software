# Collection 04 Synthesis — Broader EV Research (`04_Broader_EV_Research`)

> **Corpus Scope:** **`359`** local PDFs indexed in `/home/antigravity/silver-02-research/index/existing_drive_read_catalog.csv` | **`28`** deeply read papers with grounded cards in `existing_drive_cards/04_Broader_EV_Research/` (`2018–2026`; `16` published in `2025–2026`).
> **Evidence Profile (28 deeply read):** Mix of `policy/survey/LCA` (incl. Nigeria & Sub-Saharan Africa), `road/field` LEV & solar-charging studies, `Journal of Power Sources` / `Applied Energy` battery/solar modeling, and `simulation` papers.
> **Target Vehicle Context:** Silver 02 / Silverpod 3 (`<$10,000` retail target, `$6,650` parts+assembly baseline, `32S 102.4 V / 78 Ah` LFP, `124.08 Wp` rear solar, `52–76 km` usable @ `90–130 Wh/km`, Lagos Nigeria).

---

## 1. Key Themes & Verified Findings

### 1.1 Nigeria, Sub-Saharan Africa & Emerging-Economy EV Reality
| Paper ID | Year / pp. | Evidence | Verified Quantitative / Policy Findings | Silver 02 / Lagos Strategic Implication |
|---|---:|---|---|---|
| **`04-390`** (`10.3390/vehicles8020037`) | 2026 / 71p | `policy/LCA` | Comprehensive LMIC EV transition study (SSA & South Asia): **LFP (`34–246 kg CO₂-eq/kWh`)** and SIBs (`40–70`) reduce material risk vs. high-impact NMC; fossil-grid use phase = **`65–70%`** of GWP (up to `175 g CO₂-eq/VKT`); **3-year depreciation `>50%`** (vs `~40%` developed); **`<5` public chargers / `100k` pop** in `>70%` of studied countries (vs `28` global median). | **Directly validates LFP chemistry**, warns resale value relies on battery health/serviceability, and proves Silver 02 MUST be **home/workplace slow-charge self-reliant** (`880 W` AC), not public-DC dependent! |
| **`04-395`** (`10.1016/j.jtte.2025.11.002`) | 2026 / 39p | `policy/overview` | Six SSA countries (**incl. Nigeria**, South Africa, Kenya, Rwanda, Uganda, Ethiopia) represent **`~70%` of SSA vehicle sales** & `45%` of population; urban electricity access `>70–90%`, yet **severe power outages** dominate operational risk. | Design OBC for **wide-range / brownout-tolerant AC input** + surge protection & solar-carport compatibility. |
| **`04-486`** (`10.5281/zenodo.25396236`) | 2026 / 12p | `survey (n=400)` | Nigeria EV road infrastructure & logistics study (`n = 400` transport/logistics/provider respondents) showing infrastructure deficits strongly constrain EV logistics operations. | Confirms **road quality + charging reliability**, not just vehicle specs, govern Lagos commercial viability. |
| **`04-467`** (`10.5281/zenodo.25396040`) | 2026 / 11p | `survey/policy` | Nigeria EV infrastructure challenges: notably finds **low public awareness (`mean = 2.2`) is NOT the main barrier** — infrastructure, grid, and financing are. | Focus programme energy on **ruggedness, `<$10k` cost, and charging ease**, not novelty marketing. |
| **`04-388`** (`10.3390/wevj17110586`) | 2026 / 33p | `review` | Stressed-grid smart charging & V2G in South Africa: highlights `7.4–22 kW` AC destination nodes vs. sparse `50–150 kW` corridors (`100–150 km` apart). | Silver 02's tiny **`6.8 kWh` usable pack** (`~8 h` @ `880 W` AC!) puts **minimal strain on stressed grids** compared to `60–100 kWh` SUVs. |
| **`04-113`** (`10.1016/j.esd.2020.05.007`) | 2020 / 13p | `sim+LCA` | South Africa PV carports: charging solely on coal-heavy grid can raise CO₂ (`2,777 vs 2,251 kg/yr`, `+23%`) — **daytime PV carport charging flips the balance**. | **Pairs cleanly with Silver 02:** `880 W` plug-in into a small **`1–2 kWp` home/office solar-inverter carport** decouples charging from Lagos outages & diesel gensets! |
| **`04-453`** (`10.5281/zenodo.23739853`) | 2026 / 15p | `TEA/LCA` | Emerging-market BEV vs. strong hybrid breakeven: `77–80k km` nominal (`88–96k km` discounted @ `6%`) for passenger cars due to battery CapEx. | Reinforces keeping Silver 02's **pack right-sized at `~8 kWh` LFP** (`<$10k` retail target!) rather than chasing `20+ kWh`! |
| **`04-468`** (2026, 11p) & **`04-431`** (2025, 15p) & **`04-148`** (2019, 14p) | 2019–26 | `policy/LCA` | Circular economy & **second-life LFP** in smart buildings (`04-148`: `2,500` EV days → stationary storage) & avoiding informal battery-waste recycling (`04-468`). | Plan **modular removable LFP pack** for post-EV Lagos solar-backup second life! |

### 1.2 Micro-EV / Light Electric Vehicle (LEV) Energy & Real-World Usage Benchmarks
- **`04-513`** (`10.3390/en15041278`, 2022, 23p, Energies): Real-world energy benchmarks: **Renault Twizy `67.8 Wh/km`**, **Tazzari Zero `87.9 Wh/km`**, Tesla Model S `199.5 Wh/km`, Kia Soul `216.7 Wh/km`. → **Directly validates Silver 02's `90–130 Wh/km` design range** (`52–76 km` usable) as conservative and realistic once AC + Lagos stop-and-go + `742 kg` gross are included!
- **`04-542`** (`10.3390/futuretransp5030119`, 2025, 21p, **GPS field study, `n = 27`**): Two-week GPS tracking of LEV owners: **mean trip `6.24 km` (`SD 2.67`, median `5.70 km`)**; **`24/27` (`89%`) would choose the same LEV again**; none felt unsafe! → Confirms Silver 02's **`52–76 km` range easily covers `8–12×` typical LEV trips**.
- **`04-536`** (`10.3390/wevj13100183`, 2022, 11p, WEVJ): Replacing passenger-car trips with micro-EVs yields **`24 g CO₂eq/km`** lifecycle (incl. manufacturing).
- **`04-580`** (`10.3390/app11199316`, 2021, 34p, **`road/field`** @ `~50 km/h`): Aging + thermal + auxiliaries cut EV residual range from **`~60 km` → `~46 km` (`−23%`)** (end-of-trip `~48 → ~37 km`). → **Critical warning for Silver 02 range gauge:** show conservative **SOH- and AC-adjusted range (`~40–58 km` aged/hot-day)** rather than fresh-cell `76 km`!

### 1.3 Vehicle-Integrated PV (VIPV) vs. Battery Life & Realistic Yield
- **`04-253`** (`10.1016/j.jpowsour.2024.236117`, 2025, 13p, *Journal of Power Sources*): **Headline finding of Collection 04:**
  - **Gradual VIPV charging reduces grid charging frequency by `23%`** and **cuts first-year calendar aging by `9%`**!
  - **V2G cycling reduces battery life by `12.5 years` (NMC) vs. `3.9 years` (LFP)!**
  - → **Massive validation of Silver 02's LFP pack + trickle solar architecture — and clear reason to SKIP bidirectional V2G cycling** (saves pack life & OBC cost!).
- **`04-125`** (`10.3390/app12094523`, 2022, 15p, **`road/field`**): `887` supervised workplace solar charging sessions (`12.4 MWh` total; sunny day `227 kWh` demand vs `551 kWh` PV).
- **`04-366`** (`10.1007/s44291-025-00139-x`, 2025, 22p, review): Solar EV charging review noting **Sub-Saharan irradiance (`3.5–6 kWh/m²/day` Uganda benchmark)** and variability of direct PV charging.
- **`04-479`** (2026, 9p, bench/policy) & **`04-149`** (2025, 17p, Lightyear `83 Wh/km` / `0.7 kph` solar trickle) & **`04-582`** (2024, `ANFIS` MPPT `98.6–99.8%` tracking) & **`04-209`** (2026, 17p, PV+supercap ML EMS) & **`04-489`** (2025, 22p, PV-fed BLDC boost) & **`04-179`** (2018, 13p, PV charger MPC):
  - **Scale Reality Warning (`DISC-02/10`):** `04-479` claims `+12–22 km/day` *for full horizontal rooftop solar*. **Silver 02's vertical curved rear array is only `0.6204 m² / 124.08 Wp` (`186.12 Wh/day` gross, `66.12 Wh/day` net @ `5 W` standby ≈ `0.5–0.7 km/day`).** Never market rooftop-PV range figures for Silver 02! Use `04-253` trickle-charging / standby-offset framing honestly.

---

## 2. Strategic Recommendations for Silver 02 / Silverpod 3
1. **Chemistry & Grid Fit Confirmed:** Keep **`32S 102.4 V / 78 Ah` LFP** (`04-390`, `04-253`), **avoid V2G** (`04-253`), and pair **`880 W` brownout-tolerant AC charging** with **optional `1–2 kWp` external carport solar** (`04-113`, `04-395`) for Lagos outages.
2. **Honest Range & Solar Messaging:** Target **`52–76 km` fresh / `~40–58 km` aged+AC** (`04-580`, `04-513`), covering `8–12×` typical LEV trips (`6.2 km`, `04-542`). Frame the `124 Wp` rear PV as **standby offset + trickle health aid** (`04-253`), NOT a solar-self-powered car (`DISC-02/10`).
3. **Second-Life & Circularity:** Design the `Option A` pack as a **serviceable, modular unit** suited for post-EV Lagos solar-backup second life (`04-148`, `04-468`), protecting resale value against emerging-market `>50%` 3-year depreciation (`04-390`).
4. **Still Missing (Covered by M3a):** Zero papers in `04_Broader_EV_Research` address Lagos pothole/flood/`keke`/`okada` perception, wheelchair transfer doors, or adaptive hand controls — verify those in `new_syntheses/`.
