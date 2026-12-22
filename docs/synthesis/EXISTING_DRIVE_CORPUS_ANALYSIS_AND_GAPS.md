# Existing Drive EV Research Corpus: Quantitative Analysis, Critical Gaps & M3 Blueprint

> **Source Index:** `/home/antigravity/silver-02-drive/06_Research_Indexes_and_Guides/START HERE - Team Drive EV Paper Index.csv` (`1,542` unique entries; verified superset with **`0` missing titles** from all 11 other CSVs in `06_Research_Indexes_and_Guides/`).
> **Dedup Keys Exported for M3:** `/home/antigravity/silver-02-synthesis/existing_corpus_dedup_keys.json` (`807,792` bytes; **`1,542` normalized titles, `1,542` normalized DOIs, `18` arXiv IDs**).

---

## 1. Exact Corpus Inventory & Composition

### 1.1 CSV Reconciliation
- `01..04 - * - 250 Papers.csv`: `4 × 250 = 1,000` Core papers (matches `MASTER - 1000 EV Research Papers.csv` & `Core 1000 - Find each paper or PDF pack.csv`).
- `01..04 - Full Collection and PDF Locator.csv`: `380 + 385 + 281 + 456 = 1,502` rows (matches `PDF Locator and Full Research Index.csv`).
- **`START HERE - Team Drive EV Paper Index.csv`**: **`1,542` unique entries** = **`1,502` + `40` extra open PDFs** (`1,088` local PDFs in Drive + `454` publisher/repository link only).
- **Local PDF volume:** `1,088` PDFs totaling **`22,549` pages** (mean **`20.7` pp./paper**, max **`97` pp.**). Verified in M1a: `1,048/1,048` ZIP-pack references already exist inside the `1,088` individual PDFs.

### 1.2 By Collection & Availability
| Collection | Total | Individual PDF in Drive | Publisher/Repo Link Only | PDF Share |
|---|---:|---:|---:|---:|
| **Broader EV Research** | `467` | `359` | `108` | 76.9% |
| **EV Hardware** | `391` | `275` | `116` | 70.3% |
| **EV Software** | `386` | `275` | `111` | 71.2% |
| **Road, Hardware & Software Integration** | `298` | `179` | `119` | 60.1% |
| **TOTAL** | **`1,542`** | **`1,088`** | **`454`** | **70.6%** |

### 1.3 Work Type, Years, Venues & Licenses
- **Work type:** `1,375` articles (89.2%), `167` reviews (10.8%).
- **Year distribution (strong recent skew):** `2010: 2`, `2011: 3`, `2012: 8`, `2013: 8`, `2014: 18`, `2015: 22`, `2016: 30`, `2017: 23`, `2018: 46`, `2019: 98`, `2020: 127`, `2021: 152`, `2022: 149`, `2023: 206`, `2024: 210`, `2025: 236`, `2026: 204` (**54.5% published 2023–2026!**).
- **Top venues:** *Energies* (`250`), *World Electric Vehicle Journal* (`119`), *IEEE Access* (`113`), *Sustainability* (`64`), *Applied Sciences* (`54`), *Electronics* (`31`), *Batteries* (`28`), *Zenodo* (`26`), *Scientific Reports* (`25`), *Sensors* (`20`), *Machines* (`16`), *Vehicles* (`16`), *Applied Energy* (`14`), *TRD* (`14`). **Notice: almost NO CVPR / ICCV / ECCV / NeurIPS / CoRL / ICRA / IROS / RSS / arXiv cs.CV / cs.RO autonomous-driving papers (`only 18 arXiv IDs total`!)**
- **Licenses:** `cc-by` (`1,276`), `cc-by-nc-nd` (`97`), blank/unlisted (`83`), `cc-by-sa` (`33`), `other-oa` (`28`), `cc-by-nc` (`24`), `cc-by-nc-sa` (`1`).

### 1.4 Where the Existing Library IS Strong (Keep & Reuse!)
Top topics with strong local PDF coverage:
- **Traction motor & drivetrain** (`68`), **Battery pack & thermal HW** (`64`), **Battery estimation & diagnostics** (`65`), **Onboard energy management** (`59`), **Inverter & converters** (`54`), **Road contact, tires & friction** (`53`), **Structure & chassis** (`50`), **Diagnostics & telemetry** (`45`), **Range & charging control** (`44`), **Motor & traction control** (`43`), **Charging & solar HW** (`37`), **Vehicle state & sensors** (`36`), **Brake actuation & road contact** (`35`), **Onboard braking control** (`34`).
- **Specific refined check:** **Regenerative braking / brake blending** = **`69` papers (`46` PDFs)** — well covered! (Anchored by the `06` *Braking and road interface* reading guide.)

---

## 2. CRITICAL GAP AUDIT Relative to Silver 02 / Silverpod 3

