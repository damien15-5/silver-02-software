#!/usr/bin/env python3
"""Silver 02 (A01) — External CARLA GPU Simulator Client.

Configures Lagos weather presets (`sunny`, `heavy_rain`, `harmattan`, `night_glare`),
spawns mixed traffic (passenger cars, motorcycles/okadas, vans/danfos, walkers) via
CARLA Traffic Manager, attaches the E11 C1-C7 camera rig (plus optional D10 radars)
at exact E13 rear-axle coordinates, and feeds live observations into:
  - `silver02.safety.monitor.IndependentSafetyMonitor`
  - `silver02.logging.recorder.BlackBoxRecorder`

Safe to syntax-check (`python3 -m py_compile`) and execute with `--dry-run` even
when the `carla` Python package and GPU server are not installed.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import carla  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover - expected on CPU-only dev machines
    carla = None  # type: ignore[assignment]

try:
    import yaml  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover - fallback dictionary below handles minimal Python
    yaml = None  # type: ignore[assignment]

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from silver02.logging.recorder import BlackBoxRecorder
from silver02.safety.monitor import (
    IndependentSafetyMonitor,
    MonitorCheckInput,
    SafetyMonitorConfig,
)

# --- Silver 02 A01 Physical Constants (single source of truth: vehicle_a01.yaml) ---
VEHICLE_LENGTH_M = 2.50
VEHICLE_WIDTH_M = 1.50
VEHICLE_HEIGHT_M = 1.65
WHEELBASE_M = 1.690
TRACK_M = 1.300
REAR_AXLE_X_MM = 2095.0
FRONT_BUMPER_X_M = 2.095  # ahead of rear-axle `base_link`
BODY_CENTER_FROM_REAR_AXLE_M = 0.845  # (2.50/2 - 0.405 rear overhang)
CARLA_PINHOLE_MAX_FOV_DEG = 165.0  # CARLA pinhole RGB sensor cannot render >= 180 deg fisheye
DEFAULT_CAMERAS_YAML = REPO_ROOT / "configs" / "cameras_e11.yaml"

# Fallback E11 register if PyYAML is unavailable in a minimal Python environment
EMBEDDED_CAMERAS_E11: Dict[str, Dict[str, Any]] = {
    "C1_forward": {"x_mm": 640, "y_mm": 0, "z_mm": 1440, "yaw_deg": 0, "pitch_down_deg": 2, "hfov_deg": 110, "vfov_deg": 60, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": False},
    "C2_nose": {"x_mm": 20, "y_mm": 0, "z_mm": 560, "yaw_deg": 0, "pitch_down_deg": 20, "hfov_deg": 190, "vfov_deg": 90, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": False},
    "C3_left_forward": {"x_mm": 670, "y_mm": -700, "z_mm": 1000, "yaw_deg": 70, "pitch_down_deg": 12, "hfov_deg": 130, "vfov_deg": 90, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": False},
    "C4_right_forward": {"x_mm": 670, "y_mm": 700, "z_mm": 1000, "yaw_deg": -70, "pitch_down_deg": 12, "hfov_deg": 130, "vfov_deg": 90, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": False},
    "C5_left_rear": {"x_mm": 2220, "y_mm": -650, "z_mm": 960, "yaw_deg": 129, "pitch_down_deg": 13, "hfov_deg": 120, "vfov_deg": 80, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": True},
    "C6_right_rear": {"x_mm": 2220, "y_mm": 650, "z_mm": 960, "yaw_deg": -129, "pitch_down_deg": 13, "hfov_deg": 120, "vfov_deg": 80, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": True},
    "C7_rear": {"x_mm": 2480, "y_mm": 0, "z_mm": 1000, "yaw_deg": 180, "pitch_down_deg": 15, "hfov_deg": 190, "vfov_deg": 90, "res_w": 1920, "res_h": 1080, "fps": 30, "door_occlusion_risk": False},
}

EMBEDDED_RADARS_D10: Dict[str, Dict[str, Any]] = {
    "R_front_center": {"x_mm": 50, "y_mm": 0, "z_mm": 450, "yaw_deg": 0.0, "role": "forward_radar"},
    "R_front_left": {"x_mm": 100, "y_mm": -420, "z_mm": 500, "yaw_deg": 45.0, "role": "corner_radar"},
    "R_front_right": {"x_mm": 100, "y_mm": 420, "z_mm": 500, "yaw_deg": -45.0, "role": "corner_radar"},
    "R_rear_left": {"x_mm": 2400, "y_mm": -420, "z_mm": 500, "yaw_deg": 135.0, "role": "corner_radar"},
    "R_rear_right": {"x_mm": 2400, "y_mm": 420, "z_mm": 500, "yaw_deg": -135.0, "role": "corner_radar"},
}


@dataclass(frozen=True)
class WeatherPreset:
    """Lagos environmental parameters mapped to CARLA WeatherParameters."""

    name: str
    cloudiness: float
    precipitation: float
    precipitation_deposits: float
    wind_intensity: float
    sun_azimuth_angle: float
    sun_altitude_angle: float
    fog_density: float
    fog_distance: float
    wetness: float
    road_friction_mu: float
    visibility_note: str

    def to_carla_weather(self) -> Any:
        if carla is None:
            raise RuntimeError("CARLA package is not installed in this environment.")
        return carla.WeatherParameters(
            cloudiness=self.cloudiness,
            precipitation=self.precipitation,
            precipitation_deposits=self.precipitation_deposits,
            wind_intensity=self.wind_intensity,
            sun_azimuth_angle=self.sun_azimuth_angle,
            sun_altitude_angle=self.sun_altitude_angle,
            fog_density=self.fog_density,
            fog_distance=self.fog_distance,
            wetness=self.wetness,
        )


WEATHER_PRESETS: Dict[str, WeatherPreset] = {
    "sunny": WeatherPreset(
        name="sunny",
        cloudiness=12.0,
        precipitation=0.0,
        precipitation_deposits=0.0,
        wind_intensity=20.0,
        sun_azimuth_angle=160.0,
        sun_altitude_angle=68.0,
        fog_density=2.0,
        fog_distance=120.0,
        wetness=0.0,
        road_friction_mu=0.80,
        visibility_note="Clear equatorial Lagos daylight, dry asphalt",
    ),
    "heavy_rain": WeatherPreset(
        name="heavy_rain",
        cloudiness=95.0,
        precipitation=90.0,
        precipitation_deposits=85.0,
        wind_intensity=65.0,
        sun_azimuth_angle=190.0,
        sun_altitude_angle=35.0,
        fog_density=28.0,
        fog_distance=30.0,
        wetness=95.0,
        road_friction_mu=0.35,
        visibility_note="Lagos monsoon downpour, standing water & spray occlusion",
    ),
    "harmattan": WeatherPreset(
        name="harmattan",
        cloudiness=40.0,
        precipitation=0.0,
        precipitation_deposits=0.0,
        wind_intensity=45.0,
        sun_azimuth_angle=115.0,
        sun_altitude_angle=32.0,
        fog_density=55.0,
        fog_distance=24.0,
        wetness=0.0,
        road_friction_mu=0.72,
        visibility_note="Dry Saharan dust haze reducing camera contrast",
    ),
    "night_glare": WeatherPreset(
        name="night_glare",
        cloudiness=25.0,
        precipitation=0.0,
        precipitation_deposits=30.0,
        wind_intensity=15.0,
        sun_azimuth_angle=265.0,
        sun_altitude_angle=-12.0,
        fog_density=10.0,
        fog_distance=60.0,
        wetness=40.0,
        road_friction_mu=0.60,
        visibility_note="Night urban driving with damp asphalt headlight glare",
    ),
}


@dataclass(frozen=True)
class CarlaSensorPose:
    """Sensor mounting pose in CARLA vehicle-local left-handed coordinates."""

    name: str
    x_m: float
    y_m: float
    z_m: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    hfov_deg_e11: float
    hfov_deg_carla: float
    res_w: int
    res_h: int
    fps: int
    door_occlusion_risk: bool


def d02_to_ros_rear_axle_m(
    x_mm: float,
    y_mm: float,
    z_mm: float,
    rear_axle_x_mm: float = REAR_AXLE_X_MM,
) -> Tuple[float, float, float]:
    """E13 bridge: D02 (X aft, Y right, Z up, mm) -> ROS rear-axle frame (x fwd, y left, z up, m)."""
    return (
        (rear_axle_x_mm - x_mm) / 1000.0,
        -y_mm / 1000.0,
        z_mm / 1000.0,
    )


def d02_to_carla_pose(
    cam_name: str,
    spec: Dict[str, Any],
    rear_axle_x_mm: float = REAR_AXLE_X_MM,
    origin_shift_to_bbox_center: bool = True,
) -> CarlaSensorPose:
    """Convert an E11 camera entry into CARLA left-handed vehicle-local coordinates.

    Convention mapping:
      - ROS frame:   x forward, y LEFT,  z up; +yaw = LEFT,  +pitch = DOWN
      - CARLA frame: x forward, y RIGHT, z up; +yaw = RIGHT, +pitch = UP
    CARLA ego vehicle actors typically place their origin at the longitudinal bbox center
    rather than the rear axle, so `origin_shift_to_bbox_center=True` subtracts +0.845 m.
    """
    ros_x, ros_y, ros_z = d02_to_ros_rear_axle_m(
        float(spec["x_mm"]), float(spec["y_mm"]), float(spec["z_mm"]), rear_axle_x_mm
    )
    carla_x = ros_x - (BODY_CENTER_FROM_REAR_AXLE_M if origin_shift_to_bbox_center else 0.0)
    carla_y = -ros_y  # +left -> -right
    carla_z = ros_z
    carla_yaw = -float(spec.get("yaw_deg", 0.0))  # E11 +left -> CARLA +right
    carla_pitch = -float(spec.get("pitch_down_deg", 0.0))  # E11 +down -> CARLA +up

    hfov_e11 = float(spec.get("hfov_deg", 110.0))
    hfov_carla = min(hfov_e11, CARLA_PINHOLE_MAX_FOV_DEG)

    return CarlaSensorPose(
        name=cam_name,
        x_m=round(carla_x, 3),
        y_m=round(carla_y, 3),
        z_m=round(carla_z, 3),
        roll_deg=0.0,
        pitch_deg=round(carla_pitch, 2),
        yaw_deg=round(carla_yaw, 2),
        hfov_deg_e11=hfov_e11,
        hfov_deg_carla=hfov_carla,
        res_w=int(spec.get("res_w", 1920)),
        res_h=int(spec.get("res_h", 1080)),
        fps=int(spec.get("fps", 30)),
        door_occlusion_risk=bool(spec.get("door_occlusion_risk", False)),
    )


def load_e11_register(
    cameras_yaml: Path = DEFAULT_CAMERAS_YAML,
) -> Tuple[float, Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Load camera and radar coordinates from `configs/cameras_e11.yaml`."""
    if yaml is not None and cameras_yaml.is_file():
        with cameras_yaml.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        rax = float(data["coordinate_bridge"]["rear_axle_x_mm"])
        cameras = dict(data["cameras"])
        radars = dict(data.get("radars", EMBEDDED_RADARS_D10))
        return rax, cameras, radars
    return REAR_AXLE_X_MM, dict(EMBEDDED_CAMERAS_E11), dict(EMBEDDED_RADARS_D10)


