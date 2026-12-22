# Lagos Simulations V1 → V2 → V3 → V4: Deep Engineering Analysis

> **Clarification:** *Lagos Simulator V1* (`04_Lagos_Simulations/v1/`) is **generation 1 of Silver 02's Lagos driving simulator** — it uses the Silver 02 B01 geometry and is completely unrelated to legacy concept pods.
> **Validation Boundary:** All four generations are **synthetic off-road research prototypes** with uncalibrated dynamics, stylized Three.js visuals, flat bridge approximations, and uncalibrated Lagos traffic. They must stay isolated from physical vehicle actuators.

---

## 1. Cross-Generation Architecture Comparison (V1 → V2 → V3 → V4)

| Feature | **V1** (`v1/`, *Lagos Instructions*, 3 pp.) | **V2** (`v2/`, *V2 Field Guide*, 18 pp.) | **V3** (`v3/`, *V3 Training Guide*, 8 pp.) | **V4** (`v4/`, partial snapshot) |
|---|---|---|---|---|
| **Traffic & physics engine** | **Eclipse SUMO 1.29.0 + TraCI** (lane-based microscopic traffic); NO free steering, suspension, or tyre slip | **Custom JS 240 Hz 4-corner vehicle dynamics** (`dynamics.js`) + 30 Hz JS local traffic (`drive.js`); SUMO graph retained for routing only | Same 240 Hz JS dynamics (**now parameterized** via `web/vehicle.json` + runtime `profile={}` override) + 30 Hz traffic | Identical to V3 (**14 of 16 files SHA-256 identical** to V3) |
| **Road network & data** | Full OSM Lagos extract (`2.68–4.39°E, 6.34–6.77°N`): `138,011` highway ways, `2,298,247` buildings, **`515,808` directed edges (`457,774` passenger)**, `164` signal programs, `2,789` SQLite tiles | Pre-indexed **`data/roads.ndjson.gz`**: `457,774` directed passenger edges, **`831,604` successor links**; SciPy Dijkstra routing across 13 named areas + `lat,lon` | Identical `roads.ndjson.gz` & `tiles.sqlite` (symlinked canonical copy) | Same `roads.ndjson.gz` & `tiles.sqlite` **PLUS unique `terrain.py` & `data/terrain.npy`** (elevation grid!) |
| **Control & AI** | High-level SUMO commands (`limit 0–45 km/h`, `lane -1/0/+1`) | Manual `WASD/R` + **ReLU MLP demo driver** (`48-32-20`, `policy.json`, 7 privileged inputs) trained on `91,000` rows, tested on `14,000` | External **Gymnasium `SilverEnv`** (`silver_env.py`) forcing Manual mode; `[steer, signed_throttle, brake]` | No `silver_env.py` or JS/HTML bundles in V4 folder (partial snapshot!) |
| **Sensors & labels** | C1–C7 B01 cubemap snapshots (`960×540` via `record.py` + Playwright), privileged SUMO state JSONL | Adds **10 Hz simulated LiDAR** (`16×360 = 5,760` rays, 80 m clear) + **front radar** (`107° FOV`, 110 m, building occlusion) | Adds **per-pixel ground truth** (`semantic` 16 classes, `instance`, `depth_cm` uint16), 2D projected boxes, **14-tree road classifier** (`perception.json`), sensor noise/dropout, `delayTicks` | `web/rig.json` (SHA-256 identical to B01), `web/perception.json`, `web/policy.json`, `web/vehicle.json`, `web/atlas.json`, `web/map.png`, `web/car.glb` |
| **Weather, water & terrain** | Visual presets (`Clear`, `Rain`, `Storm`, `Night`, `Harmattan`), surfaces (`Asphalt`, `Mapped`, `Mixed`, `Potholes`, `Mud`, `Grass`, `Gravel`); flat terrain | Adds **elliptic flood basin storage model** (`catchment = 3,100 m²`, runoff `0.89`, cap `340 mm`, storm preset `170 mm` init + `150 mm/h` rain + `5 L/s` drain) | Adds runtime `rain`, `water`, `drain`, `physics`, `maxError`, `stopOnContact` overrides | **Adds real Lagos elevation data (`terrain.npy`)** from AWS Terrain Tiles (Terrarium zoom 11) |
| **Vehicle fitting / QA tools** | `test.py`, `checks.py`, `prepare_network.py`, `playback.sh` (905 s regional replay) | `train.py`, `tests.cjs`, `capture.py` (16 Chromium screenshots) | **`calibrate.py`, `compare.py`, `test_training.py`, `record.py --replay`, `check_rig.py`, `vision.py`, `benchmark.cjs`** (`stress.json`, `endurance.json`) | Only `import_graph.py`, `terrain.py`, `requirements.txt`, licenses |
| **3D Car GLB** | `v1/web/car.glb` (`8.26 MB`, distinct older export) + `Silver-02-Lagos-Android.glb` (6.8 s Akin Adesola animation) | `v3/web/car.glb` (`9.14 MB`, separated wheel groups for spin/steer/hub motion) | Same `9.14 MB` canonical `car.glb` | Same `9.14 MB` symlink |