*Every count below was audited with regex AND manually screened to strip false positives (e.g., `"BEV"` = Battery Electric Vehicle, `"accessible"` = range/equity, `"foreign object detection"` = wireless charging, `"MPC"` = battery thermal MPC).*

| # | Silver 02 / Silverpod 3 Required Domain | Raw Regex Hits | **TRUE Relevant Papers** | Local PDFs | Severity | Evidence / Why Missing |
|---|---|---:|---:|---:|---|---|
| **1** | **Waymo** (ChauffeurNet, Waymo Driver, Waymax, MotionTransformer, EMMA, WOMD) | `0` | **`0`** | `0` | **🔴 CRITICAL** | Zero mentions anywhere in 1,542 titles |
| **2** | **Tesla FSD / BEV / Occupancy Networks** (HydraNet, Occ3D, FlashOcc, SurroundOcc, TPVFormer) | `0` | **`0`** | `0` | **🔴 CRITICAL** | Zero mentions (only *"BEV"* = Battery Electric Vehicle!) |
| **3** | **Chinese AV Makers & End-to-End Stacks** (Huawei ADS, XPeng XNGP, NIO NAD, Li Auto, Baidu Apollo, Momenta, Pony.ai, WeRide) | `0` | **`0`** | `0` | **🔴 CRITICAL** | Zero OEM/stack papers |
| **4** | **E2E / BEV / VLA Driving Models** (UniAD, VAD, VADv2, BEVFormer, BEVDet, BEVFusion, Sparse4D, SparseDrive, StreamPETR, DriveVLM, DriveLM, DiffusionDrive) | `1` *(FP)* | **`0`** | `0` | **🔴 CRITICAL** | 1 hit was *"Battery Electric Vehicle (BEV) adoption in Norway"* |
| **5** | **Camera + 4D/Corner Radar Fusion** (`7-cam + 5-radar` architecture: CRN, CenterFusion, RCBEVDet, SimpleBEV, RadarOcc, RaCFormer) | `1` *(FP)* | **`0`** | `0` | **🔴 CRITICAL** | 1 hit was wireless charging foreign-object detection! |
| **6** | **Online HD Mapping / SLAM / Visual Localization** (MapTR/v2, HDMapNet, VectorMapNet, StreamMapNet, OpenLane-V2, visual-inertial SLAM) | `0` | **`0`** | `0` | **🔴 CRITICAL** | Zero papers |
| **7** | **SOTIF (ISO 21448), Runtime Safety Monitors & Simplex** (RSS, CBF, runtime assurance, fail-operational autonomy, ODD monitoring) | `0` (`ISO 26262`: `1`) | **`0` SOTIF** (`1` ISO 26262) | `0` (`1`) | **🔴 CRITICAL** | Only 1 powertrain sensor fail-operational paper |
| **8** | **World Models & Sim2Real for Driving** (GAIA-1, Vista, DriveDreamer, DriveSim, 3DGS driving, weather/domain adaptation) | `0` | **`0`** | `0` | **🔴 CRITICAL** | Zero papers |
| **9** | **Lagos / Developing-World / Unstructured / Pothole / Mixed Traffic (`keke`/`okada`/danfo) Perception** | `11` *(mostly policy)* | **`0` perception** (`5` EV policy/adoption) | `0` (`5`) | **🔴 CRITICAL** | All Nigerian/Sub-Saharan hits are EV policy/circularity/adoption — zero perception, pothole, or informal-traffic modeling |
| **10** | **VRU / Pedestrian / Motorcycle / Cyclist Perception** | `8` *(all 2W EVs)* | **`0` perception** | `0` | **🔴 CRITICAL** | All hits are 2-wheeler hub motors/enclosures |
| **11** | **Adaptive Hand Controls / Wheelchair Ergonomics / Low-Grip Micro-EV** | `6` *(mostly FP)* | **`0` hand controls** | `0` | **🟠 HIGH** | Hits were *"accessible capacity tracking"* & *"adaptive drivability maps"* |
| **12** | **Low-Speed Ackermann MPC / Trajectory Tracking** (non-4WID, pure pursuit/Stanley/MPC) | `44` *(38 battery/PT MPC)* | **`6`** | `3` | **🟠 HIGH** | Most MPC hits are battery/thermal, not lateral/Ackermann control |
| **13** | **Tropical / High-Ambient LFP Thermal, BMS & Ageing** | `7` | **`3` LFP** (`0` tropical LFP!) | `2` | **🟠 HIGH** | Only 3 LFP-titled papers; 1 SiC high-ambient inverter (link-only) |
| **14** | **Curved / Partial-Shading Solar EV (VIPV) & MPPT** | `15` | **`3` VIPV/partial-shade** | `3` | **🟡 MEDIUM** | Needs multi-string curved/partial-shade micro-EV MPPT + standby loss |
| **15** | **CAN / CAN-FD / Automotive Ethernet / Time Sync (PTP/gPTP)** | `3` | **`3`** | `3` | **🟡 MEDIUM** | Missing time-sync (20 ms = 250 mm shift @ 45 km/h per E13!) & automotive Ethernet |
| **16** | **Tire-Road Friction / Hydroplaning / Wet Flooded Roads** | `9` | **`9`** | `6` | **🟢 MODERATE** | Decent start; add low-speed wet/flooded micro-EV braking + pothole dynamics |

