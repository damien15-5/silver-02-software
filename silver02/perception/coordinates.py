"""Silver 02 coordinate bridge (E13) and camera ground-intercept / pixel checks (E11)."""

from __future__ import annotations

import math
from typing import Dict, Tuple

import yaml

from silver02.engineering.recalculate import DEFAULT_CAMERAS_YAML


def d02_to_rear_axle_m(x_mm: float, y_mm: float, z_mm: float, rear_axle_x_mm: float = 2095.0) -> Tuple[float, float, float]:
    """E13 coordinate bridge: D02 (X aft, Y right, Z up, mm) -> ROS rear-axle frame (x fwd, y left, z up, m)."""
    return (
        (rear_axle_x_mm - x_mm) / 1000.0,
        -y_mm / 1000.0,
        z_mm / 1000.0,
    )


def rear_axle_m_to_d02_mm(x_m: float, y_m: float, z_m: float, rear_axle_x_mm: float = 2095.0) -> Tuple[float, float, float]:
    """Exact inverse of d02_to_rear_axle_m."""
    return (
        rear_axle_x_mm - x_m * 1000.0,
        -y_m * 1000.0,
        z_m * 1000.0,
    )


def camera_ground_intercept_m(height_m: float, pitch_down_deg: float, vfov_deg: float) -> float:
    """E11 flat-road lowest ray intercept: height / tan(down + VFOV/2)."""
    angle_deg = pitch_down_deg + vfov_deg / 2.0
    if angle_deg <= 0 or angle_deg >= 89.9:
        return math.inf
    return height_m / math.tan(math.radians(angle_deg))


def object_pixel_height_equiangular(
    obj_height_m: float,
    distance_m: float,
    hfov_deg: float,
    img_width_px: int = 1920,
) -> float:
    """E11 equiangular approximation: pixels spanning obj_height at distance_m."""
    if distance_m <= 0 or hfov_deg <= 0:
        return 0.0
    ang_deg = math.degrees(math.atan(obj_height_m / distance_m))
    return ang_deg * (img_width_px / hfov_deg)


def audit_camera_register(cameras_yaml_path=DEFAULT_CAMERAS_YAML) -> Dict[str, Dict[str, float]]:
    with open(cameras_yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    rax = data["coordinate_bridge"]["rear_axle_x_mm"]
    out = {}
    for name, c in data["cameras"].items():
        rx, ry, rz = d02_to_rear_axle_m(c["x_mm"], c["y_mm"], c["z_mm"], rax)
        g_int = camera_ground_intercept_m(rz, c["pitch_down_deg"], c["vfov_deg"])
        px_25m = object_pixel_height_equiangular(0.5, 25.0, c["hfov_deg"], c["res_w"])
        out[name] = {
            "ros_x_m": round(rx, 3),
            "ros_y_m": round(ry, 3),
            "ros_z_m": round(rz, 3),
            "ground_intercept_m": round(g_int, 2),
            "half_m_obj_px_at_25m": round(px_25m, 1),
            "door_occlusion_risk": bool(c.get("door_occlusion_risk", False)),
        }
    return out