class SensorHealthTracker:
    """Thread-safe tracker for C1-C7 frame timestamps and radar obstacle clearance."""

    def __init__(self, camera_names: List[str], stale_threshold_s: float = 0.20) -> None:
        self._lock = threading.Lock()
        self._last_cam_ts: Dict[str, float] = {name: time.monotonic() for name in camera_names}
        self._min_radar_range_m: float = math.inf
        self.stale_threshold_s = stale_threshold_s

    def mark_camera_frame(self, cam_name: str, now_s: Optional[float] = None) -> None:
        with self._lock:
            self._last_cam_ts[cam_name] = time.monotonic() if now_s is None else now_s

    def update_radar_min_range(self, range_m: float) -> None:
        with self._lock:
            self._min_radar_range_m = min(self._min_radar_range_m, range_m)

    def reset_radar_cycle(self) -> float:
        with self._lock:
            val = self._min_radar_range_m
            self._min_radar_range_m = math.inf
            return val

    def all_cameras_healthy(self, now_s: Optional[float] = None) -> bool:
        t = time.monotonic() if now_s is None else now_s
        with self._lock:
            return all((t - ts) <= self.stale_threshold_s for ts in self._last_cam_ts.values())


def pick_ego_blueprint(bp_lib: Any) -> Any:
    """Select closest compact EV blueprint available in CARLA to stand in for Silver 02."""
    preferred = [
        "vehicle.micro.microlino",
        "vehicle.citroen.c3",
        "vehicle.nissan.micra",
        "vehicle.bmw.isetta",
    ]
    for bp_id in preferred:
        matches = bp_lib.filter(bp_id)
        if matches:
            return matches[0]
    vehicles = bp_lib.filter("vehicle.*")
    if not vehicles:
        raise RuntimeError("No vehicle blueprints available in CARLA world.")
    return vehicles[0]


