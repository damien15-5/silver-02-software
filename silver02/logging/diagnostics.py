"""Human-readable fault translator for Silver 02 cabin display and diagnostics."""

from __future__ import annotations

from typing import Dict


FAULT_CATALOG: Dict[str, str] = {
    "estop_pressed": "Emergency stop pressed — drive cut. Release and re-check to restart.",
    "safety_monitor_veto": "Safety supervisor stopped automated trial. Switch to manual after standstill.",
    "charge_plug_connected_drive_inhibited": "Charging cable connected — driving locked out.",
    "plug_conflict_while_moving": "Charge plug signal conflict while moving — stopping safely.",
    "door_opened_during_manual": "Door open or latch unconfirmed — drive paused.",
    "door_unconfirmed_camera_occlusion_risk": "Close doors before automated trial (rear cameras may be blocked).",
    "rocker_channel_mismatch": "Thumb rocker sensor mismatch — release to neutral.",
    "brake_override_drive_conflict": "Brake and throttle pressed together — brake has priority.",
    "input_stale": "Control input delayed (>30 ms) — torque disabled.",
    "planner_heartbeat_lost": "Autonomy planner heartbeat lost (>60 ms) — stopping.",
    "plan_expired": "Navigation plan expired (>100 ms) — stopping.",
    "geofence_violation": "Outside approved test lane geofence — automation disabled.",
    "localization_uncertainty_exceeds_lane_margin": "Position drift too large for lane width — stopping.",
    "independent_obstacle_channel_blocked": "Obstacle detected ahead — stopping within safe corridor.",
}


def describe_fault(code: str) -> str:
    return FAULT_CATALOG.get(code, f"System alert: {code.replace('_', ' ')}")