---

## 3. Reading Guides Context (`06_Research_Indexes_and_Guides/`)
- `START HERE - Silver 02 Engineering Map.md`: Clearly frames the corpus as EV hardware/software/road-interface (explicitly distinguishes simulation vs. bench vs. road evidence, and calls out **stationary boarding/hand-control mockup first**).
- `Braking and road interface - reading guide.md`: Solid 4-step spine linking regenerative/friction blending, dynamometer HIL, SR-UKF adhesion estimation, and EPA/Argonne/Stanford benchmarks.
- `Onboard Computer and Sensors - research map.md`: Recommends AUTOSAR Classic / NXP S32K3, foxBMS 2 vs. Libre Solar C1, TI traction-inverter refs, CAN-FD/OVMS, EVerest, and an interface register keeping *command* vs. *measured response* separate.
*(Note: None of the 3 guides cover Waymo/Tesla/Chinese AV stacks, camera-radar BEV perception, online mapping, world models, or Lagos unstructured-road vision — confirming those were completely absent from the Drive upload.)*

---

## 4. Concrete Prioritized Seed & Query Blueprint for M3 (`worker_additional_research`)

**Target:** Download, verify (`%PDF-`), extract text, and produce structured reading cards for **`180–260` genuinely NEW open-access papers** (predominantly **arXiv `cs.CV`, `cs.RO`, `cs.LG`, `eess.SY`, `eess.IV`**, CVPR/ICCV/ECCV/NeurIPS/CoRL/ICRA/IROS/RSS open-access PDFs, and Crossref/OpenAlex CC-BY journals).

**Mandatory Deduplication Rule (BEFORE downloading every candidate):**
Load `/home/antigravity/silver-02-synthesis/existing_corpus_dedup_keys.json` and REJECT any candidate whose:
- normalized DOI ∈ `unique_normalized_dois` (`1,542` keys), OR
- normalized title ∈ `unique_normalized_titles` (`1,542` keys), OR
- extracted arXiv ID (`YYYY.NNNNN`, version stripped) ∈ `unique_arxiv_ids` (`18` keys).

### Priority Tier 1 — Autonomous Driving Core Stack (Target: `100–130` PDFs)
1. **E2E Planning & Foundation / VLA / Diffusion Driving (`25–30` PDFs):**
   - Seeds: `UniAD`, `VAD`, `VADv2`, `SparseDrive`, `DiffusionDrive`, `DriveVLM`, `DriveLM`, `EMMA` (Waymo), `OpenEMMA`, `Alpamayo` / `TransFuser` / `InterFuser` / `TCP` / `GenAD` / `Hydra-MDP` / `LAW` / `GoalFlow`.
   - arXiv query: `(all:"end-to-end autonomous driving" OR all:"vision-language-action" OR all:"diffusion planner") AND (cat:cs.CV OR cat:cs.RO)`
2. **Waymo & Industry Benchmarks / Motion Forecasting (`15–20` PDFs):**
   - Seeds: `ChauffeurNet`, `Waymo Open Dataset`, `Waymax`, `MotionTransformer (MTR/MTR++)`, `QCNet`, `MultiPath++`, `SceneTransformer`, `HPTR`, `SMART`, `nuScenes`, `Argoverse 2`, `NAVSIM`, `Bench2Drive`, `OpenSCENARIO`.