def spawn_e11_cameras(
    world: Any,
    ego_actor: Any,
    cam_poses: List[CarlaSensorPose],
    health: SensorHealthTracker,
) -> List[Any]:
    """Spawn all 7 E11 RGB cameras attached to the ego vehicle."""
    bp_lib = world.get_blueprint_library()
    spawned: List[Any] = []
    for pose in cam_poses:
        bp = bp_lib.find("sensor.camera.rgb")
        bp.set_attribute("image_size_x", str(pose.res_w))
        bp.set_attribute("image_size_y", str(pose.res_h))
        bp.set_attribute("fov", str(pose.hfov_deg_carla))
        bp.set_attribute("sensor_tick", f"{1.0 / pose.fps:.4f}")
        bp.set_attribute("role_name", pose.name)

        tf = carla.Transform(
            carla.Location(x=pose.x_m, y=pose.y_m, z=pose.z_m),
            carla.Rotation(pitch=pose.pitch_deg, yaw=pose.yaw_deg, roll=pose.roll_deg),
        )
        cam = world.spawn_actor(bp, tf, attach_to=ego_actor)
        cam.listen(lambda _img, n=pose.name: health.mark_camera_frame(n))
        spawned.append(cam)
    return spawned


def spawn_d10_radars(
    world: Any,
    ego_actor: Any,
    radars: Dict[str, Dict[str, Any]],
    rear_axle_x_mm: float,
    health: SensorHealthTracker,
) -> List[Any]:
    """Spawn the 5 D10 mmWave radar sensors for the independent obstacle channel."""
    bp_lib = world.get_blueprint_library()
    spawned: List[Any] = []
    default_yaw = {
        "R_front_center": 0.0,
        "R_front_left": 45.0,
        "R_front_right": -45.0,
        "R_rear_left": 135.0,
        "R_rear_right": -135.0,
    }
    for name, spec in radars.items():
        ros_x, ros_y, ros_z = d02_to_ros_rear_axle_m(
            float(spec["x_mm"]), float(spec["y_mm"]), float(spec["z_mm"]), rear_axle_x_mm
        )
        bp = bp_lib.find("sensor.other.radar")
        bp.set_attribute("horizontal_fov", "60.0" if spec.get("role") == "forward_radar" else "90.0")
        bp.set_attribute("vertical_fov", "12.0")
        bp.set_attribute("range", "60.0" if spec.get("role") == "forward_radar" else "35.0")
        bp.set_attribute("sensor_tick", "0.05")  # 20 Hz

        tf = carla.Transform(
            carla.Location(x=ros_x - BODY_CENTER_FROM_REAR_AXLE_M, y=-ros_y, z=ros_z),
            carla.Rotation(pitch=0.0, yaw=-default_yaw.get(name, 0.0), roll=0.0),
        )
        radar = world.spawn_actor(bp, tf, attach_to=ego_actor)

        def _on_radar(data: Any, rname: str = name) -> None:
            for det in data:
                if abs(det.azimuth) < math.radians(25.0) and det.depth > 0.5:
                    if "front" in rname:
                        health.update_radar_min_range(float(det.depth))

        radar.listen(_on_radar)
        spawned.append(radar)
    return spawned


