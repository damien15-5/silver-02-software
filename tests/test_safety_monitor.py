"""Tests for Silver 02 independent non-AI safety monitor, planner, and shadow mode."""

from silver02.autonomy.planner_stub import LanePlanRequest, plan_test_lane_cmd
from silver02.autonomy.shadow_mode import ShadowModeLogger
from silver02.perception.tracker_adapter import ConservativeTracker, Detection
from silver02.safety.monitor import IndependentSafetyMonitor, MonitorCheckInput


def _nominal_input(**overrides):
    data = dict(
        now_ms=1000.0,
        planner_heartbeat_ms=980.0,
        plan_timestamp_ms=960.0,
        speed_kmh=8.0,
        requested_speed_kmh=8.0,
        requested_accel_m_s2=0.5,
        requested_steer_rad=0.1,
        requested_curvature_1_m=0.05,
        free_corridor_m=10.0,
        inside_geofence=True,
        doors_latched=True,
        localization_uncertainty_m=0.10,
        sensors_healthy=True,
        independent_obstacle_clear=True,
    )
    data.update(overrides)
    return MonitorCheckInput(**data)


def test_monitor_allows_nominal_trial():
    mon = IndependentSafetyMonitor()
    v = mon.evaluate(_nominal_input())
    assert not v.veto
    assert v.permitted_speed_kmh > 7.5


def test_monitor_vetoes_heartbeat_loss_and_latches():
    mon = IndependentSafetyMonitor()
    v = mon.evaluate(_nominal_input(planner_heartbeat_ms=900.0))  # 100 ms > 60 ms
    assert v.veto and v.safe_stop_requested
    assert "planner_heartbeat_lost" in v.reasons
    # Stays latched even after heartbeat recovers until explicit reset at standstill
    v2 = mon.evaluate(_nominal_input())
    assert v2.veto
    assert mon.clear_latch(standstill=False, operator_reset=True) is False
    assert mon.clear_latch(standstill=True, operator_reset=True) is True
    assert not mon.evaluate(_nominal_input()).veto


def test_monitor_vetoes_door_open_geofence_and_stopping_envelope():
    mon1 = IndependentSafetyMonitor()
    assert "door_unconfirmed_camera_occlusion_risk" in mon1.evaluate(_nominal_input(doors_latched=False)).reasons

    mon2 = IndependentSafetyMonitor()
    assert "geofence_violation" in mon2.evaluate(_nominal_input(inside_geofence=False)).reasons

    mon3 = IndependentSafetyMonitor()
    v = mon3.evaluate(_nominal_input(speed_kmh=10.0, free_corridor_m=4.0))  # needs 5.27 m!
    assert v.veto and any("stopping_envelope" in r for r in v.reasons)


def test_tracker_retains_occluded_track_and_planner_stops():
    tracker = ConservativeTracker()
    tracks = tracker.update([Detection(x_m=4.5, y_m=0.0, vx_m_s=0.0, label="pedestrian")], now_s=0.0, dt_s=0.1)
    assert len(tracks) == 1
    # Occluded for 1 frame -> STILL retained with larger uncertainty (E15!)
    tracks2 = tracker.update([], now_s=0.1, dt_s=0.1)
    assert len(tracks2) == 1
    assert tracks2[0].status == "occluded_retained"
    assert tracks2[0].uncertainty_m > 0.35

    cmd = plan_test_lane_cmd(LanePlanRequest(
        now_s=0.1, ego_speed_m_s=2.0, lane_curvature_1_m=0.0,
        visible_corridor_m=20.0, inside_geofence=True, tracks=tracks2,
    ))
    assert cmd.longitudinal.acceleration_m_s2 < 0.0

    sh = ShadowModeLogger()
    sh.record(0.1, 8.0, 0.05, cmd.longitudinal.velocity_m_s * 3.6, cmd.lateral.steering_tire_angle_rad, False)
    assert sh.summary()["count"] == 1
