# Silver 02 — CARLA GPU Simulator Client

Python client (`run_silver02_carla.py`) connecting the **Silver 02 (A01)** sensor rig and safety supervisor stack to a GPU-accelerated **CARLA** server.

## Features

- **4 Lagos Weather Presets**:
  - `sunny` — clear equatorial daylight, dry asphalt (`mu = 0.80`)
  - `heavy_rain` — dense clouds, 90% precipitation, puddles, wet spray (`mu = 0.35`)
  - `harmattan` — Saharan dust haze, reduced contrast (`fog_density = 55%`)
  - `night_glare` — night driving with wet asphalt headlight glare (`mu = 0.60`)
- **Mixed Lagos Traffic Manager**: Spawns deterministic mix of passenger cars (60%), motorcycles/okadas (25%), and vans/danfo stand-ins (15%), plus AI pedestrian walkers with 25% crossing probability.
- **Exact E11 C1–C7 Camera Rig**: Reads `configs/cameras_e11.yaml`, applies the E13 rear-axle bridge, converts right-handed ROS → left-handed CARLA (`y` negated, `yaw` negated, `pitch_down` negated), and shifts by `-0.845 m` from rear-axle `base_link` to CARLA's vehicle bbox center.
- **5 D10 Radar Sensors**: Optional `sensor.other.radar` suite feeding minimum forward obstacle range into the independent obstacle channel.
- **Safety Monitor & Black-Box Integration**: Evaluates `silver02.safety.monitor.IndependentSafetyMonitor` every tick, records frames in `silver02.logging.recorder.BlackBoxRecorder`, triggers a pre-fault JSON snapshot on veto, and applies emergency braking.

## Usage

### Dry-Run (No GPU / No CARLA Installed)

```bash
python3 sim_external/carla/run_silver02_carla.py --dry-run --weather heavy_rain
```

### Live CARLA Server (0.9.15 / 0.9.16)

1. Start the CARLA server on a GPU machine (headless or windowed):

```bash
./CarlaUE4.sh -RenderOffScreen -nosound -quality-level=Epic
```

2. Run the Silver 02 client:

```bash
python3 sim_external/carla/run_silver02_carla.py \
  --host 127.0.0.1 --port 2000 --tm-port 8000 \
  --weather harmattan --vehicles 30 --walkers 20 \
  --duration-s 60 --sync --out-dir sim_external/carla/logs
```

## Notes

- **Fisheye Cameras (C2, C7)**: CARLA's pinhole `sensor.camera.rgb` cannot render ≥ 180° FOV directly, so `C2_nose` and `C7_rear` (`190°` E11 HFOV) are clamped to `165.0°` in CARLA while retaining the true `190°` metadata in `CarlaSensorPose`. For native fisheye synthesis, use the Gazebo `wideanglecamera` sensors in `sim_external/gazebo/silver02_lagos.sdf` or a custom Unreal cube-map shader.
- **Syntax Check**: `python3 -m py_compile sim_external/carla/run_silver02_carla.py`