> **V4 Snapshot Warning:** `04_Lagos_Simulations/v4/` contains **16 files** (plus empty `results/` and `samples/` dirs), **missing `world.py`, `silver_env.py`, `dynamics.js`, `drive.js`, `web/index.html`, and `web/main.js`**. It is **NOT runnable standalone** — it is a partial drop whose **two unique assets** are:
> - **`v4/terrain.py` (1,397 B)**: Fetches AWS S3 Terrarium zoom-11 PNG elevation tiles covering UTM 31N `X ∈ [−76,000, +115,000] m` (191 km E–W), `Y ∈ [−20,000, +29,000] m` (49 km N–S) at **75 m spacing** (origin `540,000 E, 720,000 N`), applies `gaussian_filter(σ=1.05)`, and stores `round(h × 10)` as `int16`.
> - **`v4/data/terrain.npy` (3,331,604 B)**: Shape **`(654, 2547)`**, `dtype = <i2` (`1,665,738` values, `0.1 m` vertical resolution), **`min = −41.7 m`, `max = 101.6 m`, `mean = 18.88 m`**. *(QA flag: −41.7 m minimum indicates coastal/lagoon or Terrarium edge artifacts that must be clamped/checked before feeding road slopes to dynamics.)*

---

## 2. Deep Dive: V3 `silver_env.py` (Gymnasium Training Interface)

Source: `/home/antigravity/silver-02-drive/04_Lagos_Simulations/v3/silver_env.py` (87 lines).

- **Architecture:** Spawns **one independent Node.js subprocess per env** (`headless.cjs` when `cameras=()`, or Playwright/Chromium `Camera` from `optics.py` when `cameras` is non-empty), communicating via JSON lines over stdin/stdout against the local FastAPI `world.py` routing/scenery server (`SILVER_URL`, default `http://127.0.0.1:3000/v3/`).
- **Action Space:** `Box([-1, -1, 0], [1, 1, 1], float32)` = `[steer, signed_throttle, brake]`.
  - Steering maps to `±0.55 rad` central angle (`+` = right). Negative throttle = reverse.
  - Default `ticks=3` at 30 Hz = **10 Hz action rate** (`0.1 s` simulated step; physics runs at **240 Hz**).
- **Observation Space (`spaces.Dict`):**
  - `imu`: `(8,)` `[fwd_speed, right_speed, fwd_accel, right_accel, yaw_rate, roll, pitch, steer]` (SI, idealized)
  - `gps`: `(3,)` `[east, north, heading]` (add `[540000, 720000]` for UTM 31N)
  - `wheels`: `(4, 5)` FL, FR, RL, RR → **`[omega rad/s, travel m, normal_load N, slip, water_depth m]`** *(note: browser log uses a DIFFERENT column order `[load, slip, travel, depth, grip]`!)*
  - `route`: `(6, 2)` `[right, forward]` waypoints at `4, 9, 16, 28, 45, 75 m` arc lookahead
  - `lidar`: `(5760, 4)` + `lidar_mask` (`MultiBinary(5760)`) — `[right, forward, height, channel]`
  - `radar`: `(256, 3)` + `radar_mask` (`MultiBinary(256)`) — `[range m, azimuth rad, range_rate m/s]`
  - `rgb1`..`rgb7`: `(round(9W/16), W, 3)` `uint8` (default `320×180`, ego hidden, equal-angle projection)
  - `valid`: `MultiBinary(len(channels))` reflecting stochastic channel dropout (`drop={'rgb1': 0.02}`) + zero-mean Gaussian `noise` applied *after* dynamics.
