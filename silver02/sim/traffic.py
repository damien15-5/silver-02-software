"""Lagos mixed-traffic simulator with occlusion, degraded sensors, and RT-DETR/YOLOPv2/ByteTrack GT export.

Models typical Lagos road users (`car`, `okada`, `danfo_bus`, `keke`, `pedestrian`,
and static `parked_van` occlusion obstacles), traffic signal phases, weaving,
danfo kerb-stop dwell, jaywalking emergence from behind parked vans, line-of-sight
occlusion, weather-degraded camera/radar detections, and 2D/3D ground-truth export
for future Kaggle perception fine-tuning.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from silver02.perception.tracker_adapter import Detection
from silver02.sim.environment import EnvironmentSnapshot

# Physical dimensions (length_m, width_m, height_m) and radar cross-section factor
ACTOR_SPECS: Dict[str, Dict[str, float]] = {
    "car": {"length": 4.20, "width": 1.80, "height": 1.45, "rcs": 1.00, "class_id": 0},
    "okada": {"length": 2.00, "width": 0.80, "height": 1.25, "rcs": 0.55, "class_id": 1},
    "danfo_bus": {"length": 4.80, "width": 1.95, "height": 2.15, "rcs": 1.40, "class_id": 2},
    "keke": {"length": 2.70, "width": 1.30, "height": 1.75, "rcs": 0.78, "class_id": 3},
    "pedestrian": {"length": 0.55, "width": 0.55, "height": 1.70, "rcs": 0.35, "class_id": 4},
    "parked_van": {"length": 5.00, "width": 2.10, "height": 2.40, "rcs": 1.50, "class_id": 5},
}

CLASS_NAMES: Dict[int, str] = {int(v["class_id"]): k for k, v in ACTOR_SPECS.items()}

# Default C1_forward camera parameters from configs/cameras_e11.yaml (ROS rear-axle frame)
DEFAULT_C1_CAMERA: Dict[str, float] = {
    "x_m": 1.455,  # (2095 - 640) / 1000
    "y_m": 0.0,
    "z_m": 1.440,
    "pitch_down_deg": 2.0,
    "hfov_deg": 110.0,
    "vfov_deg": 60.0,
    "res_w": 1920.0,
    "res_h": 1080.0,
}


@dataclass
class TrafficLight:
    """Single corridor traffic light with green/amber/red cycle."""

    stop_line_x_m: float
    y_m: float = 1.85
    green_s: float = 12.0
    amber_s: float = 2.5
    red_s: float = 8.0
    phase_offset_s: float = 0.0

    def state_at(self, t_s: float) -> str:
        cycle = self.green_s + self.amber_s + self.red_s
        if cycle <= 0.0:
            return "green"
        u = (t_s + self.phase_offset_s) % cycle
        if u < self.green_s:
            return "green"
        if u < self.green_s + self.amber_s:
            return "amber"
        return "red"


@dataclass
class RoadActor:
    """Typed Lagos traffic participant with persistent ByteTrack ID."""

    track_id: int
    actor_type: str  # car | okada | danfo_bus | keke | pedestrian | parked_van
    x_m: float
    y_m: float
    yaw_rad: float = 0.0
    vx_m_s: float = 0.0
    vy_m_s: float = 0.0
    behavior: str = "lane_follow"  # lane_follow | weave | kerb_stop | jaywalk | parked
    cruise_vx_m_s: float = 0.0
    base_y_m: float = 0.0
    # Optional behavior parameters
    weave_amp_m: float = 0.0
    weave_freq_hz: float = 0.25
    weave_phase_rad: float = 0.0
    cutin_trigger_s: Optional[float] = None
    cutin_target_y_m: float = 0.0
    kerb_stop_x_m: Optional[float] = None
    kerb_stop_y_m: float = -2.2
    kerb_dwell_s: float = 4.0
    _kerb_timer_s: float = 0.0
    _kerb_done: bool = False
    jaywalk_trigger_s: Optional[float] = None
    jaywalk_target_y_m: float = 1.6
    jaywalk_speed_m_s: float = 1.4
    active: bool = True

    def __post_init__(self) -> None:
        if self.actor_type not in ACTOR_SPECS:
            raise ValueError(f"Unknown actor_type {self.actor_type!r}; expected {list(ACTOR_SPECS)}")
        if self.cruise_vx_m_s == 0.0 and self.vx_m_s != 0.0:
            self.cruise_vx_m_s = self.vx_m_s
        if self.base_y_m == 0.0 and self.y_m != 0.0:
            self.base_y_m = self.y_m

    @property
    def length_m(self) -> float:
        return ACTOR_SPECS[self.actor_type]["length"]

    @property
    def width_m(self) -> float:
        return ACTOR_SPECS[self.actor_type]["width"]

    @property
    def height_m(self) -> float:
        return ACTOR_SPECS[self.actor_type]["height"]

    @property
    def rcs(self) -> float:
        return ACTOR_SPECS[self.actor_type]["rcs"]

    @property
    def class_id(self) -> int:
        return int(ACTOR_SPECS[self.actor_type]["class_id"])


def world_to_ego(
    wx: float,
    wy: float,
    ego_x: float,
    ego_y: float,
    ego_yaw: float,
) -> Tuple[float, float]:
    """Transform world XY into ego ROS rear-axle frame (x fwd, y left)."""
    dx = wx - ego_x
    dy = wy - ego_y
    c = math.cos(ego_yaw)
    s = math.sin(ego_yaw)
    return (dx * c + dy * s, -dx * s + dy * c)


def _segment_intersects_aabb_2d(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    box_cx: float,
    box_cy: float,
    half_l: float,
    half_w: float,
) -> bool:
    """Slab test for 2D ray segment p0->p1 intersecting an axis-aligned rectangle."""
    min_x, max_x = box_cx - half_l, box_cx + half_l
    min_y, max_y = box_cy - half_w, box_cy + half_w
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]

    t_min, t_max = 0.0, 1.0
    for start, delta, lo, hi in ((p0[0], dx, min_x, max_x), (p0[1], dy, min_y, max_y)):
        if abs(delta) < 1e-9:
            if start < lo or start > hi:
                return False
        else:
            t1 = (lo - start) / delta
            t2 = (hi - start) / delta
            if t1 > t2:
                t1, t2 = t2, t1
            t_min = max(t_min, t1)
            t_max = min(t_max, t2)
            if t_min > t_max:
                return False
    return True


def is_occluded_by_actors(
    ego_sensor_xy: Tuple[float, float],
    target: RoadActor,
    actors: List[RoadActor],
) -> bool:
    """Return True if a parked van or large bus blocks line-of-sight to `target`."""
    p1 = (target.x_m, target.y_m)
    dist_target = math.hypot(p1[0] - ego_sensor_xy[0], p1[1] - ego_sensor_xy[1])
    for blocker in actors:
        if not blocker.active or blocker.track_id == target.track_id:
            continue
        if blocker.actor_type not in ("parked_van", "danfo_bus"):
            continue
        dist_blocker = math.hypot(blocker.x_m - ego_sensor_xy[0], blocker.y_m - ego_sensor_xy[1])
        if dist_blocker >= dist_target:
            continue
        if _segment_intersects_aabb_2d(
            ego_sensor_xy,
            p1,
            blocker.x_m,
            blocker.y_m,
            blocker.length_m * 0.5,
            blocker.width_m * 0.5,
        ):
            return True
    return False


def _project_point_c1(
    pt_ego: Tuple[float, float, float],
    cam: Dict[str, float],
) -> Optional[Tuple[float, float, float]]:
    """Project a 3D point in ego ROS frame (x fwd, y left, z up) into C1 pixel (u, v, depth)."""
    dx = pt_ego[0] - cam["x_m"]
    dy = pt_ego[1] - cam["y_m"]
    dz = pt_ego[2] - cam["z_m"]

    pitch = math.radians(cam["pitch_down_deg"])
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Camera forward axis pitched down by `pitch`:
    # x_c (depth fwd) = dx*cos(p) - dz*sin(p)
    # z_c (up in cam) = dx*sin(p) + dz*cos(p)
    # y_c (right in cam) = -dy
    depth = dx * cp - dz * sp
    if depth <= 0.4:
        return None
    right = -dy
    up = dx * sp + dz * cp

    w = cam["res_w"]
    h = cam["res_h"]
    fx = (w * 0.5) / math.tan(math.radians(cam["hfov_deg"] * 0.5))
    fy = (h * 0.5) / math.tan(math.radians(cam["vfov_deg"] * 0.5))

    u = (w * 0.5) + fx * (right / depth)
    v = (h * 0.5) - fy * (up / depth)
    return (u, v, depth)


@dataclass
class TrafficWorld:
    """Manages Lagos mixed-traffic actors, traffic signals, sensor obs, and GT export."""

    actors: List[RoadActor] = field(default_factory=list)
    lights: List[TrafficLight] = field(default_factory=list)
    seed: int = 42
    _rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def reset_rng(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(self.seed if seed is None else seed)

    def active_light_states(self, t_s: float) -> List[Dict[str, Any]]:
        return [
            {"stop_line_x_m": lt.stop_line_x_m, "y_m": lt.y_m, "state": lt.state_at(t_s)}
            for lt in self.lights
        ]

    def step(self, t_s: float, dt_s: float) -> None:
        """Advance all traffic actors according to their Lagos behavior profiles."""
        for actor in self.actors:
            if not actor.active or actor.behavior == "parked":
                continue

            # Check traffic light compliance for vehicles (pedestrians may jaywalk regardless)
            stop_for_light = False
            if actor.actor_type != "pedestrian":
                for lt in self.lights:
                    st = lt.state_at(t_s)
                    dist_to_line = lt.stop_line_x_m - (actor.x_m + 0.5 * actor.length_m)
                    if st in ("red", "amber") and 0.0 <= dist_to_line <= 4.5:
                        stop_for_light = True
                        break

            if actor.behavior == "lane_follow":
                target_vx = 0.0 if stop_for_light else actor.cruise_vx_m_s
                actor.vx_m_s += (target_vx - actor.vx_m_s) * min(1.0, 2.5 * dt_s)
                actor.vy_m_s = 0.0
                actor.x_m += actor.vx_m_s * dt_s
                actor.yaw_rad = 0.0

            elif actor.behavior == "weave":
                target_vx = 0.0 if stop_for_light else actor.cruise_vx_m_s
                actor.vx_m_s += (target_vx - actor.vx_m_s) * min(1.0, 3.0 * dt_s)
                if actor.cutin_trigger_s is not None and t_s >= actor.cutin_trigger_s:
                    dy = actor.cutin_target_y_m - actor.y_m
                    actor.vy_m_s = max(-1.6, min(1.6, dy * 1.4))
                    actor.y_m += actor.vy_m_s * dt_s
                else:
                    target_y = actor.base_y_m + actor.weave_amp_m * math.sin(
                        2.0 * math.pi * actor.weave_freq_hz * t_s + actor.weave_phase_rad
                    )
                    actor.vy_m_s = (target_y - actor.y_m) / max(1e-3, dt_s)
                    actor.y_m = target_y
                actor.x_m += actor.vx_m_s * dt_s
                actor.yaw_rad = math.atan2(actor.vy_m_s, max(0.5, abs(actor.vx_m_s))) if actor.vx_m_s > 0.2 else 0.0

            elif actor.behavior == "kerb_stop":
                in_stop_zone = (
                    actor.kerb_stop_x_m is not None
                    and not actor._kerb_done
                    and actor.x_m >= actor.kerb_stop_x_m - 1.5
                )
                if in_stop_zone:
                    actor._kerb_timer_s += dt_s
                    dy = actor.kerb_stop_y_m - actor.y_m
                    actor.vy_m_s = max(-0.8, min(0.8, dy * 1.2))
                    actor.y_m += actor.vy_m_s * dt_s
                    actor.vx_m_s = max(0.0, actor.vx_m_s - 2.0 * dt_s)
                    actor.x_m += actor.vx_m_s * dt_s
                    if actor._kerb_timer_s >= actor.kerb_dwell_s:
                        actor._kerb_done = True
                else:
                    target_vx = 0.0 if stop_for_light else actor.cruise_vx_m_s
                    actor.vx_m_s += (target_vx - actor.vx_m_s) * min(1.0, 2.0 * dt_s)
                    dy = actor.base_y_m - actor.y_m
                    actor.vy_m_s = max(-0.7, min(0.7, dy * 0.9))
                    actor.y_m += actor.vy_m_s * dt_s
                    actor.x_m += actor.vx_m_s * dt_s
                actor.yaw_rad = math.atan2(actor.vy_m_s, max(0.6, abs(actor.vx_m_s))) if actor.vx_m_s > 0.2 else 0.0

            elif actor.behavior == "jaywalk":
                if actor.jaywalk_trigger_s is not None and t_s >= actor.jaywalk_trigger_s:
                    dy = actor.jaywalk_target_y_m - actor.y_m
                    if abs(dy) > 0.08:
                        step_y = math.copysign(min(abs(dy), actor.jaywalk_speed_m_s * dt_s), dy)
                        actor.vy_m_s = step_y / max(1e-3, dt_s)
                        actor.y_m += step_y
                        actor.yaw_rad = math.pi * 0.5 if step_y > 0 else -math.pi * 0.5
                    else:
                        actor.vy_m_s = 0.0
                else:
                    actor.vy_m_s = 0.0

    def observe_actors(
        self,
        ego_x: float,
        ego_y: float,
        ego_yaw: float,
        env: EnvironmentSnapshot,
        t_s: float,
        doors_latched: bool = True,
        sensors_healthy: bool = True,
    ) -> Tuple[List[Detection], float, bool]:
        """Generate weather-degraded, occlusion-aware camera + radar detections in ego frame.

        Returns (detections, true_front_bumper_clearance_m, independent_obstacle_clear).
        """
        front_overhang_m = 2.095
        ego_half_w = 0.85  # body half-width 0.75 m + mirror margin
        dets: List[Detection] = []
        true_clearance_m = 40.0
        indep_clear = True
        cam_world_xy = (
            ego_x + 1.455 * math.cos(ego_yaw),
            ego_y + 1.455 * math.sin(ego_yaw),
        )

        for actor in self.actors:
            if not actor.active:
                continue
            ex, ey = world_to_ego(actor.x_m, actor.y_m, ego_x, ego_y, ego_yaw)
            # Velocity rotated into ego frame
            c, s = math.cos(ego_yaw), math.sin(ego_yaw)
            evx = actor.vx_m_s * c + actor.vy_m_s * s
            evy = -actor.vx_m_s * s + actor.vy_m_s * c

            # Ground-truth bumper clearance for corridor/collision evaluation
            half_l = actor.length_m * 0.5
            half_w = actor.width_m * 0.5
            if ex + half_l > 0.0 and abs(ey) < (ego_half_w + half_w):
                gap_m = (ex - half_l) - front_overhang_m
                if gap_m < true_clearance_m:
                    true_clearance_m = gap_m
                # Independent short-range radar/ultrasonic safety channel triggers < 5.3 m
                if -0.5 < gap_m < 5.3:
                    indep_clear = False

            if not sensors_healthy:
                continue

            dist_m = math.hypot(ex, ey)
            if dist_m > max(env.camera_max_range_m, env.radar_max_range_m):
                continue

            occluded = is_occluded_by_actors(cam_world_xy, actor, self.actors)
            # If doors are open, C5/C6 rear quarters suffer occlusion behind x < 0.8 m
            door_blocked = (not doors_latched) and (ex < 0.8) and (abs(ey) > 0.6)
            if occluded or door_blocked:
                continue

            # Camera detection probability and noise scale with visibility
            cam_ok = (
                ex > 0.5
                and dist_m <= env.camera_max_range_m
                and abs(math.degrees(math.atan2(ey, ex))) <= 55.0
            )
            if cam_ok:
                cam_noise = 0.08 + 0.35 * (1.0 - env.camera_visibility) + 0.25 * env.pothole.sensor_blur_factor
                cam_conf = max(0.20, min(0.98, 0.96 * env.camera_visibility * (1.0 - 0.35 * (dist_m / 45.0))))
                dets.append(
                    Detection(
                        x_m=round(ex + self._rng.gauss(0.0, cam_noise), 3),
                        y_m=round(ey + self._rng.gauss(0.0, cam_noise * 0.7), 3),
                        vx_m_s=round(evx + self._rng.gauss(0.0, 0.15), 3),
                        vy_m_s=round(evy + self._rng.gauss(0.0, 0.10), 3),
                        label=actor.actor_type,
                        confidence=round(cam_conf, 3),
                        source="camera",
                        timestamp_s=t_s,
                    )
                )

            # 77 GHz radar cuts through darkness, glare, and Harmattan dust
            eff_radar_range = env.radar_max_range_m * (0.65 + 0.35 * actor.rcs)
            radar_ok = ex > 0.2 and dist_m <= eff_radar_range and abs(math.degrees(math.atan2(ey, ex))) <= 65.0
            if radar_ok:
                r_noise = 0.05 + 0.18 * env.radar_attenuation
                r_conf = max(0.45, min(0.99, 0.97 * (1.0 - 0.5 * env.radar_attenuation)))
                dets.append(
                    Detection(
                        x_m=round(ex + self._rng.gauss(0.0, r_noise), 3),
                        y_m=round(ey + self._rng.gauss(0.0, r_noise * 0.8), 3),
                        vx_m_s=round(evx + self._rng.gauss(0.0, 0.08), 3),
                        vy_m_s=round(evy + self._rng.gauss(0.0, 0.08), 3),
                        label=actor.actor_type,
                        confidence=round(r_conf, 3),
                        source="radar",
                        timestamp_s=t_s,
                    )
                )

        return dets, true_clearance_m, indep_clear

    def export_detection_gt(
        self,
        ego_x: float,
        ego_y: float,
        ego_yaw: float,
        env: EnvironmentSnapshot,
        t_s: float,
        frame_index: int = 0,
        camera: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """Export RT-DETR / YOLOPv2 / ByteTrack-ready 2D and 3D ground-truth frame."""
        cam = camera or DEFAULT_C1_CAMERA
        img_w = int(cam["res_w"])
        img_h = int(cam["res_h"])
        cam_world_xy = (
            ego_x + cam["x_m"] * math.cos(ego_yaw),
            ego_y + cam["x_m"] * math.sin(ego_yaw),
        )

        boxes_2d_rtdetr: List[Dict[str, Any]] = []
        boxes_3d: List[Dict[str, Any]] = []

        for actor in self.actors:
            if not actor.active:
                continue
            ex, ey = world_to_ego(actor.x_m, actor.y_m, ego_x, ego_y, ego_yaw)
            if ex < 0.8 or ex > 65.0:
                continue

            occluded = is_occluded_by_actors(cam_world_xy, actor, self.actors)
            dist_m = math.hypot(ex, ey)
            half_l = actor.length_m * 0.5
            half_w = actor.width_m * 0.5
            rel_yaw = actor.yaw_rad - ego_yaw
            cy, sy = math.cos(rel_yaw), math.sin(rel_yaw)

            # 8 corners of the 3D bounding box (bottom at z=0, top at z=height_m)
            projected_uv: List[Tuple[float, float]] = []
            for sx in (-half_l, half_l):
                for sy_off in (-half_w, half_w):
                    px = ex + sx * cy - sy_off * sy
                    py = ey + sx * sy + sy_off * cy
                    for pz in (0.0, actor.height_m):
                        proj = _project_point_c1((px, py, pz), cam)
                        if proj is not None:
                            projected_uv.append((proj[0], proj[1]))

            if len(projected_uv) >= 4:
                xs = [p[0] for p in projected_uv]
                ys = [p[1] for p in projected_uv]
                x1 = max(0.0, min(float(img_w), min(xs)))
                y1 = max(0.0, min(float(img_h), min(ys)))
                x2 = max(0.0, min(float(img_w), max(xs)))
                y2 = max(0.0, min(float(img_h), max(ys)))
                bw = x2 - x1
                bh = y2 - y1
                if bw >= 4.0 and bh >= 4.0:
                    cx_norm = (x1 + bw * 0.5) / img_w
                    cy_norm = (y1 + bh * 0.5) / img_h
                    w_norm = bw / img_w
                    h_norm = bh / img_h
                    vis_label = "occluded" if occluded else ("partial" if env.camera_visibility < 0.45 else "full")
                    boxes_2d_rtdetr.append(
                        {
                            "track_id": actor.track_id,  # ByteTrack persistent ID
                            "class_id": actor.class_id,
                            "class_name": actor.actor_type,
                            "xywh_norm": [
                                round(cx_norm, 5),
                                round(cy_norm, 5),
                                round(w_norm, 5),
                                round(h_norm, 5),
                            ],
                            "xyxy_px": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                            "distance_m": round(dist_m, 2),
                            "visibility": vis_label,
                        }
                    )

            boxes_3d.append(
                {
                    "track_id": actor.track_id,
                    "class_id": actor.class_id,
                    "class_name": actor.actor_type,
                    "box_3d": [
                        round(ex, 3),
                        round(ey, 3),
                        round(actor.height_m * 0.5, 3),
                        round(actor.length_m, 3),
                        round(actor.width_m, 3),
                        round(actor.height_m, 3),
                        round(rel_yaw, 4),
                    ],
                    "velocity_xy_m_s": [round(actor.vx_m_s, 3), round(actor.vy_m_s, 3)],
                    "occluded": occluded,
                }
            )

        # Project a simple drivable lane corridor polygon for YOLOPv2 segmentation head compatibility
        lane_poly_world = [(ego_x + dx, ego_y + sy) for dx, sy in ((3.0, -1.5), (3.0, 1.5), (25.0, 1.5), (25.0, -1.5))]
        lane_poly_px: List[List[float]] = []
        for wx, wy in lane_poly_world:
            ex, ey = world_to_ego(wx, wy, ego_x, ego_y, ego_yaw)
            proj = _project_point_c1((ex, ey, 0.0), cam)
            if proj is not None:
                lane_poly_px.append(
                    [
                        round(max(0.0, min(float(img_w), proj[0])), 1),
                        round(max(0.0, min(float(img_h), proj[1])), 1),
                    ]
                )

        return {
            "format": "rtdetr_yolopv2_bytetrack_v1",
            "frame_index": frame_index,
            "timestamp_s": round(t_s, 3),
            "image_size": [img_w, img_h],
            "camera_id": "C1_forward",
            "class_map": CLASS_NAMES,
            "weather": {
                "preset": env.preset_name,
                "rain_intensity": env.rain_intensity,
                "camera_visibility": env.camera_visibility,
                "radar_attenuation": env.radar_attenuation,
                "road_mu": env.road_mu,
            },
            "rtdetr_boxes": boxes_2d_rtdetr,
            "boxes_3d": boxes_3d,
            "drivable_lane_poly_px": lane_poly_px,
            "traffic_lights": self.active_light_states(t_s),
        }
