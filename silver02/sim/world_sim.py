"""Master closed-loop Silver 02 World Simulator.

Integrates:
  environment (weather, mu, wind, thermal/HVAC, D11 PV, mass/CG/SSF, grade, potholes)
  + traffic (Lagos mixed actors, occlusion, traffic lights, degraded sensors, GT export)
  -> ConservativeTracker
  -> CorridorPlanner (plan_test_lane_cmd)
  -> IndependentSafetyMonitor (absolute veto authority)
  -> Silver02StateMachine (VCU) + HandControlValidator + TorqueController + SignalBus
  -> BMSAnomalyDetector + BlackBoxRecorder
  -> Coupled Longitudinal/Bicycle Physics Plant

Exports:
  - docs/world_sim_report.json  (summary metrics for all 5 presets + sample RT-DETR GT)
  - docs/world_sim_replay.json  (compact replay traces for the 3D WebGL viewer)
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from silver02.autonomy.planner_stub import LanePlanRequest, plan_test_lane_cmd
from silver02.engineering.physics_sim import (
    SimState,
    VehicleParams,
    step_physics,
    stopping_distance_m,
)
from silver02.logging.recorder import BlackBoxRecorder
from silver02.ml.bms_soh_and_anomaly import BMSAnomalyDetector
from silver02.perception.tracker_adapter import ConservativeTracker
from silver02.safety.monitor import IndependentSafetyMonitor, MonitorCheckInput
from silver02.sim.environment import (
    G_M_S2,
    WHEELBASE_M,
    WEATHER_PRESETS,
    EnvironmentModel,
    LoadConfig,
    RoadSurfaceEvent,
    WeatherPreset,
    compute_dynamic_axle_loads,
    compute_mass_properties,
)
from silver02.sim.traffic import RoadActor, TrafficLight, TrafficWorld
from silver02.vcu.inputs import DriverInputRaw, HandControlValidator
from silver02.vcu.signal_bus import SignalBus, SignalSample
from silver02.vcu.state_machine import Silver02StateMachine, VCUStatusInputs, VehicleState
from silver02.vcu.torque_controller import TorqueController

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT_PATH = ROOT / "docs" / "world_sim_report.json"
DEFAULT_REPLAY_PATH = ROOT / "docs" / "world_sim_replay.json"


@dataclass
class WorldPresetConfig:
    """Complete scenario specification for one closed-loop world-sim preset."""

    name: str
    description: str
    weather_preset: str
    load: LoadConfig
    duration_s: float = 18.0
    dt_s: float = 0.05
    base_grade_pct: float = 0.0
    grade_amplitude_pct: float = 0.0
    road_events: List[RoadSurfaceEvent] = field(default_factory=list)
    actors: List[RoadActor] = field(default_factory=list)
    lights: List[TrafficLight] = field(default_factory=list)
    weather_overrides: Dict[str, float] = field(default_factory=dict)
    # Fault injections
    door_open_at_s: Optional[float] = None
    brake_fade_at_s: Optional[float] = None
    brake_fade_factor: float = 0.55  # remaining braking fraction during fade
    bms_thermal_spike_at_s: Optional[float] = None
    bms_spike_temp_c: float = 64.0
    seed: int = 42


def build_presets() -> List[WorldPresetConfig]:
    """Build the 5 canonical Silver 02 world-simulation presets."""
    return [
        WorldPresetConfig(
            name="sunny_rush_hour",
            description="Dry bright Lagos rush hour with danfo kerb-stop, weaving okada, keke, car, parked van, and traffic light.",
            weather_preset="sunny_lagos",
            load=LoadConfig(occupants=2, cargo_mass_kg=10.0),
            duration_s=18.0,
            grade_amplitude_pct=1.2,
            lights=[TrafficLight(stop_line_x_m=32.0, green_s=10.0, amber_s=2.0, red_s=6.0)],
            actors=[
                RoadActor(1, "parked_van", x_m=15.0, y_m=-2.8, behavior="parked"),
                RoadActor(2, "danfo_bus", x_m=24.0, y_m=-0.2, vx_m_s=3.8, behavior="kerb_stop", kerb_stop_x_m=26.5, kerb_stop_y_m=-2.4, kerb_dwell_s=5.0),
                RoadActor(3, "okada", x_m=19.0, y_m=1.7, vx_m_s=5.2, behavior="weave", weave_amp_m=0.45, weave_freq_hz=0.35),
                RoadActor(4, "keke", x_m=28.0, y_m=0.1, vx_m_s=4.0, behavior="lane_follow"),
                RoadActor(5, "car", x_m=34.0, y_m=2.2, vx_m_s=4.6, behavior="lane_follow"),
                RoadActor(6, "pedestrian", x_m=17.5, y_m=2.7, behavior="jaywalk", jaywalk_trigger_s=None),
            ],
            seed=101,
        ),
        WorldPresetConfig(
            name="heavy_rain_okada_cutin",
            description="Monsoon downpour (mu=0.35, puddle mu=0.25) with weaving okada cutting into ego lane behind parked van.",
            weather_preset="heavy_rain",
            load=LoadConfig(occupants=2, cargo_mass_kg=15.0),
            duration_s=16.0,
            road_events=[
                RoadSurfaceEvent(x_m=10.0, length_m=8.0, kind="puddle", severity=1.0),
            ],
            actors=[
                RoadActor(10, "parked_van", x_m=14.0, y_m=-2.7, behavior="parked"),
                RoadActor(
                    11,
                    "okada",
                    x_m=18.0,
                    y_m=1.85,
                    vx_m_s=0.35,
                    behavior="weave",
                    weave_amp_m=0.15,
                    weave_freq_hz=0.35,
                    cutin_trigger_s=5.8,
                    cutin_target_y_m=0.0,
                ),
                RoadActor(12, "danfo_bus", x_m=34.0, y_m=2.6, vx_m_s=3.5, behavior="lane_follow"),
            ],
            seed=202,
        ),
        WorldPresetConfig(
            name="night_glare_pedestrian",
            description="Night glare severely degrading cameras while 77 GHz radar catches jaywalking pedestrian emerging from parked van.",
            weather_preset="night_clear",
            weather_overrides={"glare_factor": 0.72, "darkness_factor": 0.90},
            load=LoadConfig(occupants=2, cargo_mass_kg=8.0),
            duration_s=16.0,
            actors=[
                RoadActor(20, "parked_van", x_m=16.0, y_m=-2.15, behavior="parked"),
                RoadActor(
                    21,
                    "pedestrian",
                    x_m=19.8,
                    y_m=-2.25,
                    behavior="jaywalk",
                    jaywalk_trigger_s=5.2,
                    jaywalk_target_y_m=0.3,
                    jaywalk_speed_m_s=1.45,
                ),
                RoadActor(22, "car", x_m=35.0, y_m=2.8, vx_m_s=-4.5, behavior="lane_follow"),
            ],
            seed=303,
        ),
        WorldPresetConfig(
            name="private_test_lane_10kmh",
            description="Nominal private mapped Lagos test lane <=10 km/h supervised TRIAL baseline with green signal and clear shoulders.",
            weather_preset="sunny_lagos",
            load=LoadConfig(occupants=2, cargo_mass_kg=10.0),
            duration_s=18.0,
            lights=[TrafficLight(stop_line_x_m=55.0, green_s=30.0, amber_s=3.0, red_s=5.0)],
            actors=[
                RoadActor(30, "parked_van", x_m=22.0, y_m=-3.3, behavior="parked"),
                RoadActor(31, "pedestrian", x_m=28.0, y_m=3.1, behavior="jaywalk", jaywalk_trigger_s=None),
                RoadActor(32, "keke", x_m=38.0, y_m=3.0, vx_m_s=3.2, behavior="lane_follow"),
            ],
            seed=404,
        ),
        WorldPresetConfig(
            name="fault_stress_test",
            description="Heatwave soak + offset single occupant (+0.33m Y-CG, 25 kg cargo) + pothole + brake fade + BMS thermal spike + door open.",
            weather_preset="heatwave_soak",
            load=LoadConfig(occupants=1, occupant_mass_kg=75.0, occupant_side="left", cargo_mass_kg=25.0, cargo_y_m=0.20),
            duration_s=16.0,
            road_events=[
                RoadSurfaceEvent(x_m=5.5, length_m=1.4, kind="pothole", severity=1.0),
                RoadSurfaceEvent(x_m=12.0, length_m=3.0, kind="puddle", severity=0.6),
            ],
            actors=[
                RoadActor(40, "parked_van", x_m=26.0, y_m=-2.6, behavior="parked"),
                RoadActor(41, "car", x_m=32.0, y_m=0.0, vx_m_s=0.0, behavior="parked"),
            ],
            brake_fade_at_s=4.0,
            brake_fade_factor=0.55,
            bms_thermal_spike_at_s=6.0,
            bms_spike_temp_c=64.0,
            door_open_at_s=7.0,
            seed=505,
        ),
    ]


def _make_environment(cfg: WorldPresetConfig) -> EnvironmentModel:
    base = WEATHER_PRESETS[cfg.weather_preset]
    preset = WeatherPreset(**{**asdict(base), **cfg.weather_overrides})
    return EnvironmentModel(
        preset=preset,
        base_grade_pct=cfg.base_grade_pct,
        grade_amplitude_pct=cfg.grade_amplitude_pct,
        events=list(cfg.road_events),
    )


def run_world_preset(
    cfg: WorldPresetConfig,
    *,
    bms_detector: Optional[BMSAnomalyDetector] = None,
    record_replay: bool = True,
    replay_stride: int = 4,
    capture_gt_frames: int = 3,
) -> Dict[str, Any]:
    """Run one complete closed-loop world-simulation preset."""
    env_model = _make_environment(cfg)
    mass_props = compute_mass_properties(cfg.load)
    # Build fresh copy of actors/lights so callers may re-run presets cleanly
    actors = [RoadActor(**{k: v for k, v in asdict(a).items() if not k.startswith("_")}) for a in cfg.actors]
    lights = [TrafficLight(**asdict(lt)) for lt in cfg.lights]
    traffic = TrafficWorld(actors=actors, lights=lights, seed=cfg.seed)

    tracker = ConservativeTracker()
    monitor = IndependentSafetyMonitor()
    vcu = Silver02StateMachine()
    input_val = HandControlValidator()
    torque_ctrl = TorqueController()
    bus = SignalBus()
    recorder = BlackBoxRecorder(window_s=10.0, sample_hz=1.0 / cfg.dt_s)
    bms = bms_detector or BMSAnomalyDetector()
    if not bms._fitted:
        bms.fit_nominal()

    params = VehicleParams(
        mass_kg=mass_props.total_mass_kg,
        rear_load_frac=mass_props.rear_share_pct / 100.0,
    )
    phys = SimState(soc=0.85, motor_temp_c=env_model.preset.ambient_temp_c + 2.0)

    # Pose state in world frame
    ego_x = 0.0
    ego_y = 0.0
    ego_yaw = 0.0
    lat_accel_m_s2 = 0.0
    seq = 1

    # Metrics tracking
    collision = False
    min_clearance_m = 999.0
    max_speed_kmh = 0.0
    min_mu = 1.0
    max_pothole_g = 0.0
    pothole_hits = 0
    veto_count = 0
    bms_anomaly_count = 0
    bms_anomaly_reasons: List[str] = []
    veto_reasons_seen: List[str] = []
    states_visited: List[str] = []
    pv_samples_w: List[float] = []
    hvac_samples_kw: List[float] = []
    cam_vis_samples: List[float] = []
    radar_atten_samples: List[float] = []
    pack_r_samples_ohm: List[float] = []
    max_rollover_ratio = 0.0
    max_wind_drag_delta_n = 0.0
    fault_snapshots_saved = 0
    brake_fade_active_seen = False

    door_snap_done = False
    bms_snap_done = False
    replay_frames: List[Dict[str, Any]] = []
    gt_samples: List[Dict[str, Any]] = []
    gt_stride = max(1, int(round((cfg.duration_s / cfg.dt_s) / max(1, capture_gt_frames + 1))))

    steps = int(round(cfg.duration_s / cfg.dt_s))
    for i in range(steps):
        t_s = i * cfg.dt_s
        now_ms = t_s * 1000.0

        # 1. Step traffic world & sample environment
        traffic.step(t_s, cfg.dt_s)
        env = env_model.sample(t_s, ego_x, ego_y, phys.v_m_s, mass_kg=mass_props.total_mass_kg)
        params.internal_r_ohm = env.effective_pack_r_ohm
        params.rho = env.air_density_kg_m3

        min_mu = min(min_mu, env.road_mu)
        pv_samples_w.append(env.pv_net_w)
        hvac_samples_kw.append(env.hvac_load_kw)
        cam_vis_samples.append(env.camera_visibility)
        radar_atten_samples.append(env.radar_attenuation)
        pack_r_samples_ohm.append(env.effective_pack_r_ohm)
        max_wind_drag_delta_n = max(max_wind_drag_delta_n, abs(env.wind.drag_delta_n))

        if env.pothole.active:
            pothole_hits += 1
            max_pothole_g = max(max_pothole_g, abs(env.pothole.vertical_accel_g))
            phys.v_m_s = max(0.0, phys.v_m_s - env.pothole.speed_loss_m_s)

        # 2. Fault injections
        doors_latched = cfg.door_open_at_s is None or t_s < cfg.door_open_at_s
        brake_fade_active = cfg.brake_fade_at_s is not None and t_s >= cfg.brake_fade_at_s
        if brake_fade_active:
            brake_fade_active_seen = True
        bms_spike_active = cfg.bms_thermal_spike_at_s is not None and t_s >= cfg.bms_thermal_spike_at_s

        # 3. Sensor observation (weather + occlusion + door occlusion) & tracker
        dets, true_clearance_m, indep_clear = traffic.observe_actors(
            ego_x, ego_y, ego_yaw, env, t_s, doors_latched=doors_latched, sensors_healthy=True
        )
        # Treat active red/amber traffic light ahead as a corridor boundary
        light_stop_dist = 40.0
        for lt in lights:
            if lt.state_at(t_s) in ("red", "amber"):
                gap_lt = (lt.stop_line_x_m - 2.095) - ego_x
                if -0.5 < gap_lt < light_stop_dist:
                    light_stop_dist = max(0.0, gap_lt)

        min_clearance_m = min(min_clearance_m, true_clearance_m)
        if true_clearance_m <= 0.0:
            collision = True

        tracks = tracker.update(dets, now_s=t_s, dt_s=cfg.dt_s)

        # Export sample RT-DETR/YOLOPv2/ByteTrack GT frames
        if len(gt_samples) < capture_gt_frames and i > 0 and (i % gt_stride == 0):
            gt_samples.append(traffic.export_detection_gt(ego_x, ego_y, ego_yaw, env, t_s, frame_index=i))

        # 4. Corridor planner (visible corridor bounded by best active sensor range & light stop line)
        sensor_vis_corridor = max(env.camera_max_range_m, env.radar_max_range_m)
        eff_visible_m = min(22.0, sensor_vis_corridor, max(0.0, true_clearance_m), light_stop_dist)
        cmd = plan_test_lane_cmd(
            LanePlanRequest(
                now_s=t_s,
                ego_speed_m_s=phys.v_m_s,
                lane_curvature_1_m=0.0,
                visible_corridor_m=eff_visible_m,
                inside_geofence=True,
                tracks=tracks,
            )
        )

        # Publish planner heartbeat & command through SignalBus
        seq = (seq + 1) % 256
        bus.publish(SignalSample("local_trajectory", cmd, now_ms, seq, valid=True))
        bus.publish(SignalSample("monitor_heartbeat", True, now_ms, seq, valid=True))

        # 5. BMS anomaly detection
        cell_temp_c = (
            cfg.bms_spike_temp_c
            if bms_spike_active
            else (env.ambient_temp_c + 3.0 + abs(phys.pack_i_a) * 0.04)
        )
        bms_anom, bms_reason = bms.check(
            pack_v=phys.pack_v,
            current_a=abs(phys.pack_i_a),
            cell_delta_mv=20.0 + (15.0 if bms_spike_active else 0.0),
            max_temp_c=cell_temp_c,
            soc_pct=phys.soc * 100.0,
        )
        if bms_anom:
            bms_anomaly_count += 1
            if bms_reason not in bms_anomaly_reasons:
                bms_anomaly_reasons.append(bms_reason)

        # 6. Independent non-AI safety monitor
        verdict = monitor.evaluate(
            MonitorCheckInput(
                now_ms=now_ms,
                planner_heartbeat_ms=now_ms,
                plan_timestamp_ms=cmd.stamp_s * 1000.0,
                speed_kmh=phys.v_m_s * 3.6,
                requested_speed_kmh=cmd.longitudinal.velocity_m_s * 3.6,
                requested_accel_m_s2=cmd.longitudinal.acceleration_m_s2,
                requested_steer_rad=cmd.lateral.steering_tire_angle_rad,
                requested_curvature_1_m=0.0,
                free_corridor_m=max(0.0, min(true_clearance_m, light_stop_dist)),
                inside_geofence=True,
                doors_latched=doors_latched,
                localization_uncertainty_m=0.08,
                sensors_healthy=True,
                independent_obstacle_clear=indep_clear,
            )
        )
        if verdict.veto:
            veto_count += 1
            for r in verdict.reasons:
                if r != "veto_previously_latched" and r not in veto_reasons_seen:
                    veto_reasons_seen.append(r)

        # 7. VCU state machine progression (OFF -> CHECK -> READY -> TRIAL -> STOP)
        if i == 0:
            vcu_inp = VCUStatusInputs(key_on=True, authenticated_enable=True, brake_active=True, gear="N")
        elif i == 1:
            vcu_inp = VCUStatusInputs(
                key_on=True,
                authenticated_enable=True,
                brake_active=True,
                gear="N",
                doors_latched=doors_latched,
                bms_ready=not bms_anom,
            )
        else:
            vcu_inp = VCUStatusInputs(
                key_on=True,
                authenticated_enable=True,
                brake_active=False,
                rocker_neutral=True,
                rocker_valid=True,
                doors_latched=doors_latched,
                gear="D",
                request_trial=True,
                trial_confirm=True,
                mapped_lane_ok=True,
                localization_ok=True,
                sensors_ok=True,
                safety_monitor_ok=True,
                reserve_power_ok=True,
                bms_ready=not bms_anom,
                inverter_ready=True,
                isolation_ok=True,
                fault_active=bms_anom,
                veto_active=verdict.veto,
                speed_kmh=phys.v_m_s * 3.6,
            )
        st_vcu = vcu.step(vcu_inp)
        if st_vcu.value not in states_visited:
            states_visited.append(st_vcu.value)

        # 8. Hand control plausibility validator + torque controller + physics plant
        accel_cmd = cmd.longitudinal.acceleration_m_s2
        if verdict.veto or st_vcu != VehicleState.TRIAL:
            rocker_val = 0.0
            brake_val = 1.0 if phys.v_m_s > 0.02 else 0.0
        elif accel_cmd >= 0.0:
            rocker_val = min(1.0, accel_cmd / 1.2)
            brake_val = 0.0
        else:
            rocker_val = 0.0
            brake_val = min(1.0, -accel_cmd / 1.8)

        hc = input_val.evaluate(
            DriverInputRaw(
                rocker_a=rocker_val,
                rocker_b=rocker_val,
                brake_paddle=brake_val,
                brake_switch=(brake_val > 0.25),
                timestamp_ms=now_ms,
                age_ms=2.0,
            )
        )

        # Torque command via TorqueController (only when VCU enables drive and no veto)
        motor_torque_nm = torque_ctrl.compute(
            drive_demand=hc.drive_demand,
            gear="D" if st_vcu == VehicleState.TRIAL else "N",
            speed_kmh=phys.v_m_s * 3.6,
            mode="normal",
            drive_enabled=(vcu.drive_enabled and not verdict.veto),
            brake_active=hc.brake_active,
            automation_active=vcu.automation_enabled,
            bms_discharge_limit_nm=0.0 if bms_anom else 55.0,
            bms_charge_limit_nm=15.0,
            motor_temp_c=phys.motor_temp_c,
            rear_slip_ratio=0.02,
            dt_s=cfg.dt_s,
        )

        # Effective friction braking limited by road mu AND brake fade fault
        max_tire_decel = env.road_mu * G_M_S2 * 0.88
        fade_mult = cfg.brake_fade_factor if brake_fade_active else 1.0
        if verdict.veto or st_vcu == VehicleState.STOP or bms_anom:
            req_brake_decel = max_tire_decel * fade_mult
        else:
            req_brake_decel = min(max_tire_decel, max(0.0, hc.brake_demand * 2.8)) * fade_mult

        # Aux power = base LV electronics (~0.32 kW) + live environment HVAC load (0..1.5 kW)
        aux_kw = 0.32 + env.hvac_load_kw

        # Add equivalent headwind/crosswind grade term for wind drag delta
        wind_grade_eq = (env.wind.drag_delta_n / max(100.0, mass_props.total_mass_kg * G_M_S2)) * 100.0
        step_physics(
            phys,
            params,
            motor_torque_nm=motor_torque_nm,
            friction_brake_decel_m_s2=req_brake_decel,
            grade_pct=env.road_grade_pct + wind_grade_eq,
            aux_kw=aux_kw,
            solar_w=env.pv_net_w,
            dt_s=cfg.dt_s,
            regen_allowed=(env.road_mu >= 0.35 and not bms_anom),
        )

        # Update world pose from bicycle kinematics (+ tiny crosswind lateral perturbation indicator)
        steer = max(-0.628, min(0.628, cmd.lateral.steering_tire_angle_rad))
        yaw_rate = (phys.v_m_s / WHEELBASE_M) * math.tan(steer) + env.wind.yaw_rate_disturb_rad_s * 0.02
        lat_accel_m_s2 = phys.v_m_s * yaw_rate + (env.wind.lateral_force_n / mass_props.total_mass_kg) * 0.15
        ego_x = phys.x_m
        max_speed_kmh = max(max_speed_kmh, phys.v_m_s * 3.6)

        dyn_loads = compute_dynamic_axle_loads(mass_props, phys.a_m_s2, lat_accel_m_s2)
        max_rollover_ratio = max(max_rollover_ratio, dyn_loads.rollover_ratio)

        # 9. Black-box ring buffer & fault snapshots
        frame = {
            "t": round(t_s, 2),
            "x": round(ego_x, 2),
            "y": round(ego_y, 2),
            "kmh": round(phys.v_m_s * 3.6, 2),
            "vcu": st_vcu.value,
            "veto": int(verdict.veto),
            "mu": env.road_mu,
            "pv_w": env.pv_net_w,
            "hvac_kw": env.hvac_load_kw,
            "cam_vis": env.camera_visibility,
            "bms_anom": int(bms_anom),
            "cell_temp_c": round(cell_temp_c, 1),
            "pothole_g": env.pothole.vertical_accel_g,
            "stop_m": round(stopping_distance_m(phys.v_m_s, 0.25, max(0.8, env.road_mu * G_M_S2 * 0.6), 2.0), 2),
        }
        recorder.append(frame)

        if bms_anom and not bms_snap_done:
            recorder.trigger_fault_snapshot("bms_thermal_spike")
            bms_snap_done = True
            fault_snapshots_saved += 1
        if (not doors_latched) and not door_snap_done:
            recorder.trigger_fault_snapshot("door_open_interlock")
            door_snap_done = True
            fault_snapshots_saved += 1

        if record_replay and (i % replay_stride == 0):
            replay_frames.append(
                {
                    "t": round(t_s, 2),
                    "x": round(ego_x, 2),
                    "y": round(ego_y, 2),
                    "yaw": round(ego_yaw, 3),
                    "kmh": round(phys.v_m_s * 3.6, 2),
                    "vcu": st_vcu.value,
                    "veto": int(verdict.veto),
                    "mu": round(env.road_mu, 2),
                    "pv": round(env.pv_net_w, 1),
                    "vis": round(env.camera_visibility, 2),
                    "soc": round(phys.soc * 100.0, 2),
                    "pothole_g": round(env.pothole.vertical_accel_g, 1),
                    "door_open": int(not doors_latched),
                    "bms_anom": int(bms_anom),
                    "lights": [lt.state_at(t_s) for lt in lights],
                    "actors": [
                        [a.track_id, a.actor_type, round(a.x_m, 2), round(a.y_m, 2), round(a.yaw_rad, 2)]
                        for a in actors
                        if a.active
                    ],
                }
            )

    avg_pv_w = sum(pv_samples_w) / max(1, len(pv_samples_w))
    avg_hvac_kw = sum(hvac_samples_kw) / max(1, len(hvac_samples_kw))
    avg_cam_vis = sum(cam_vis_samples) / max(1, len(cam_vis_samples))
    avg_radar_atten = sum(radar_atten_samples) / max(1, len(radar_atten_samples))
    avg_pack_r = sum(pack_r_samples_ohm) / max(1, len(pack_r_samples_ohm))
    end_speed_kmh = phys.v_m_s * 3.6

    # Pass criteria: always 0 collisions + speed envelope respected + fault scenarios catch faults
    base_ok = (not collision) and max_speed_kmh <= 10.2
    if cfg.name == "fault_stress_test":
        passed = base_ok and bms_anomaly_count > 0 and veto_count > 0 and pothole_hits > 0 and end_speed_kmh < 0.2
    elif cfg.name in ("heavy_rain_okada_cutin", "night_glare_pedestrian"):
        passed = base_ok and min_clearance_m > 0.0
    else:
        passed = base_ok

    summary = {
        "preset": cfg.name,
        "description": cfg.description,
        "weather_preset": cfg.weather_preset,
        "passed": passed,
        "collision": collision,
        "duration_s": cfg.duration_s,
        "distance_m": round(ego_x, 2),
        "max_speed_kmh": round(max_speed_kmh, 2),
        "end_speed_kmh": round(end_speed_kmh, 2),
        "min_bumper_clearance_m": round(min_clearance_m if min_clearance_m < 900.0 else 40.0, 2),
        "min_road_mu": round(min_mu, 3),
        "avg_pv_net_w": round(avg_pv_w, 2),
        "avg_hvac_load_kw": round(avg_hvac_kw, 3),
        "avg_pack_r_ohm": round(avg_pack_r, 5),
        "avg_camera_visibility": round(avg_cam_vis, 3),
        "avg_radar_attenuation": round(avg_radar_atten, 3),
        "max_wind_drag_delta_n": round(max_wind_drag_delta_n, 2),
        "mass_kg": mass_props.total_mass_kg,
        "cg_y_m": mass_props.cg_y_m,
        "static_front_share_pct": mass_props.front_share_pct,
        "static_rear_share_pct": mass_props.rear_share_pct,
        "ssf_nominal": mass_props.ssf_nominal,
        "ssf_effective_min": mass_props.ssf_effective_min,
        "max_rollover_ratio": round(max_rollover_ratio, 4),
        "pothole_hits": pothole_hits,
        "max_pothole_g": round(max_pothole_g, 2),
        "brake_fade_active_seen": brake_fade_active_seen,
        "veto_count": veto_count,
        "veto_reasons": veto_reasons_seen,
        "bms_anomaly_count": bms_anomaly_count,
        "bms_anomaly_reasons": bms_anomaly_reasons,
        "fault_snapshots_saved": fault_snapshots_saved,
        "states_visited": states_visited,
        "energy_used_wh": round(phys.energy_used_wh, 2),
        "solar_in_wh": round(phys.solar_in_wh, 3),
        "end_soc_pct": round(phys.soc * 100.0, 2),
        "gt_sample_count": len(gt_samples),
    }

    replay = {
        "preset": cfg.name,
        "weather": cfg.weather_preset,
        "ambient_temp_c": env_model.preset.ambient_temp_c,
        "rain_intensity": env_model.preset.rain_intensity,
        "road_events": [asdict(e) for e in cfg.road_events],
        "light_stop_lines_m": [lt.stop_line_x_m for lt in lights],
        "frames": replay_frames,
    }
    return {"summary": summary, "replay": replay, "gt_samples": gt_samples}


def run_all_presets(
    report_path: Optional[Path] = DEFAULT_REPORT_PATH,
    replay_path: Optional[Path] = DEFAULT_REPLAY_PATH,
) -> Dict[str, Any]:
    """Execute all 5 Silver 02 world-simulation presets and export report + replay JSON."""
    bms = BMSAnomalyDetector()
    bms.fit_nominal()

    presets = build_presets()
    summaries: List[Dict[str, Any]] = []
    replays: Dict[str, Any] = {}
    sample_gt: Dict[str, Any] = {}

    for cfg in presets:
        res = run_world_preset(cfg, bms_detector=bms, record_replay=True, replay_stride=4, capture_gt_frames=2)
        summaries.append(res["summary"])
        replays[cfg.name] = res["replay"]
        if res["gt_samples"]:
            sample_gt[cfg.name] = res["gt_samples"][0]

    report = {
        "schema_version": "silver02_world_sim_report_v1",
        "total_presets": len(summaries),
        "all_passed": all(s["passed"] for s in summaries),
        "total_collisions": sum(1 for s in summaries if s["collision"]),
        "presets": summaries,
        "sample_rtdetr_gt": sample_gt,
    }
    replay_bundle = {
        "schema_version": "silver02_world_sim_replay_v1",
        "vehicle_dims_m": {"length": 2.50, "width": 1.50, "height": 1.65, "wheelbase": 1.69, "front_overhang": 2.095},
        "presets": replays,
    }

    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if replay_path is not None:
        replay_path.parent.mkdir(parents=True, exist_ok=True)
        # Compact separators keep replay JSON lean for browser loading
        replay_path.write_text(json.dumps(replay_bundle, separators=(",", ":")), encoding="utf-8")

    return report


if __name__ == "__main__":
    report = run_all_presets()
    for s in report["presets"]:
        tag = "PASS" if s["passed"] else "FAIL"
        print(
            f"[{tag}] {s['preset']:26s} dist={s['distance_m']:5.1f}m max={s['max_speed_kmh']:4.1f}km/h "
            f"clr={s['min_bumper_clearance_m']:5.2f}m mu={s['min_road_mu']:.2f} pv={s['avg_pv_net_w']:5.1f}W "
            f"vetoes={s['veto_count']:3d} bms={s['bms_anomaly_count']:3d} col={int(s['collision'])}"
        )
    print(f"All passed: {report['all_passed']} | Total collisions: {report['total_collisions']}")
    print(f"Report: {DEFAULT_REPORT_PATH}")
    print(f"Replay: {DEFAULT_REPLAY_PATH} ({DEFAULT_REPLAY_PATH.stat().st_size / 1024.0:.1f} KB)")