- **Privileged Ground Truth (kept separate from `obs`):** `env.targets['rgbN']` holds `semantic` (`uint8`, 16 classes: `0=sky, 1=terrain, 2=road, 3=marking, 4=building, 5=roadside, 6=water, 7=car, 8=danfo, 9=keke, 10=okada, 11=truck, 12=bus, 13=person, 14=signal, 15=rough surface`), `instance` (`uint8`), and `depth_cm` (`uint16`, 0=sky, cap 65,535 cm).
- **Reward & Termination (per V3 README):**
  - `reward = progress_m − 0.02 × route_error_m − 0.005 × |steer| + 20 (destination) − 20 (other termination)` — starter metric only (no VRU/TTC/signal/comfort terms).
  - Terminates on contact (`stopOnContact=True` default), route error `> maxError` (default `9 m`), or destination (`1.8 m` along × `2.5 m` across). Optional `max_steps` sets `truncated`.
- **Dependencies (`v3/requirements.txt`):** `fastapi==0.141.1`, `uvicorn==0.52.1`, `numpy==2.3.5`, `scipy==1.17.0`, `pyproj==3.8.0`, `scikit-learn==1.8.0`, `gymnasium==1.2.3`, `Pillow==13.0.0`, `playwright==1.62.0`, `reportlab==4.4.9`, plus Node.js 22/24.

---

## 3. Recorded Test Results & Metrics Across V1–V3

### 3.1 Evidence V1 (`evidence_v1/extracted/Silver-02-full-screens-and-test-logs/`)
- **Live presets (`live-presets.log`, 14 routes):** All 14 districts booted with `0` ego contacts reported (e.g., Victoria Island Akin Adesola `17.51 km/h, 94.08 m, 541 active / 28 nearby`; Ikeja `18.9 km/h, 541 / 20`; Third Mainland Bridge `32.14 km/h, 230 / 11`; Training grid `27.02 km/h, 0 / 0`).
- **Controller checks (`controller-checks.log` == `v1/results/checks.txt`):** 6 rows, `0` collisions (`Training grid` hit `223.6 km/h`? — actually column 4 is distance/speed? Line: `Training grid Empty Clear Asphalt 223.6 2617.6 0 0 True`; README states preset columns are `final km/h, distance, active bg, nearby, contact ticks` — **wait: `223.6` and `280.0` in column 4 look like `seconds` or mislabeled units vs `15.0`!** Flagged below).
- **Documented V1 failures (`Read-me-first.txt`):**
  1. Browser **Brake** button switched to `Release`, but `0 km/h` was **not verified before timeout** (headless engine check did stop `<0.1 km/h`).
  2. **Top camera** button left view stuck on **Orbit** (`09-top-attempt-still-orbit.png`).
  3. **In-app C1–C7 snapshot gallery froze/hung the browser** during testing.
- **Visual inspection (`Silver-02-7-sensor-cameras.jpg`):** Confirms stylized low-poly Three.js world (rain streaks, palm trees, boxy buildings), **no ego vehicle mesh/glass/solar occlusion**, and **flat Z-overlapping road aprons at intersections** in `C3`/`C4`/`C5`/`C6`/`C7`.

### 3.2 V2 & V3 Dynamics, Sensors, Neural Demo & Vision Baseline
- **36 km/h simulated stopping distances (`v2/results/validation.txt` == `v3/results/checks.txt`):**
  - Dry asphalt: **`7.11 m`** | Rain: **`7.71 m`** | Storm + 170 mm water: **`14.11 m`** | Mud: **`15.42 m`** *(note: uncalibrated model response, not safety guidance!)*.
- **Sensor geometry check:** Danfo placed 20 m ahead → Radar measured **`18.84 m`** vs. `18.78 m` expected (rate **`−5.96 m/s`** vs. `−6 m/s`); closest LiDAR return **`17.53 m`** vs. `17.55 m` expected; building occlusion blocked radar.
- **Empty-road regression (no graphics, no side traffic):**
  - Apapa → Yaba (`8.59 km`, `846.6 s`): peak error **`1.37 m`**, 0 contacts, completed.
  - Ikorodu → Lekki Phase 1 (`45.33 km`, `4,432.5 s`): peak error **`1.52 m`**, 0 contacts, completed.
  - Victoria Island → Ikeja (`25.00 km`, `2,445.3 s`): peak error **`1.35 m`**, 0 contacts, completed.
  - Badagry → Epe (`149.88 km`, `14,571.3 s`): peak error **`1.36 m`**, 0 contacts, completed.
  - Short Heavy-traffic VI→Ikeja run (120 s, `714.2 m`, 17 events): peak error `1.23 m`, `0` contacts.