3. **BEV, Occupancy & Edge-Efficient Surround Perception (`20–25` PDFs):**
   - Seeds: `BEVFormer` (v1/v2), `BEVDet`, `BEVDepth`, `StreamPETR`, `Sparse4D` (v2/v3), `FlashOcc`, `Occ3D`, `SurroundOcc`, `TPVFormer`, `Fast-BEV`, `MatrixVT`, `PointPillars`, `RT-DETR`, `YOLO-World` / `YOLOP` / `YOLOPv2`. *(Prioritize compute-efficient/Orin/edge-deployable architectures suited to Silver 02's 110 W compute budget!)*
4. **7-Camera + 5-Radar Fusion & 4D mmWave Radar (`15–20` PDFs):**
   - Seeds: `BEVFusion`, `CRN` (Camera Radar Net), `CenterFusion`, `RCBEVDet`, `Simple-BEV`, `RadarOcc`, `RaCFormer`, `FUTR3D`, `TJ4DRadSet`, `View-of-Delft (VoD)`, `K-Radar`, fisheye camera BEV perception (`WoodScape`, `FisheyeBEV`, `Surround-view fisheye`).
5. **Chinese AV Ecosystem & Open Stacks (`10–15` PDFs):**
   - Queries: `Baidu Apollo`, `OpenDriveLab`, `DriveTransformer`, `SparseOcc`, `OmniDrive`, `XPeng` / `NIO` / `Huawei ADS` / `Li Auto` / `Momenta` open technical reports & `nuPlan`/`WOD` winners (e.g., `BEV-Planner`, `PARA-Drive`, `DriveMLM`, `Senna`).
6. **Online HD Mapping, Vectorized Maps & SLAM/Localization (`15–20` PDFs):**
   - Seeds: `MapTR`, `MapTRv2`, `HDMapNet`, `VectorMapNet`, `StreamMapNet`, `OpenLane-V2`, `SuperMapNet`, `MapTracker`, `ORB-SLAM3`, `VINS-Mono`, `LVI-SAM`, `ESKF`/`IEKF` GNSS-IMU-wheel odometry for urban canyons.

### Priority Tier 2 — Lagos / Silver 02 Operational Reality & Safety (Target: `60–90` PDFs)
7. **Unstructured / Developing-World Roads, Potholes, Floods & Mixed Traffic (`15–20` PDFs):**
   - Queries: `IDD` (India Driving Dataset), `RDD2022` (road damage/pothole detection), `pothole detection monocular depth`, `unstructured road segmentation`, `mixed traffic autonomous driving`, `motorcycle rickshaw tricycle detection`, `flooded road drivable area segmentation`, `rain harmattan dust fog autonomous camera`, `low-light night driving perception`.
8. **World Models, Neural Rendering & Sim2Real (`15–20` PDFs):**
   - Seeds: `GAIA-1`, `Vista`, `DriveDreamer`, `DriveDreamer-2`, `MagicDrive`, `StreetGaussians`, `DriveStudio`, `HUGSIM`, `NeuRAD`, `Sim2Real autonomous driving domain adaptation`, `CARLA` / `SUMO` co-simulation.
9. **SOTIF (ISO 21448), Runtime Safety Monitors, Simplex & CBF (`12–18` PDFs):**
   - Queries: `ISO 21448 SOTIF autonomous`, `Simplex architecture runtime safety monitor`, `Control Barrier Function autonomous driving`, `Responsibility-Sensitive Safety (RSS)`, `ISO 26262 fail-operational steering braking`, `ODD monitoring out-of-distribution perception`, `conformal prediction autonomous planning`.
10. **Low-Speed Ackermann MPC, Kinematics & Fault-Tolerant Control (`10–12` PDFs):**
    - Queries: `Ackermann steering MPC path tracking low speed`, `nonlinear MPC obstacle avoidance micro EV`, `pure pursuit vs MPC vs Stanley`, `split-mu wet braking stability control`.

### Priority Tier 3 — Silverpod 3 Hardware, Climate & Accessibility Gaps (Target: `25–40` PDFs)
11. **Tropical / High-Ambient LFP Thermal, BMS & Ageing (`10–15` PDFs):**
    - Queries: `LiFePO4 high temperature 40C 45C aging tropical`, `LFP thermal management air liquid cooling micro EV`, `BMS state of charge extended Kalman filter LFP flat OCV`, `PyBaMM LFP parameterization`.
12. **Curved / Partial-Shading Solar EV (VIPV) & MPPT (`6–10` PDFs):**
    - Queries: `vehicle-integrated photovoltaic partial shading MPPT curved surface`, `micro EV solar range extension tropical`, `distributed micro-inverter MPPT automotive`.
13. **Adaptive Hand Controls, Wheelchair Transfer & Accessibility (`6–10` PDFs):**
    - Queries: `adaptive hand controls electric vehicle ergonomics`, `thumb rocker drive-by-wire brake override ISO`, `wheelchair accessible micro EV transfer door 800mm`, `low grip strength driver interface`.
14. **Time Synchronization, PTP/gPTP & Automotive Networks (`4–5` PDFs):**
    - Queries: `IEEE 802.1AS gPTP camera radar synchronization autonomous`, `CAN-FD automotive Ethernet latency budget ADAS`, `GMSL2 camera timestamp calibration`.

*(Total blueprint: **`185–260` genuinely new open-access PDFs**, bringing combined indexed corpus to **`~1,727–1,802` unique papers** and local PDFs to **`~1,273–1,348`**, completely bridging the gap between the Drive's EV-hardware library and a full Waymo/Tesla/Chinese-AV-grade autonomous micro-EV engineering library!)*