def configure_traffic_manager(
    client: Any,
    world: Any,
    tm_port: int,
    num_vehicles: int,
    num_walkers: int,
    seed: int,
    sync: bool,
) -> Tuple[Any, List[Any], List[Any]]:
    """Configure CARLA Traffic Manager with Lagos mixed traffic (cars, motorcycles, vans, walkers)."""
    rng = random.Random(seed)
    tm = client.get_trafficmanager(tm_port)
    tm.set_random_device_seed(seed)
    tm.set_synchronous_mode(sync)
    tm.set_global_distance_to_leading_vehicle(2.5)
    tm.global_percentage_speed_difference(10.0)

    bp_lib = world.get_blueprint_library()
    all_v_bps = bp_lib.filter("vehicle.*")
    cars = [bp for bp in all_v_bps if int(bp.get_attribute("number_of_wheels")) == 4]
    motos = [bp for bp in all_v_bps if int(bp.get_attribute("number_of_wheels")) == 2]
    vans = [bp for bp in cars if any(k in bp.id.lower() for k in ("van", "bus", "carlacola", "sprinter", "ambulance"))]
    spawn_points = world.get_map().get_spawn_points()
    rng.shuffle(spawn_points)

    vehicles: List[Any] = []
    batch = []
    for sp in spawn_points[:num_vehicles]:
        roll = rng.random()
        if roll < 0.25 and motos:
            bp = rng.choice(motos)  # Lagos okada stand-in
        elif roll < 0.40 and vans:
            bp = rng.choice(vans)  # Lagos danfo minibus stand-in
        else:
            bp = rng.choice(cars) if cars else rng.choice(all_v_bps)
        if bp.has_attribute("role_name"):
            bp.set_attribute("role_name", "lagos_traffic")
        cmd = carla.command.SpawnActor(bp, sp).then(
            carla.command.SetAutopilot(carla.command.FutureActor, True, tm_port)
        )
        batch.append(cmd)

    for res in client.apply_batch_sync(batch, sync):
        if not res.error:
            actor = world.get_actor(res.actor_id)
            if actor is not None:
                vehicles.append(actor)

    # Spawn AI walkers (pedestrians)
    walkers: List[Any] = []
    walker_controllers: List[Any] = []
    walker_bps = bp_lib.filter("walker.pedestrian.*")
    world.set_pedestrians_cross_factor(0.25)
    walker_spawns = []
    for _ in range(num_walkers):
        loc = world.get_random_location_from_navigation()
        if loc is not None:
            walker_spawns.append(carla.Transform(location=loc))

    w_batch = [carla.command.SpawnActor(rng.choice(walker_bps), tf) for tf in walker_spawns]
    w_results = [r for r in client.apply_batch_sync(w_batch, sync) if not r.error]
    ctrl_bp = bp_lib.find("controller.ai.walker")
    c_batch = [carla.command.SpawnActor(ctrl_bp, carla.Transform(), r.actor_id) for r in w_results]
    c_results = [r for r in client.apply_batch_sync(c_batch, sync) if not r.error]

    for r in w_results:
        act = world.get_actor(r.actor_id)
        if act is not None:
            walkers.append(act)
    for r in c_results:
        ctrl = world.get_actor(r.actor_id)
        if ctrl is not None:
            walker_controllers.append(ctrl)
            ctrl.start()
            dest = world.get_random_location_from_navigation()
            if dest is not None:
                ctrl.go_to_location(dest)
            ctrl.set_max_speed(1.2 + rng.random() * 0.6)

    return tm, vehicles, walkers + walker_controllers