- **V2/V3 demo MLP (`web/policy.json` & `v2/results/training.json`):** `91,000` train rows (7 route pairs) / `14,000` test rows (2 route pairs), **hit 110-iteration cap before solver convergence**; imitation MAE = **`0.178°`** steering (vs. `5.043°` constant baseline) and **`0.0976 m/s²`** acceleration.
- **V3 `vision.json` (14-tree RGB+chroma+row road classifier):** Trained on `60` synthetic frames, tested on `12` frames (Ajah + Ikeja): **`IoU = 97.32%`**, **`precision = 99.51%`**, **`recall = 97.78%`** (`TP=272,998`, `FP=1,335`, `FN=6,189`, `TN=410,678`). *Same renderer/materials — zero transfer claim to real Lagos roads.*
- **V3 `rig.txt`:** Checked `3` frames (`0, 3, 6`), `7` RGB/class/range/instance pairs per frame, `34 + 35 + 36 = 105` projected actor boxes.
- **V3 `training.txt` (`test_training.py`):** **ALL PASSED** — Gymnasium `check_env`, deterministic reset (`6.616 m/s` at 3.5 s both runs), 10-tick lag (`5.991 m/s`), fitted physics override (`6.549 m/s`), all 5 weather modes (`Clear 4,540`, `Rain 4,522`, `Storm 4,211`, `Night 4,539`, `Harmattan 4,482` LiDAR pts; `11` radar returns each), 2 parallel `SyncVectorEnv` workers, GPS loss & truncation.

### 3.3 V3 Heavy-Traffic Stress & Endurance (`stress.json`, `endurance.json`)
- **Stress tests (`12/12` Neural demo runs ENDED IN CONTACT within `5.13–25.73 s`!):**
  - **6 of 12 runs** (`Yaba`, `Surulere`, `Epe`, `Lekki Phase 1`, `Ajah`, `Lagos Island`) **ALL collided with `walker-95` at `t = 25.67–25.73 s` (`station = 93.47–94.24 m`)**, proving a deterministic crossing-pedestrian blind spot in the demo policy + repeating hazard placement.
  - Other 6 runs (`VI`, `Ikeja`, `Badagry`, `Oshodi`, `Apapa`, `Ikorodu`) collided with background vehicles (`B361602`, `B37738`, `B273583`, `B33577`, `B44200`, `B111786`) within `5.13–17.87 s`.
- **Endurance tests (5 × 600 s with `stopOnContact=False`):** Simulator stayed alive across **122 total contact episodes**:
  - VI→Badagry Clear: `1,824.5 m`, `8` streams, **`33` hits**
  - Yaba→Ikorodu Rain: `1,942.6 m`, `8` streams, **`33` hits**
  - Ikeja→Badagry Storm: `1,943.0 m`, `8` streams, **`25` hits**, `peakWater = 0.203 m`
  - Badagry→Ikorodu Night: `1,934.4 m`, `8` streams, **`19` hits**
  - Surulere→Badagry Harmattan: **`445.1 m` only**, `2` streams, **`12` hits**, **ended stuck on `"contact": "facade"`!**

---

## 4. Concrete Code Bugs, Physics Mismatches & Improvement Backlog

1. **[HIGH — Physics Bug] `v3/dynamics.js:43` applies `9,900 W` / `328 N·m` PER REAR WHEEL (DOUBLE power/torque!):**
   ```js
   let motor=x<0?gas*min(f.torque,9900/max(6,abs(w.omega))):0
   ```
   Because this runs inside the loop over all 4 wheels and triggers for BOTH `x < 0` rear wheels, total rear-axle capability is **`656 N·m` / `19.8 kW`**, **2.475× A01 continuous (8 kW) and 1.65× peak (12 kW / 517 N·m net wheel torque)**!
   - *Fix:* Split motor power/torque by 2 (or add a differential/open-diff torque divider) and cap continuous vs. 30 s peak thermal budget to `8 / 12 kW` (`517 N·m` axle peak).
