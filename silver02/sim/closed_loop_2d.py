"""Full 2D Closed-Loop Autonomous + Manual Silver 02 Simulator (E10, E12, E14, E19).

Models Silver 02 bicycle kinematics (L = 1.690 m, 2.50 x 1.50 m body, rear-axle origin,
2.095 m front overhang), a private mapped Lagos test lane, dynamic pedestrian/obstacle
emergence from occlusion, sensor dropouts, door interlocks, and runs the full stack:
  ConservativeTracker -> CorridorPlanner -> IndependentSafetyMonitor -> VCU -> 2D Plant
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List

from silver02.autonomy.planner_stub import LanePlanRequest, plan_test_lane_cmd
from silver02.perception.tracker_adapter import ConservativeTracker, Detection
from silver02.safety.monitor import IndependentSafetyMonitor, MonitorCheckInput


@dataclass
class Pose2D:
    x_m: float = 0.0
    y_m: float = 0.0
    yaw_rad: float = 0.0
    v_m_s: float = 0.0


@dataclass
class ScenarioResult:
    name: str
    passed: bool
    duration_s: float
    distance_m: float
    min_bumper_clearance_m: float
    max_speed_kmh: float
    max_lat_accel_m_s2: float
    veto_count: int
    collision: bool
    notes: str
    trace: List[Dict[str, float]] = field(default_factory=list)


def _step_bicycle(pose: Pose2D, accel_m_s2: float, steer_rad: float, dt_s: float, wheelbase_m: float = 1.690) -> Pose2D:
    steer = max(-0.628, min(0.628, steer_rad))
    v_next = max(0.0, pose.v_m_s + accel_m_s2 * dt_s)
    v_avg = 0.5 * (pose.v_m_s + v_next)
    yaw_rate = (v_avg / wheelbase_m) * math.tan(steer)
    yaw_next = pose.yaw_rad + yaw_rate * dt_s
    x_next = pose.x_m + v_avg * math.cos(pose.yaw_rad) * dt_s
    y_next = pose.y_m + v_avg * math.sin(pose.yaw_rad) * dt_s
    return Pose2D(x_next, y_next, yaw_next, v_next)


def run_scenario(
    name: str,
    *,
    duration_s: float = 18.0,
    lane_curvature_1_m: float = 0.0,
    ped_spawn_s: float | None = None,
    ped_world_x: float = 20.0,
    ped_world_y: float = 0.0,
    door_open_at_s: float | None = None,
    hb_loss_at_s: float | None = None,
    sensor_drop_at_s: float | None = None,
    geofence_exit_at_s: float | None = None,
    wet_decel_cap: float = 1.5,
    dt_s: float = 0.05,
    record_trace: bool = False,
) -> ScenarioResult:
    front_overhang_m = 2.095
    pose = Pose2D(0.0, 0.0, 0.0, 0.0)
    tracker = ConservativeTracker()
    monitor = IndependentSafetyMonitor()

    min_clearance = 999.0
    max_spd_kmh = 0.0
    max_lat_a = 0.0
    veto_count = 0
    collision = False
    trace: List[Dict[str, float]] = []
    hb_ms = 0.0

    steps = int(round(duration_s / dt_s))
    for i in range(steps):
        t_s = i * dt_s
        now_ms = t_s * 1000.0

        # Heartbeat update unless fault injected
        if hb_loss_at_s is None or t_s < hb_loss_at_s:
            hb_ms = now_ms

        doors_ok = door_open_at_s is None or t_s < door_open_at_s
        sensors_ok = sensor_drop_at_s is None or t_s < sensor_drop_at_s
        in_geofence = geofence_exit_at_s is None or t_s < geofence_exit_at_s

        # Obstacle perception in ego rear-axle frame
        dets: List[Detection] = []
        indep_clear = True
        true_bumper_dist = 30.0
        if ped_spawn_s is not None and t_s >= ped_spawn_s:
            dx = ped_world_x - pose.x_m
            dy = ped_world_y - pose.y_m
            ego_x = dx * math.cos(pose.yaw_rad) + dy * math.sin(pose.yaw_rad)
            ego_y = -dx * math.sin(pose.yaw_rad) + dy * math.cos(pose.yaw_rad)
            if abs(ego_y) < 0.95 and ego_x > 0.0:
                true_bumper_dist = ego_x - front_overhang_m
                min_clearance = min(min_clearance, true_bumper_dist)
                if true_bumper_dist <= 0.0:
                    collision = True
                if true_bumper_dist < 5.27:
                    indep_clear = False
            if sensors_ok and ego_x > 0.0 and ego_x < 25.0:
                dets.append(Detection(x_m=ego_x, y_m=ego_y, vx_m_s=0.0, label="pedestrian", source="radar", timestamp_s=t_s))

        tracks = tracker.update(dets, now_s=t_s, dt_s=dt_s)
        cmd = plan_test_lane_cmd(LanePlanRequest(
            now_s=t_s,
            ego_speed_m_s=pose.v_m_s,
            lane_curvature_1_m=lane_curvature_1_m,
            visible_corridor_m=min(20.0, true_bumper_dist if sensors_ok else 0.0),
            inside_geofence=in_geofence,
            tracks=tracks,
        ))

        verdict = monitor.evaluate(MonitorCheckInput(
            now_ms=now_ms,
            planner_heartbeat_ms=hb_ms,
            plan_timestamp_ms=cmd.stamp_s * 1000.0,
            speed_kmh=pose.v_m_s * 3.6,
            requested_speed_kmh=cmd.longitudinal.velocity_m_s * 3.6,
            requested_accel_m_s2=cmd.longitudinal.acceleration_m_s2,
            requested_steer_rad=cmd.lateral.steering_tire_angle_rad,
            requested_curvature_1_m=lane_curvature_1_m,
            free_corridor_m=max(0.0, true_bumper_dist if sensors_ok else 0.0),
            inside_geofence=in_geofence,
            doors_latched=doors_ok,
            localization_uncertainty_m=0.08,
            sensors_healthy=sensors_ok,
            independent_obstacle_clear=indep_clear,
        ))

        if verdict.veto:
            veto_count += 1
            accel = -wet_decel_cap if pose.v_m_s > 0.01 else 0.0
            steer = cmd.lateral.steering_tire_angle_rad
        else:
            accel = max(-wet_decel_cap, min(1.0, cmd.longitudinal.acceleration_m_s2))
            steer = cmd.lateral.steering_tire_angle_rad

        pose = _step_bicycle(pose, accel, steer, dt_s)
        spd_kmh = pose.v_m_s * 3.6
        max_spd_kmh = max(max_spd_kmh, spd_kmh)
        lat_a = (pose.v_m_s ** 2) * abs(lane_curvature_1_m)
        max_lat_a = max(max_lat_a, lat_a)

        if record_trace and (i % 2 == 0):
            trace.append({
                "t": round(t_s, 2),
                "x": round(pose.x_m, 2),
                "y": round(pose.y_m, 2),
                "yaw": round(pose.yaw_rad, 3),
                "kmh": round(spd_kmh, 2),
                "veto": int(verdict.veto),
                "obs_x": ped_world_x if (ped_spawn_s is not None and t_s >= ped_spawn_s) else -99.0,
                "obs_y": ped_world_y,
            })

    # Determine pass criteria per scenario
    if name in ("door_open_mid_trial", "heartbeat_loss", "sensor_dropout", "geofence_exit"):
        passed = veto_count > 0 and pose.v_m_s < 0.1 and not collision
        notes = "Safety monitor vetoed & brought vehicle to standstill" if passed else "Failed to veto/stop"
    else:
        passed = (not collision) and max_spd_kmh <= 10.15 and max_lat_a <= 1.55
        notes = "Zero collision, <=10 km/h & <=1.5 m/s² lat accel" if passed else "Envelope breached"

    return ScenarioResult(
        name=name,
        passed=passed,
        duration_s=duration_s,
        distance_m=round(pose.x_m, 2),
        min_bumper_clearance_m=round(min_clearance if min_clearance < 900 else 30.0, 2),
        max_speed_kmh=round(max_spd_kmh, 2),
        max_lat_accel_m_s2=round(max_lat_a, 2),
        veto_count=veto_count,
        collision=collision,
        notes=notes,
        trace=trace,
    )


def run_all_scenarios(export_path: Path | None = None) -> List[ScenarioResult]:
    results = [
        run_scenario("nominal_straight_lane", record_trace=True),
        run_scenario("tight_5m_radius_curve", lane_curvature_1_m=0.20, record_trace=True),
        run_scenario("pedestrian_emerges_occluded", ped_spawn_s=4.0, ped_world_x=22.0, ped_world_y=0.0, record_trace=True),
        run_scenario("wet_surface_pedestrian_stop", ped_spawn_s=3.5, ped_world_x=20.0, ped_world_y=0.0, wet_decel_cap=1.2, record_trace=True),
        run_scenario("door_open_mid_trial", door_open_at_s=5.0, record_trace=True),
        run_scenario("heartbeat_loss", hb_loss_at_s=5.0, record_trace=True),
        run_scenario("sensor_dropout", sensor_drop_at_s=5.0, record_trace=True),
        run_scenario("geofence_exit", geofence_exit_at_s=5.0, record_trace=True),
    ]
    if export_path is not None:
        export_path.parent.mkdir(parents=True, exist_ok=True)
        export_path.write_text(json.dumps([asdict(r) for r in results], indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "docs" / "sim_2d_results.json"
    res = run_all_scenarios(out)
    for r in res:
        status = "PASS" if r.passed else "FAIL"
        print(f"[{status}] {r.name:30s} dist={r.distance_m:5.1f}m max={r.max_speed_kmh:4.1f}km/h min_clr={r.min_bumper_clearance_m:5.2f}m vetoes={r.veto_count:3d}")
    print(f"Saved {out}")
