"""Independent non-AI Safety Monitor / Supervisor for Silver 02 (D13, D14, E12, E14).

Runs on a separate rail/MCU conceptually. Checks heartbeats, stopping corridor,
curvature speed limit, geofence, door latches, and stale plans — with absolute
veto authority over automated motion. No neural network has direct actuator authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from silver02.engineering.physics_sim import (
    max_speed_for_corridor_m_s,
    max_speed_for_curvature_m_s,
    stopping_distance_m,
)


@dataclass
class SafetyMonitorConfig:
    heartbeat_timeout_ms: float = 60.0
    plan_timeout_ms: float = 100.0
    trial_max_speed_kmh: float = 10.0
    max_lat_accel_m_s2: float = 1.5
    reaction_delay_s: float = 0.25
    assumed_decel_m_s2: float = 1.5
    safety_buffer_m: float = 2.0
    max_steer_rad: float = 0.628  # ~36 deg inner equivalent
    max_lane_uncertainty_m: float = 0.35  # 0.75 m side margin in 3 m lane minus mirrors


@dataclass
class MonitorCheckInput:
    now_ms: float
    planner_heartbeat_ms: float
    plan_timestamp_ms: float
    speed_kmh: float
    requested_speed_kmh: float
    requested_accel_m_s2: float
    requested_steer_rad: float
    requested_curvature_1_m: float
    free_corridor_m: float
    inside_geofence: bool
    doors_latched: bool
    localization_uncertainty_m: float
    sensors_healthy: bool
    independent_obstacle_clear: bool


@dataclass
class MonitorVerdict:
    veto: bool
    safe_stop_requested: bool
    permitted_speed_kmh: float
    reasons: List[str]


class IndependentSafetyMonitor:
    def __init__(self, cfg: SafetyMonitorConfig | None = None) -> None:
        self.cfg = cfg or SafetyMonitorConfig()
        self.veto_latched: bool = False
        self.last_reasons: List[str] = []

    def clear_latch(self, standstill: bool, operator_reset: bool) -> bool:
        if standstill and operator_reset:
            self.veto_latched = False
            self.last_reasons = []
            return True
        return False

    def evaluate(self, inp: MonitorCheckInput) -> MonitorVerdict:
        reasons: List[str] = []

        if self.veto_latched:
            reasons.append("veto_previously_latched")

        if inp.now_ms - inp.planner_heartbeat_ms > self.cfg.heartbeat_timeout_ms:
            reasons.append("planner_heartbeat_lost")

        if inp.now_ms - inp.plan_timestamp_ms > self.cfg.plan_timeout_ms:
            reasons.append("plan_expired")

        if not inp.inside_geofence:
            reasons.append("geofence_violation")

        if not inp.doors_latched:
            reasons.append("door_unconfirmed_camera_occlusion_risk")

        if not inp.sensors_healthy:
            reasons.append("sensor_health_degraded")

        if not inp.independent_obstacle_clear:
            reasons.append("independent_obstacle_channel_blocked")

        if inp.localization_uncertainty_m > self.cfg.max_lane_uncertainty_m:
            reasons.append("localization_uncertainty_exceeds_lane_margin")

        if abs(inp.requested_steer_rad) > self.cfg.max_steer_rad:
            reasons.append("steer_angle_out_of_bounds")

        # Compute dynamic permitted speed from BOTH curvature and stopping corridor (E08, E14)
        v_curv = max_speed_for_curvature_m_s(inp.requested_curvature_1_m, self.cfg.max_lat_accel_m_s2) * 3.6
        v_corr = max_speed_for_corridor_m_s(
            inp.free_corridor_m, self.cfg.reaction_delay_s, self.cfg.assumed_decel_m_s2, self.cfg.safety_buffer_m
        ) * 3.6
        permitted_kmh = min(self.cfg.trial_max_speed_kmh, v_curv, v_corr)

        # Check current stopping envelope against verified free corridor
        req_stop_m = stopping_distance_m(
            inp.speed_kmh / 3.6, self.cfg.reaction_delay_s, self.cfg.assumed_decel_m_s2, self.cfg.safety_buffer_m
        )
        if req_stop_m > inp.free_corridor_m:
            reasons.append(f"stopping_envelope_{req_stop_m:.2f}m_exceeds_corridor_{inp.free_corridor_m:.2f}m")

        if inp.requested_speed_kmh > permitted_kmh + 0.5:
            reasons.append(f"requested_speed_{inp.requested_speed_kmh:.1f}_exceeds_limit_{permitted_kmh:.1f}")

        if inp.requested_accel_m_s2 > 2.5:
            reasons.append("unsafe_positive_acceleration_request")

        veto = len(reasons) > 0
        if veto:
            self.veto_latched = True
            self.last_reasons = reasons

        return MonitorVerdict(
            veto=veto,
            safe_stop_requested=veto,
            permitted_speed_kmh=0.0 if veto else round(permitted_kmh, 2),
            reasons=reasons,
        )