2. **[HIGH — Physics Bug] No reverse speed limit in `v3/dynamics.js:44`:** `if(abs(u)>12.5&&sign(motor)===sign(u))motor=0` lets the car **reverse at 45 km/h** instead of A01's `8 km/h` (`2.22 m/s`) reverse limit.
3. **[MEDIUM — Physics Mismatch vs. A01]:**
   - `dynamics.js:14` (and `19`): static load is **50/50** (`mass*g/4`) vs. A01 Option A **48.8% F / 51.2% R**.
   - `dynamics.js:7`: uses unloaded **`radius = 0.285 m`** vs. A01 loaded **`0.275 m`** (`DISC-04`).
   - `dynamics.js:29`: bump stops asymmetric **`−72 / +64 mm`** vs. A01 `±60 mm`.
   - `vehicle.json`: `brakeFront: 462, brakeRear: 352` (**56.8% F**) vs. A01 **69.5% F**; `spring: 17,400 N/m` vs. A01 `18,570/19,660 N/m`.
   - `dynamics.js:63`: fixed `650 W` aux, zero regen, zero battery voltage sag/SoC/thermal derating, zero solar.
4. **[MEDIUM — Data/Safety Bug] `v3/silver_env.py`:**
   - Action space allows simultaneous `throttle = 1.0` AND `brake = 1.0` with no A01 brake-override assertion in Python.
   - Only validates `weather`; invalid `traffic`/`surface`/`cap` values pass silently until Node fails.
   - `wheels` column order differs between `SilverEnv` (`[omega, travel, load, slip, water]`) and browser JSON log (`[load, slip, travel, depth, grip]`) — high risk of silent indexing bugs in downstream scripts!
   - `world.py` binds to `0.0.0.0:3000` with no auth by default (`127.0.0.1` recommended for local training).
5. **[MEDIUM — Sim2Real Camera Gap]:** V3 hides the ego vehicle during `C1–C7` captures, ignores canopy tint/glare, ignores the **12/153 C7 solar-panel occlusion hits** from B01, ignores lens distortion (equidistant fisheye for C2/C7 vs. equal-angle cubemap), and renders low-poly stylized geometry with Z-overlapping road aprons.
6. **[LOW — V4 Integration & Artifacts]:** `v4/terrain.npy` has **`min = −41.7 m`** (check/clamp coastal tiles and wire slope grade into `dynamics.js` + `world.py`), and `v4/` needs merging cleanly on top of V3 rather than standing alone.
7. **[LOW — V1 Log Label Anomaly]:** `v1/results/checks.txt` values `223.6` (Training grid) and `280.0` (Victoria Island) appear in the `final km/h` column documented in V1 README — likely `seconds` or swapped column formatting (`15.0` on other 4 rows = ~15 km/h or seconds).
8. **[MEDIUM — Endurance Stuck-on-Facade]:** `endurance.json` Surulere–Badagry Harmattan stalled on `"facade"` at `445.1 m` with no recovery logic, burning the rest of the 600 s window.

---

## 5. Primary Sources Cited
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/root_guides/{Silver-02-Lagos-Instructions.pdf,Silver-02-V2-Field-Guide.pdf,START HERE - Silver 02 V3 Training Guide.pdf}`
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/v1/{README.md,Start-Lagos.py,results/checks.txt}`
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/v2/{README.md,dynamics.js,results/validation.txt,results/training.json}`
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/v3/{README.md,silver_env.py,test_training.py,dynamics.js,world.py,import_graph.py,requirements.txt,web/vehicle.json,web/policy.json,web/perception.json,results/checks.txt,results/training.txt,results/stress.json,results/endurance.json,results/vision.json,results/rig.txt}`
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/v4/{terrain.py,data/terrain.npy}`
- `/home/antigravity/silver-02-drive/04_Lagos_Simulations/evidence_v1/{Silver-02-7-sensor-cameras.jpg,extracted/Silver-02-full-screens-and-test-logs/{Read-me-first.txt,controller-checks.log,live-presets.log,marks.json,test-log.json,camera-export/observations.jsonl}}`
