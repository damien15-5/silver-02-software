"""Closed-loop Silver 02 longitudinal, battery, solar, and stopping physics simulator."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class VehicleParams:
    mass_kg: float = 742.0
    crr: float = 0.015
    rho: float = 1.20
    cda: float = 0.72
    wheel_radius_m: float = 0.275
    wheelbase_m: float = 1.690
    gear_ratio: float = 10.0
    gear_eff: float = 0.94
    motor_inv_eff: float = 0.88
    max_shaft_kw: float = 12.0
    cont_shaft_kw: float = 8.0
    max_motor_torque_nm: float = 55.0
    usable_energy_wh: float = 6789.12
    nominal_v: float = 102.4
    capacity_ah: float = 78.0
    internal_r_ohm: float = 0.020
    max_manual_speed_m_s: float = 45.0 / 3.6
    max_trial_speed_m_s: float = 10.0 / 3.6
    max_reverse_speed_m_s: float = 8.0 / 3.6
    wet_mu: float = 0.35
    rear_load_frac: float = 379.89 / 742.0
    g: float = 9.81


@dataclass
class SimState:
    t_s: float = 0.0
    x_m: float = 0.0
    v_m_s: float = 0.0
    a_m_s2: float = 0.0
    soc: float = 1.0
    energy_used_wh: float = 0.0
    energy_regen_wh: float = 0.0
    solar_in_wh: float = 0.0
    pack_v: float = 102.4
    pack_i_a: float = 0.0
    motor_temp_c: float = 35.0
    history: List[Dict[str, float]] = field(default_factory=list)


def stopping_distance_m(speed_m_s: float, delay_s: float, decel_m_s2: float, buffer_m: float = 0.0) -> float:
    """E14 stopping distance model: d = v*t + v^2/(2*a) + buffer."""
    v = max(0.0, abs(speed_m_s))
    if decel_m_s2 <= 0:
        return math.inf
    return v * delay_s + (v * v) / (2.0 * decel_m_s2) + buffer_m


def max_speed_for_corridor_m_s(clear_corridor_m: float, delay_s: float, decel_m_s2: float, buffer_m: float = 2.0) -> float:
    """Invert E14 stopping equation to compute the safe speed cap for a verified free corridor."""
    avail = clear_corridor_m - buffer_m
    if avail <= 0.0 or decel_m_s2 <= 0.0:
        return 0.0
    # Solve v^2 / (2a) + t*v - avail = 0
    return decel_m_s2 * (-delay_s + math.sqrt(delay_s * delay_s + 2.0 * avail / decel_m_s2))


def max_speed_for_curvature_m_s(curvature_1_m: float, lat_accel_limit_m_s2: float = 1.5) -> float:
    """E08/E14 curvature speed cap: v <= sqrt(a_lat / |kappa|)."""
    k = abs(curvature_1_m)
    if k < 1e-6:
        return math.inf
    return math.sqrt(lat_accel_limit_m_s2 / k)


def bicycle_steer_rad(curvature_1_m: float, wheelbase_m: float = 1.690) -> float:
    """E14 bicycle model: delta = atan(L * kappa)."""
    return math.atan(wheelbase_m * curvature_1_m)


def motor_available_torque_nm(motor_rpm: float, peak_power_kw: float, max_torque_nm: float) -> float:
    omega = max(0.0, abs(motor_rpm)) * 2.0 * math.pi / 60.0
    if omega < 1e-3:
        return max_torque_nm
    return min(max_torque_nm, peak_power_kw * 1000.0 / omega)


def step_physics(
    state: SimState,
    params: VehicleParams,
    motor_torque_nm: float,
    friction_brake_decel_m_s2: float,
    grade_pct: float,
    aux_kw: float,
    solar_w: float,
    dt_s: float,
    regen_allowed: bool = True,
) -> SimState:
    """Advance Silver 02 longitudinal and electrical dynamics by dt_s."""
    s = grade_pct / 100.0
    theta = math.atan(s)

    # Cap motor torque by speed-dependent power curve
    wheel_rpm = state.v_m_s * 60.0 / (2.0 * math.pi * params.wheel_radius_m)
    motor_rpm = wheel_rpm * params.gear_ratio
    t_avail = motor_available_torque_nm(motor_rpm, params.max_shaft_kw, params.max_motor_torque_nm)
    t_cmd = max(-t_avail, min(t_avail, motor_torque_nm))

    # Resistive forces
    f_roll = params.mass_kg * params.g * params.crr * math.cos(theta) * (1.0 if state.v_m_s > 0.01 else (-1.0 if state.v_m_s < -0.01 else 0.0))
    f_grade = params.mass_kg * params.g * math.sin(theta)
    f_aero = 0.5 * params.rho * params.cda * state.v_m_s * abs(state.v_m_s)

    # Wheel traction / regen force
    if t_cmd >= 0:
        f_motor = t_cmd * params.gear_ratio * params.gear_eff / params.wheel_radius_m
    else:
        f_motor = (t_cmd * params.gear_ratio / params.gear_eff / params.wheel_radius_m) if regen_allowed else 0.0

    # Friction braking opposes motion
    brake_force_mag = max(0.0, friction_brake_decel_m_s2) * params.mass_kg
    if state.v_m_s > 0.02:
        f_brake = -brake_force_mag
    elif state.v_m_s < -0.02:
        f_brake = brake_force_mag
    else:
        f_brake = 0.0

    f_net = f_motor + f_brake - f_roll - f_grade - f_aero
    # If nearly stopped and brake/roll hold against motor, stay stopped
    if abs(state.v_m_s) <= 0.02 and abs(f_motor - f_grade) <= (brake_force_mag + params.mass_kg * params.g * params.crr):
        accel = 0.0
        v_next = 0.0
    else:
        accel = f_net / params.mass_kg
        v_next = state.v_m_s + accel * dt_s
        # Prevent brake overshoot past zero
        if friction_brake_decel_m_s2 > 0 and state.v_m_s * v_next < 0:
            v_next = 0.0

    # Electrical power balance
    mech_kw = (t_cmd * (motor_rpm * 2.0 * math.pi / 60.0)) / 1000.0
    if mech_kw >= 0:
        elec_drive_kw = mech_kw / (params.gear_eff * params.motor_inv_eff)
        regen_kw = 0.0
    else:
        if regen_allowed:
            elec_drive_kw = mech_kw * params.gear_eff * params.motor_inv_eff
            regen_kw = -elec_drive_kw
        else:
            elec_drive_kw = 0.0
            regen_kw = 0.0

    net_dc_kw = elec_drive_kw + aux_kw - (solar_w / 1000.0)
    # Simple voltage sag model
    v_oc = params.nominal_v * (0.90 + 0.14 * state.soc)
    # Approximate current using open-circuit voltage bounded above min corner
    pack_i = (net_dc_kw * 1000.0) / max(80.0, v_oc)
    pack_v = max(80.0, v_oc - pack_i * params.internal_r_ohm)

    d_wh = net_dc_kw * 1000.0 * dt_s / 3600.0
    state.t_s += dt_s
    state.x_m += 0.5 * (state.v_m_s + v_next) * dt_s
    state.v_m_s = v_next
    state.a_m_s2 = accel
    state.energy_used_wh += max(0.0, (elec_drive_kw + aux_kw) * 1000.0 * dt_s / 3600.0)
    state.energy_regen_wh += regen_kw * 1000.0 * dt_s / 3600.0
    state.solar_in_wh += solar_w * dt_s / 3600.0
    state.soc = max(0.0, min(1.0, state.soc - d_wh / params.usable_energy_wh))
    state.pack_v = pack_v
    state.pack_i_a = pack_i

    # Very lightweight thermal rise model (ambient 32°C Lagos)
    loss_w = abs(elec_drive_kw - mech_kw) * 1000.0
    ambient_c = 32.0
    state.motor_temp_c += ((loss_w * 0.015) - 0.08 * (state.motor_temp_c - ambient_c)) * dt_s * 0.05

    state.history.append({
        "t_s": round(state.t_s, 3),
        "x_m": round(state.x_m, 3),
        "v_kmh": round(state.v_m_s * 3.6, 3),
        "a_m_s2": round(state.a_m_s2, 3),
        "soc": round(state.soc, 5),
        "pack_v": round(state.pack_v, 2),
        "pack_i_a": round(state.pack_i_a, 2),
        "motor_temp_c": round(state.motor_temp_c, 2),
    })
    return state


def run_synthetic_lagos_cycle(
    speed_targets_kmh: List[Tuple[float, float]],
    grade_pct: float = 0.0,
    aux_kw: float = 1.5,
    solar_w: float = 60.0,
    dt_s: float = 0.1,
    params: VehicleParams | None = None,
) -> Dict[str, float]:
    """Run a proportional speed-tracking drive cycle for energy/range validation.

    speed_targets_kmh: list of (duration_s, target_kmh) segments.
    """
    p = params or VehicleParams()
    st = SimState(soc=1.0)
    for dur_s, target_kmh in speed_targets_kmh:
        steps = max(1, int(round(dur_s / dt_s)))
        target_v = target_kmh / 3.6
        for _ in range(steps):
            err = target_v - st.v_m_s
            if target_kmh == 0.0 and st.v_m_s < 0.2:
                tq = 0.0
                brk = 1.5
            elif err >= 0:
                tq = min(p.max_motor_torque_nm, max(0.0, err * 18.0 + 5.2))
                brk = 0.0
            else:
                tq = max(-15.0, err * 12.0)
                brk = max(0.0, min(3.0, -err * 0.8))
            step_physics(st, p, tq, brk, grade_pct, aux_kw, solar_w, dt_s)

    dist_km = max(1e-6, st.x_m / 1000.0)
    net_wh = st.energy_used_wh - st.energy_regen_wh - st.solar_in_wh
    wh_per_km = net_wh / dist_km
    est_range_km = p.usable_energy_wh / max(1.0, wh_per_km)
    return {
        "duration_s": round(st.t_s, 1),
        "distance_km": round(dist_km, 3),
        "energy_used_wh": round(st.energy_used_wh, 2),
        "energy_regen_wh": round(st.energy_regen_wh, 2),
        "solar_in_wh": round(st.solar_in_wh, 2),
        "net_wh": round(net_wh, 2),
        "wh_per_km": round(wh_per_km, 2),
        "estimated_range_km": round(est_range_km, 2),
        "end_soc": round(st.soc, 4),
        "peak_motor_temp_c": round(max(h["motor_temp_c"] for h in st.history), 2),
    }
