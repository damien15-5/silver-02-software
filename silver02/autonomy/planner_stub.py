"""Geofenced low-speed (<=10 km/h) test-lane corridor planner stub (E14).

Enforces the E14 occlusion rule: if the visible free corridor cannot support
stopping (d = vt + v^2/(2a) + buffer), request a stop rather than guessing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from silver02.engineering.physics_sim import (
    bicycle_steer_rad,
    max_speed_for_corridor_m_s,
    max_speed_for_curvature_m_s,
)
from silver02.perception.ros2_msg_contracts import AutowareControlCmd, LateralCmd, LongitudinalCmd
from silver02.perception.tracker_adapter import Track


@dataclass
class LanePlanRequest:
    now_s: float
    ego_speed_m_s: float
    lane_curvature_1_m: float
    visible_corridor_m: float
    inside_geofence: bool
    tracks: List[Track]
    half_width_m: float = 0.85  # 1.50 m body + mirror margin


def compute_free_corridor_m(
    visible_corridor_m: float,
    tracks: List[Track],
    half_width_m: float = 0.85,
    front_bumper_offset_m: float = 2.095,
) -> float:
    """Shorten free corridor using both confirmed and occluded-retained tracks ahead of the front bumper.

    Tracks live in the E13 rear-axle frame (x=0 at rear axle; front bumper at x=+2.095 m).
    """
    closest = max(0.0, visible_corridor_m)
    for tr in tracks:
        if tr.x_m <= 0.0:
            continue
        lateral_clear = abs(tr.y_m) - tr.uncertainty_m
        if lateral_clear <= half_width_m:
            bumper_dist = max(0.0, tr.x_m - front_bumper_offset_m - tr.uncertainty_m)
            closest = min(closest, bumper_dist)
    return closest


def plan_test_lane_cmd(req: LanePlanRequest) -> AutowareControlCmd:
    if not req.inside_geofence:
        return AutowareControlCmd(
            stamp_s=req.now_s,
            control_time_s=req.now_s,
            lateral=LateralCmd(req.now_s, req.now_s, 0.0, 0.0),
            longitudinal=LongitudinalCmd(req.now_s, req.now_s, 0.0, -1.5),
        )

    free_m = compute_free_corridor_m(req.visible_corridor_m, req.tracks, req.half_width_m)
    v_corr = max_speed_for_corridor_m_s(free_m, delay_s=0.25, decel_m_s2=1.5, buffer_m=2.0)
    v_curv = max_speed_for_curvature_m_s(req.lane_curvature_1_m, lat_accel_limit_m_s2=1.5)
    target_v = min(10.0 / 3.6, v_corr, v_curv)

    steer_rad = bicycle_steer_rad(req.lane_curvature_1_m, wheelbase_m=1.690)
    if target_v <= 0.05:
        accel = -1.5
        target_v = 0.0
    else:
        accel = max(-1.5, min(1.0, (target_v - req.ego_speed_m_s) * 0.8))

    return AutowareControlCmd(
        stamp_s=req.now_s,
        control_time_s=req.now_s,
        lateral=LateralCmd(req.now_s, req.now_s, round(steer_rad, 4), 0.25),
        longitudinal=LongitudinalCmd(req.now_s, req.now_s, round(target_v, 3), round(accel, 3)),
    )