def run_dry_run(
    weather: WeatherPreset,
    cam_poses: List[CarlaSensorPose],
    radars: Dict[str, Dict[str, Any]],
    out_dir: Path,
) -> int:
    """Validate coordinate math, weather config, IndependentSafetyMonitor, and BlackBoxRecorder without CARLA."""
    print(f"[DRY-RUN] CARLA installed: {carla is not None}")
    print(f"[DRY-RUN] Weather preset : {weather.name} (mu={weather.road_friction_mu}, fog={weather.fog_density}%) — {weather.visibility_note}")
    print(f"[DRY-RUN] Vehicle A01    : {VEHICLE_LENGTH_M} x {VEHICLE_WIDTH_M} x {VEHICLE_HEIGHT_M} m, WB={WHEELBASE_M} m, track={TRACK_M} m")
    print(f"[DRY-RUN] E11 Cameras ({len(cam_poses)}):")
    for p in cam_poses:
        clip_note = f" (clamped from {p.hfov_deg_e11:.0f}°)" if p.hfov_deg_carla < p.hfov_deg_e11 else ""
        occ = " [DOOR_OCCLUSION_RISK]" if p.door_occlusion_risk else ""
        print(
            f"  - {p.name:16s} xyz=({p.x_m:+.3f}, {p.y_m:+.3f}, {p.z_m:.3f}) m "
            f"rpy=({p.roll_deg:.1f}, {p.pitch_deg:+.1f}, {p.yaw_deg:+.1f})° "
            f"fov={p.hfov_deg_carla:.0f}°{clip_note}{occ}"
        )
    print(f"[DRY-RUN] D10 Radars ({len(radars)}): {', '.join(radars.keys())}")

    monitor = IndependentSafetyMonitor(SafetyMonitorConfig(assumed_decel_m_s2=min(1.5, weather.road_friction_mu * 4.0)))
    recorder = BlackBoxRecorder(window_s=10.0, sample_hz=10.0)

    for step in range(5):
        now_ms = step * 100.0
        corridor_m = 25.0 if step < 4 else 3.2  # inject late occlusion obstacle on final tick
        inp = MonitorCheckInput(
            now_ms=now_ms,
            planner_heartbeat_ms=now_ms - 10.0,
            plan_timestamp_ms=now_ms - 20.0,
            speed_kmh=9.0,
            requested_speed_kmh=9.0,
            requested_accel_m_s2=0.3,
            requested_steer_rad=0.0,
            requested_curvature_1_m=0.0,
            free_corridor_m=corridor_m,
            inside_geofence=True,
            doors_latched=True,
            localization_uncertainty_m=0.12,
            sensors_healthy=True,
            independent_obstacle_clear=(corridor_m > 4.0),
        )
        verdict = monitor.evaluate(inp)
        recorder.append(
            {
                "t_ms": now_ms,
                "weather": weather.name,
                "corridor_m": corridor_m,
                "veto": verdict.veto,
                "permitted_speed_kmh": verdict.permitted_speed_kmh,
                "reasons": verdict.reasons,
            }
        )
        if verdict.veto:
            snap = recorder.trigger_fault_snapshot("CARLA_DRYRUN_VETO", out_dir=out_dir)
            print(f"[DRY-RUN] Step {step}: VETO latched -> {verdict.reasons} (saved {snap['frame_count']} frames)")
        else:
            print(f"[DRY-RUN] Step {step}: OK (permitted={verdict.permitted_speed_kmh:.2f} km/h, corridor={corridor_m:.1f} m)")
    return 0


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Silver 02 CARLA Lagos Simulator Client")
    parser.add_argument("--host", default="127.0.0.1", help="CARLA server host")
    parser.add_argument("--port", type=int, default=2000, help="CARLA server port")
    parser.add_argument("--tm-port", type=int, default=8000, help="CARLA Traffic Manager port")
    parser.add_argument("--weather", choices=sorted(WEATHER_PRESETS.keys()), default="sunny")
    parser.add_argument("--vehicles", type=int, default=24, help="Mixed Lagos traffic vehicles")
    parser.add_argument("--walkers", type=int, default=16, help="AI pedestrian walkers")
    parser.add_argument("--duration-s", type=float, default=30.0, help="Simulation duration (seconds)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed")
    parser.add_argument("--sync", action="store_true", help="Run CARLA in synchronous 20 Hz mode")
    parser.add_argument("--no-radars", action="store_true", help="Skip spawning the 5 D10 radar sensors")
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "sim_external" / "carla" / "logs")
    parser.add_argument("--dry-run", action="store_true", help="Validate rig & safety monitor without CARLA server")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    weather = WEATHER_PRESETS[args.weather]
    rax_mm, cameras_cfg, radars_cfg = load_e11_register()
    cam_poses = [d02_to_carla_pose(name, spec, rear_axle_x_mm=rax_mm) for name, spec in cameras_cfg.items()]

    if args.dry_run:
        return run_dry_run(weather, cam_poses, radars_cfg, args.out_dir)

    if carla is None:
        print(
            "ERROR: Python package `carla` is not installed.\n"
            "Install the wheel matching your CARLA server version, or run with `--dry-run`.",
            file=sys.stderr,
        )
        return 2

    client = carla.Client(args.host, args.port)
    client.set_timeout(15.0)
    world = client.get_world()
    original_settings = world.get_settings()

    actors_to_destroy: List[Any] = []
    sensors_to_destroy: List[Any] = []
    tm = None

    try:
        if args.sync:
            settings = world.get_settings()
            settings.synchronous_mode = True
            settings.fixed_delta_seconds = 0.05  # 20 Hz control loop
            world.apply_settings(settings)

        world.set_weather(weather.to_carla_weather())
        bp_lib = world.get_blueprint_library()
        ego_bp = pick_ego_blueprint(bp_lib)
        if ego_bp.has_attribute("role_name"):
            ego_bp.set_attribute("role_name", "silver02_ego")

        spawn_points = world.get_map().get_spawn_points()
        if not spawn_points:
            raise RuntimeError("Loaded CARLA map has no spawn points.")
        ego = world.spawn_actor(ego_bp, spawn_points[0])
        actors_to_destroy.append(ego)

        health = SensorHealthTracker([p.name for p in cam_poses], stale_threshold_s=0.25)
        sensors_to_destroy.extend(spawn_e11_cameras(world, ego, cam_poses, health))
        if not args.no_radars:
            sensors_to_destroy.extend(spawn_d10_radars(world, ego, radars_cfg, rax_mm, health))

        tm, traffic_vehicles, walkers = configure_traffic_manager(
            client, world, args.tm_port, args.vehicles, args.walkers, args.seed, args.sync
        )
        actors_to_destroy.extend(traffic_vehicles)
        actors_to_destroy.extend(walkers)

        ego.set_autopilot(True, args.tm_port)
        tm.vehicle_percentage_speed_difference(ego, 65.0)  # conservative <=10 km/h-style trial cap

        monitor = IndependentSafetyMonitor(
            SafetyMonitorConfig(
                trial_max_speed_kmh=10.0,
                assumed_decel_m_s2=min(1.5, weather.road_friction_mu * 4.0),
            )
        )
        recorder = BlackBoxRecorder(window_s=30.0, sample_hz=20.0)

        t0 = time.monotonic()
        step = 0
        while (time.monotonic() - t0) < args.duration_s:
            if args.sync:
                world.tick()
            else:
                world.wait_for_tick()

            now_ms = (time.monotonic() - t0) * 1000.0
            vel = ego.get_velocity()
            speed_kmh = math.sqrt(vel.x**2 + vel.y**2 + vel.z**2) * 3.6
            radar_min_m = health.reset_radar_cycle()
            corridor_m = min(radar_min_m, 40.0)
            cams_ok = health.all_cameras_healthy()

            inp = MonitorCheckInput(
                now_ms=now_ms,
                planner_heartbeat_ms=now_ms - 10.0,
                plan_timestamp_ms=now_ms - 15.0,
                speed_kmh=speed_kmh,
                requested_speed_kmh=min(speed_kmh, 10.0),
                requested_accel_m_s2=0.0,
                requested_steer_rad=0.0,
                requested_curvature_1_m=0.0,
                free_corridor_m=corridor_m,
                inside_geofence=True,
                doors_latched=True,
                localization_uncertainty_m=0.12,
                sensors_healthy=cams_ok,
                independent_obstacle_clear=(corridor_m > 4.0),
            )
            verdict = monitor.evaluate(inp)
            recorder.append(
                {
                    "step": step,
                    "t_ms": round(now_ms, 1),
                    "weather": weather.name,
                    "speed_kmh": round(speed_kmh, 2),
                    "corridor_m": round(corridor_m, 2),
                    "cams_healthy": cams_ok,
                    "veto": verdict.veto,
                    "permitted_speed_kmh": verdict.permitted_speed_kmh,
                    "reasons": verdict.reasons,
                }
            )
            if verdict.veto:
                ego.set_autopilot(False, args.tm_port)
                ego.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0, hand_brake=True))
                if len(recorder.snapshots) == 0:
                    recorder.trigger_fault_snapshot("CARLA_MONITOR_VETO", out_dir=args.out_dir)
                print(f"[CARLA] VETO at t={now_ms:.0f} ms -> {verdict.reasons}")
                break
            step += 1

        print(f"[CARLA] Finished {step} ticks under weather='{weather.name}' ({len(recorder.snapshots)} fault snapshots).")
        return 0
    finally:
        for s in sensors_to_destroy:
            try:
                s.stop()
                s.destroy()
            except Exception:
                pass
        for a in actors_to_destroy:
            try:
                a.destroy()
            except Exception:
                pass
        if tm is not None and args.sync:
            try:
                tm.set_synchronous_mode(False)
            except Exception:
                pass
        try:
            world.apply_settings(original_settings)
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
