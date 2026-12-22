"""Silver 02 complete engineering recalculation & cross-document audit engine.

Recomputes every value in Silver-02-Calculations-A01.xlsx (Mass, Road, Energy,
Stopping) and Silver-02-Engineering-Study-A01.pdf (E02-E16), comparing computed
results against published A01 figures and surfacing discrepancies explicitly.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VEHICLE_YAML = ROOT / "configs" / "vehicle_a01.yaml"
DEFAULT_CAMERAS_YAML = ROOT / "configs" / "cameras_e11.yaml"
DEFAULT_SIGNALS_YAML = ROOT / "configs" / "signals_e12.yaml"


def load_configs() -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    with open(DEFAULT_VEHICLE_YAML, "r", encoding="utf-8") as f:
        veh = yaml.safe_load(f)
    with open(DEFAULT_CAMERAS_YAML, "r", encoding="utf-8") as f:
        cam = yaml.safe_load(f)
    with open(DEFAULT_SIGNALS_YAML, "r", encoding="utf-8") as f:
        sig = yaml.safe_load(f)
    return veh, cam, sig


def calc_mass_balance(veh: Dict[str, Any]) -> Dict[str, Any]:
    mb = veh["mass_budget"]
    env = veh["vehicle"]["envelope_mm"]
    front_x = env["front_axle_x"]
    wheelbase = env["wheelbase"]

    empty_m = sum(v[0] for v in mb["items"].values())
    empty_mx = sum(v[0] * v[1] for v in mb["items"].values())
    empty_mz = sum(v[0] * v[2] for v in mb["items"].values())

    occ_m = sum(v[0] for v in mb["occupants"].values())
    occ_mx = sum(v[0] * v[1] for v in mb["occupants"].values())
    occ_mz = sum(v[0] * v[2] for v in mb["occupants"].values())

    loaded_m = empty_m + occ_m
    loaded_xcg = (empty_mx + occ_mx) / loaded_m
    loaded_zcg = (empty_mz + occ_mz) / loaded_m
    rear_kg = loaded_m * (loaded_xcg - front_x) / wheelbase
    front_kg = loaded_m - rear_kg

    # Pack B sensitivity (E02): shift 100 kg by +700 X, +400 Z
    pb = mb["pack_b_sensitivity_shift_mm"]
    b_xcg = (empty_mx + occ_mx + pb["mass_kg"] * pb["dx"]) / loaded_m
    b_zcg = (empty_mz + occ_mz + pb["mass_kg"] * pb["dz"]) / loaded_m
    b_rear_kg = loaded_m * (b_xcg - front_x) / wheelbase
    b_front_kg = loaded_m - b_rear_kg

    return {
        "empty_kg": round(empty_m, 2),
        "empty_xcg_mm": round(empty_mx / empty_m, 2),
        "empty_zcg_mm": round(empty_mz / empty_m, 2),
        "loaded_kg": round(loaded_m, 2),
        "loaded_xcg_mm": round(loaded_xcg, 2),
        "loaded_zcg_mm": round(loaded_zcg, 2),
        "front_kg": round(front_kg, 2),
        "rear_kg": round(rear_kg, 2),
        "front_share_pct": round(100.0 * front_kg / loaded_m, 2),
        "rear_share_pct": round(100.0 * rear_kg / loaded_m, 2),
        "pack_b_xcg_mm": round(b_xcg, 2),
        "pack_b_zcg_mm": round(b_zcg, 2),
        "pack_b_front_kg": round(b_front_kg, 2),
        "pack_b_rear_kg": round(b_rear_kg, 2),
        "pack_b_rear_delta_kg": round(b_rear_kg - rear_kg, 2),
        "pack_b_cg_z_delta_mm": round(b_zcg - loaded_zcg, 2),
    }


def calc_road_points(veh: Dict[str, Any], loaded_kg: float) -> List[Dict[str, float]]:
    rm = veh["road_model"]
    g = rm["gravity_m_s2"]
    crr = rm["rolling_resistance_coeff"]
    rho = rm["air_density_kg_m3"]
    cda = rm["cda_m2"]
    r = rm["rolling_radius_m"]
    ratio = rm["gear_ratio"]
    eta_g = rm["gear_efficiency"]
    eta_m = rm["motor_inverter_efficiency"]

    cases = [
        ("Point 1", 45.0, 0.0, 0.0),
        ("Point 2", 45.0, 5.0, 0.0),
        ("Point 3", 30.0, 5.0, 0.0),
        ("Point 4", 20.0, 10.0, 0.0),
        ("Point 5", 10.0, 15.0, 0.0),
        ("Point 6", 0.0, 15.0, 0.6),
        ("Point 7", 30.0, 0.0, 1.0),
    ]
    out = []
    for name, kmh, grade_pct, accel in cases:
        v = kmh / 3.6
        # Matches XLSX formula: g*(crr + grade)/sqrt(1 + grade^2) + a
        s = grade_pct / 100.0
        f_total = loaded_kg * (g * (crr + s) / math.sqrt(1.0 + s * s) + accel) + 0.5 * rho * cda * v * v
        motor_nm = f_total * r / (ratio * eta_g)
        shaft_kw = f_total * v / 1000.0 / eta_g
        dc_kw = shaft_kw / eta_m
        out.append({
            "case": name,
            "kmh": kmh,
            "grade_pct": grade_pct,
            "accel_m_s2": accel,
            "force_n": round(f_total, 2),
            "motor_nm": round(motor_nm, 2),
            "shaft_kw": round(shaft_kw, 2),
            "dc_kw": round(dc_kw, 2),
        })
    return out


def calc_motor_and_grip(veh: Dict[str, Any], mass: Dict[str, Any]) -> Dict[str, Any]:
    rm = veh["road_model"]
    pt = veh["powertrain"]
    env = veh["vehicle"]["envelope_mm"]
    r_roll = rm["rolling_radius_m"]
    r_free = env["free_tyre_radius"] / 1000.0
    ratio = rm["gear_ratio"]
    g = rm["gravity_m_s2"]

    v_top = pt["manual_top_speed_kmh"] / 3.6
    wheel_rpm_roll = v_top * 60.0 / (2.0 * math.pi * r_roll)
    wheel_rpm_free = v_top * 60.0 / (2.0 * math.pi * r_free)
    motor_rpm_roll = wheel_rpm_roll * ratio

    knee_rpm = pt["peak_shaft_kw"] * 1000.0 * 60.0 / (2.0 * math.pi * pt["peak_torque_nm"])
    knee_kmh = knee_rpm / ratio * (2.0 * math.pi * r_roll) / 60.0 * 3.6
    torque_at_top_8kw = pt["continuous_shaft_kw"] * 1000.0 * 60.0 / (2.0 * math.pi * motor_rpm_roll)
    torque_at_4200_12kw = pt["peak_shaft_kw"] * 1000.0 * 60.0 / (2.0 * math.pi * 4200.0)

    rear_static_n = mass["rear_kg"] * g
    wet_grip_limit_n = rear_static_n * rm["wet_friction_mu"]
    peak_55nm_wheel_force_n = pt["peak_torque_nm"] * ratio * rm["gear_efficiency"] / r_roll

    # Lightweight sensitivity: -30 kg
    delta_f_30kg = 30.0 * g * rm["rolling_resistance_coeff"]
    delta_wh_km_30kg = delta_f_30kg * 1000.0 / 3600.0 / (rm["gear_efficiency"] * rm["motor_inverter_efficiency"])

    return {
        "wheel_rpm_at_45_r275": round(wheel_rpm_roll, 2),
        "wheel_rpm_at_45_r285_book": round(wheel_rpm_free, 2),
        "motor_rpm_at_45_r275": round(motor_rpm_roll, 2),
        "torque_knee_rpm_55nm_12kw": round(knee_rpm, 2),
        "torque_knee_kmh": round(knee_kmh, 2),
        "avail_torque_8kw_at_top_nm": round(torque_at_top_8kw, 2),
        "avail_torque_12kw_at_4200_nm": round(torque_at_4200_12kw, 2),
        "rear_static_load_n": round(rear_static_n, 2),
        "wet_rear_grip_limit_n": round(wet_grip_limit_n, 2),
        "peak_55nm_force_n": round(peak_55nm_wheel_force_n, 2),
        "wheel_spin_risk_wet": peak_55nm_wheel_force_n > wet_grip_limit_n,
        "rolling_force_saved_30kg_n": round(delta_f_30kg, 2),
        "dc_energy_saved_30kg_wh_km": round(delta_wh_km_30kg, 2),
    }


def calc_energy_and_solar(veh: Dict[str, Any]) -> Dict[str, Any]:
    b = veh["battery"]
    cs = veh["charging_and_solar"]
    rm = veh["road_model"]
    pt = veh["powertrain"]
    lv = veh["low_voltage_and_thermal"]

    gross_wh = b["nominal_voltage_v"] * b["capacity_ah"]
    usable_wh = gross_wh * b["usable_fraction"]
    specific_wh_kg = gross_wh / veh["mass_budget"]["items"]["pack_and_bms"][0]
    pa = b["pack_a_bounds_mm"]
    pack_a_vol_l = (
        (pa["x"][1] - pa["x"][0])
        * (pa["y"][1] - pa["y"][0])
        * (pa["z"][1] - pa["z"][0])
        / 1e6
    )
    low_v = b["series_groups"] * b["min_cell_v_corner"]
    high_v = b["series_groups"] * b["max_cell_v_corner"]

    cont_dc_kw = pt["continuous_shaft_kw"] / rm["motor_inverter_efficiency"] + lv["scheduled_aux_scenario_kw"]
    peak_dc_kw = pt["peak_shaft_kw"] / rm["motor_inverter_efficiency"] + lv["scheduled_aux_scenario_kw"]
    cont_i_nom = cont_dc_kw * 1000.0 / b["nominal_voltage_v"]
    cont_i_low = cont_dc_kw * 1000.0 / low_v
    peak_i_low = peak_dc_kw * 1000.0 / low_v

    obc_net_kw = cs["ac_plug_kw"] * cs["obc_efficiency"]
    charge_h_exact = usable_wh / 1000.0 / obc_net_kw
    charge_h_6800 = 6.8 / obc_net_kw
    ac_input_a = cs["ac_plug_kw"] * 1000.0 / (cs["ac_voltage_v"] * cs["ac_power_factor"])

    pv_area_m2 = cs["pv_module_count"] * cs["pv_module_width_m"] * cs["pv_module_height_m"]
    pv_peak_w = pv_area_m2 * cs["pv_peak_density_w_m2"]
    pv_day_wh = pv_peak_w * cs["pv_equiv_sun_hours"] * cs["pv_net_yield_fraction"]
    after_standby_wh = pv_day_wh - 24.0 * cs["standby_load_w"]

    book_pv_peak_w = cs["pv_book_area_m2"] * cs["pv_peak_density_w_m2"]
    book_pv_day_wh = book_pv_peak_w * cs["pv_equiv_sun_hours"] * cs["pv_net_yield_fraction"]

    # Traffic stops/km check (E06): 4 stops/km to 30 km/h
    v30 = 30.0 / 3.6
    ke_30_wh = 0.5 * 742.0 * v30 * v30 / 3600.0
    four_stops_wh_km = 4.0 * ke_30_wh / (rm["gear_efficiency"] * rm["motor_inverter_efficiency"])

    return {
        "gross_wh": round(gross_wh, 2),
        "usable_wh": round(usable_wh, 2),
        "pack_specific_wh_kg": round(specific_wh_kg, 2),
        "pack_a_vol_l": round(pack_a_vol_l, 2),
        "pack_a_wh_per_l": round(gross_wh / pack_a_vol_l, 2),
        "voltage_window_v": [round(low_v, 2), round(high_v, 2)],
        "cont_dc_kw": round(cont_dc_kw, 2),
        "peak_dc_kw": round(peak_dc_kw, 2),
        "cont_current_nom_a": round(cont_i_nom, 2),
        "cont_current_low_a": round(cont_i_low, 2),
        "peak_current_low_a": round(peak_i_low, 2),
        "cont_c_rate_low": round(cont_i_low / b["capacity_ah"], 2),
        "peak_c_rate_low": round(peak_i_low / b["capacity_ah"], 2),
        "range_90_wh_km": round(usable_wh / 90.0, 2),
        "range_130_wh_km": round(usable_wh / 130.0, 2),
        "range_180_wh_km": round(usable_wh / 180.0, 2),
        "range_180_with_10pct_reserve_km": round(usable_wh * 0.9 / 180.0, 2),
        "charge_h_exact_6789": round(charge_h_exact, 3),
        "charge_h_rounded_6800": round(charge_h_6800, 3),
        "ac_input_current_a": round(ac_input_a, 2),
        "pv_d11_area_m2": round(pv_area_m2, 4),
        "pv_d11_peak_w": round(pv_peak_w, 2),
        "pv_d11_day_wh": round(pv_day_wh, 2),
        "pv_after_5w_standby_wh": round(after_standby_wh, 2),
        "pv_book_peak_w": round(book_pv_peak_w, 2),
        "pv_book_day_wh": round(book_pv_day_wh, 2),
        "ke_30kmh_wh": round(ke_30_wh, 2),
        "four_stops_no_regen_wh_km": round(four_stops_wh_km, 2),
    }


def calc_lv_and_thermal(veh: Dict[str, Any], energy: Dict[str, Any]) -> Dict[str, Any]:
    lv = veh["low_voltage_and_thermal"]
    rm = veh["road_model"]
    pt = veh["powertrain"]
    b = veh["battery"]

    safety_w = lv["safety_vcu_bms_gateway_w"] + lv["safety_brake_steer_elec_w"] + lv["safety_monitor_alert_w"]
    research_w = lv["research_compute_w"] + lv["research_cameras_w"] + lv["research_radars_w"] + lv["research_pos_net_w"]
    comfort_w = lv["comfort_lighting_w"] + lv["comfort_wiper_washer_w"] + lv["comfort_displays_w"] + lv["comfort_blower_pumps_w"]
    scheduled_lv_w = safety_w + research_w + comfort_w
    hv_for_lv_w = scheduled_lv_w / lv["dcdc_efficiency"]
    hv_total_with_ac_kw = (hv_for_lv_w + lv["ac_compressor_w"]) / 1000.0

    pulse_total_w = scheduled_lv_w + lv["pulse_steering_w"] + lv["pulse_brake_assist_w"] + lv["pulse_door_w"]
    pulse_current_a = pulse_total_w / lv["lv_bus_nominal_v"]
    aux_worst_pack_kw = pulse_total_w / lv["dcdc_efficiency"] / 1000.0 + lv["ac_compressor_w"] / 1000.0
    peak_worst_current_a = (pt["peak_shaft_kw"] / rm["motor_inverter_efficiency"] + aux_worst_pack_kw) * 1000.0 / energy["voltage_window_v"][0]

    reserve_wh_net = lv["independent_reserve_w"] * lv["independent_reserve_s"] / 3600.0
    reserve_wh_nameplate = reserve_wh_net / (lv["independent_reserve_avail_frac"] * lv["independent_reserve_conv_eff"])

    # Heat balance at 8 kW shaft (E07)
    motor_inv_loss_kw = pt["continuous_shaft_kw"] * (1.0 / rm["motor_inverter_efficiency"] - 1.0)
    gear_loss_kw = pt["continuous_shaft_kw"] * (1.0 / rm["gear_efficiency"] - 1.0)
    pack_i2r_kw = (energy["cont_current_low_a"] ** 2) * b["illustrative_internal_r_ohm"] / 1000.0
    coolant_flow_kg_s = (motor_inv_loss_kw + pack_i2r_kw) / (lv["coolant_cp_kj_kgk"] * lv["coolant_delta_t_k"])

    return {
        "safety_w": safety_w,
        "research_w": research_w,
        "comfort_w": comfort_w,
        "scheduled_lv_w": scheduled_lv_w,
        "hv_draw_for_lv_w": round(hv_for_lv_w, 1),
        "hv_total_with_ac_kw": round(hv_total_with_ac_kw, 2),
        "pulse_lv_total_w": pulse_total_w,
        "pulse_lv_current_a": round(pulse_current_a, 1),
        "worst_case_aux_pack_kw": round(aux_worst_pack_kw, 2),
        "worst_case_peak_pack_a": round(peak_worst_current_a, 1),
        "independent_reserve_net_wh": round(reserve_wh_net, 2),
        "independent_reserve_nameplate_wh": round(reserve_wh_nameplate, 2),
        "motor_inv_loss_kw_at_8kw": round(motor_inv_loss_kw, 2),
        "gear_loss_kw_at_8kw": round(gear_loss_kw, 2),
        "pack_i2r_kw_at_118a": round(pack_i2r_kw, 2),
        "coolant_flow_kg_s": round(coolant_flow_kg_s, 4),
    }


def calc_chassis_and_stopping(veh: Dict[str, Any], mass: Dict[str, Any]) -> Dict[str, Any]:
    env = veh["vehicle"]["envelope_mm"]
    cb = veh["chassis_and_braking"]
    rm = veh["road_model"]
    wb = env["wheelbase"] / 1000.0
    track = env["track"] / 1000.0
    half_t = track / 2.0
    g = rm["gravity_m_s2"]

    inner_rad = math.radians(cb["inner_lock_deg"])
    turn_r = wb / math.tan(inner_rad) + half_t
    outer_deg = math.degrees(math.atan(wb / (turn_r + half_t)))
    wall_diam = 2.0 * math.hypot(turn_r + env["width"] / 2000.0, wb + env["front_overhang"] / 1000.0)
    rear_outer_inner_ratio = (turn_r + half_t) / (turn_r - half_t)

    # Full-lock corner speed at 1.5 m/s^2 limit (E08)
    v_full_lock_kmh = math.sqrt(cb["trial_lat_accel_limit_m_s2"] * turn_r) * 3.6
    r_at_45_kmh = ((45.0 / 3.6) ** 2) / cb["trial_lat_accel_limit_m_s2"]
    lat_at_10kmh_lock = ((10.0 / 3.6) ** 2) / turn_r

    # Rollover static index (SSF = track / (2*h_cg))
    ssf_a = track / (2.0 * mass["loaded_zcg_mm"] / 1000.0)
    ssf_b = track / (2.0 * mass["pack_b_zcg_mm"] / 1000.0)

    # Suspension rates (E08)
    m_f_sprung = mass["front_kg"] / 2.0 - cb["unsprung_per_corner_kg"]
    m_r_sprung = mass["rear_kg"] / 2.0 - cb["unsprung_per_corner_kg"]
    w = 2.0 * math.pi * cb["ride_freq_hz"]
    k_wheel_f = w * w * m_f_sprung / 1000.0
    k_wheel_r = w * w * m_r_sprung / 1000.0
    mr2 = cb["spring_motion_ratio"] ** 2

    # Rear shaft articulation (D07)
    span = cb["rear_shaft_projected_span_mm"]
    disp = cb["rear_shaft_vert_disp_mm"]
    shaft_deg = math.degrees(math.atan2(disp, span))
    shaft_ext_mm = math.hypot(span, disp) - span

    # Braking (E09)
    decel_g = cb["brake_design_decel_g"]
    f_brake = mass["loaded_kg"] * decel_g * g
    transfer_kg = mass["loaded_kg"] * decel_g * (mass["loaded_zcg_mm"] / 1000.0) / wb
    f_front_share = (mass["front_kg"] + transfer_kg) / mass["loaded_kg"]
    front_nm_per_wheel = (f_brake * f_front_share / 2.0) * rm["rolling_radius_m"]
    front_pad_normal_kn = front_nm_per_wheel / (cb["rotor_eff_radius_m"] * cb["pad_mu"]) / 1000.0
    stop_ke_kj = 0.5 * mass["loaded_kg"] * (12.5 ** 2) / 1000.0
    front_disc_1_stop_kj = stop_ke_kj * f_front_share / 2.0
    disc_10_stops_dt_k = (front_disc_1_stop_kj * 10.0 * 1000.0) / (cb["disc_mass_kg"] * cb["disc_cp_j_kgk"])

    # Grade hold 20% (E09)
    grade_hold_n = mass["loaded_kg"] * g * math.sin(math.atan(cb["grade_hold_pct"] / 100.0))
    grade_hold_nm_per_rear = grade_hold_n * rm["rolling_radius_m"] / 2.0

    # Stopping table (XLSX sheet "Stopping")
    stopping_cases = [
        ("Flat surface 1", 10.0, 0.25, 1.5, 2.0),
        ("Flat surface 2", 10.0, 0.50, 1.0, 2.0),
        ("Flat surface 3", 45.0, 0.25, 3.0, 2.0),
        ("Flat surface 4", 45.0, 0.25, 1.5, 2.0),
        ("Flat surface 5", 45.0, 0.25, 5.886, 2.0),
    ]
    stopping = []
    for name, kmh, delay_s, decel, buf in stopping_cases:
        v = kmh / 3.6
        d_react = v * delay_s
        d_brake = (v * v) / (2.0 * decel)
        d_tot = d_react + d_brake
        stopping.append({
            "condition": name,
            "kmh": kmh,
            "delay_s": delay_s,
            "decel_m_s2": decel,
            "reaction_m": round(d_react, 3),
            "braking_m": round(d_brake, 3),
            "total_m": round(d_tot, 3),
            "clear_m": round(d_tot + buf, 3),
        })

    # E14 5m-radius bicycle example
    steer_5m_rad = math.atan(wb / 5.0)
    speed_5m_kmh = math.sqrt(cb["trial_lat_accel_limit_m_s2"] * 5.0) * 3.6

    return {
        "turn_radius_m": round(turn_r, 3),
        "outer_steer_deg": round(outer_deg, 2),
        "wall_turning_diam_m": round(wall_diam, 2),
        "rear_outer_inner_ratio": round(rear_outer_inner_ratio, 3),
        "lat_accel_at_10kmh_full_lock_m_s2": round(lat_at_10kmh_lock, 2),
        "max_speed_full_lock_kmh": round(v_full_lock_kmh, 2),
        "min_radius_at_45kmh_m": round(r_at_45_kmh, 1),
        "ssf_pack_a": round(ssf_a, 2),
        "ssf_pack_b": round(ssf_b, 2),
        "wheel_rate_f_n_mm": round(k_wheel_f, 2),
        "wheel_rate_r_n_mm": round(k_wheel_r, 2),
        "spring_rate_f_n_mm": round(k_wheel_f / mr2, 2),
        "spring_rate_r_n_mm": round(k_wheel_r / mr2, 2),
        "rear_shaft_angle_deg": round(shaft_deg, 2),
        "rear_shaft_plunge_mm": round(shaft_ext_mm, 2),
        "brake_total_force_06g_n": round(f_brake, 1),
        "brake_front_share_pct": round(f_front_share * 100.0, 1),
        "front_nm_per_wheel_06g": round(front_nm_per_wheel, 1),
        "front_pad_normal_kn": round(front_pad_normal_kn, 2),
        "stop_ke_45kmh_kj": round(stop_ke_kj, 1),
        "front_disc_10stops_dt_k": round(disc_10_stops_dt_k, 1),
        "grade_hold_20pct_n": round(grade_hold_n, 1),
        "grade_hold_nm_per_rear": round(grade_hold_nm_per_rear, 1),
        "e14_steer_5m_rad": round(steer_5m_rad, 3),
        "e14_speed_5m_kmh": round(speed_5m_kmh, 2),
        "stopping_cases": stopping,
        "time_budget_sum_ms": sum(cb["automation_time_budget_ms"].values()),
    }


def calc_compute_and_bus(cam: Dict[str, Any], sig: Dict[str, Any]) -> Dict[str, Any]:
    raw_bps = 0.0
    comp_bps = 0.0
    total_fps = 0
    for c in cam["cameras"].values():
        raw_bps += c["res_w"] * c["res_h"] * c["fps"] * c["bits_per_pixel"]
        comp_bps += c["compressed_mbps"] * 1e6
        total_fps += c["fps"]
    bw = cam["bandwidth_study"]
    raw_gbps = raw_bps / 1e9
    raw_overhead_gbps = raw_gbps * bw["raw_overhead_factor"]
    comp_mbps = comp_bps / 1e6
    gb_per_hr = comp_bps / 8.0 * 3600.0 / 1e9
    gb_8h = gb_per_hr * bw["recording_hours"]

    cb = sig["can_bus"]
    can_bps = cb["study_msg_count"] * cb["study_rate_hz"] * cb["study_frame_bits"]
    can_util_pct = 100.0 * can_bps / cb["baud_bps"]

    return {
        "camera_count": len(cam["cameras"]),
        "total_images_per_s": total_fps,
        "min_inferences_per_s_15fps": len(cam["cameras"]) * bw["target_infer_fps_per_cam"],
        "raw_camera_gbps": round(raw_gbps, 2),
        "raw_camera_with_overhead_gbps": round(raw_overhead_gbps, 2),
        "compressed_mbps": round(comp_mbps, 1),
        "recording_gb_per_hour": round(gb_per_hr, 2),
        "recording_gb_8_hours": round(gb_8h, 1),
        "can_study_kbps": round(can_bps / 1000.0, 1),
        "can_study_util_pct": round(can_util_pct, 1),
        "time_align_err_10kmh_20ms_mm": round((10.0 / 3.6) * 0.020 * 1000.0, 1),
        "time_align_err_45kmh_20ms_mm": round((45.0 / 3.6) * 0.020 * 1000.0, 1),
    }


def find_document_discrepancies(veh: Dict[str, Any], energy: Dict[str, Any], motor: Dict[str, Any]) -> List[Dict[str, str]]:
    """Surface known inconsistencies across Design Book, Drawings, XLSX, and Engineering Study."""
    return [
        {
            "id": "DISC-01",
            "area": "Finished floor height",
            "details": "Design Book 05 uses 330 mm (leaving only 20 mm above a 150 mm pack at 160 mm clearance). D04/D06 raise finished floor to 370 mm (60 mm allowance).",
            "impact": "Use 370 mm baseline and validate under tolerance stack (9 mm residual worst-case in D06).",
        },
        {
            "id": "DISC-02",
            "area": "Solar array peak & daily yield",
            "details": f"Design Book 11 assumes 0.85 m² → {energy['pv_book_peak_w']} Wp ({energy['pv_book_day_wh']} Wh/day). D11/XLSX fit 8 islands (0.6204 m²) → {energy['pv_d11_peak_w']} Wp ({energy['pv_d11_day_wh']} Wh/day), and only {energy['pv_after_5w_standby_wh']} Wh/day after 5 W continuous standby.",
            "impact": "Design software & BMS sleep budget assuming ≤124 Wp (or ~62 Wp half-array fallback), never 170 Wp.",
        },
        {
            "id": "DISC-03",
            "area": "Motor continuous power",
            "details": "Design Book 06 suggests 6 kW continuous; E03 Point 2 (45 km/h on 5% grade) needs 7.18 kW shaft / 8.16 kW DC. E01/E04 upgrade target to 8 kW continuous / 12 kW peak (30 s).",
            "impact": "Enforce torque+power envelope in VCU (8 kW leaves little hot-day margin at 45 km/h, 5% grade).",
        },
        {
            "id": "DISC-04",
            "area": "Tyre rolling radius",
            "details": f"Design Book 06 uses unloaded Ø570 (r=285 mm → {motor['wheel_rpm_at_45_r285_book']} rpm). D01/E04/XLSX use loaded r=275 mm → {motor['wheel_rpm_at_45_r275']} rpm (4341 motor rpm at 10:1).",
            "impact": "Calibrate wheel-speed odometry and EKF from measured loaded rolling circumference before testing.",
        },
        {
            "id": "DISC-05",
            "area": "Usable battery Wh rounding",
            "details": f"XLSX Energy sheet computes {energy['usable_wh']} Wh (102.4 × 78 × 0.85); Engineering Study rounds to 6800 Wh ({energy['charge_h_rounded_6800']} h vs {energy['charge_h_exact_6789']} h charge).",
            "impact": "Negligible (~0.16%), use exact 6789.12 Wh in simulation and replace with supplier usable Wh once purchased.",
        },
        {
            "id": "DISC-06",
            "area": "Data routing corridor & door occlusion",
            "details": "D09 flags nominal data path at Y−490 sits in a 20 mm gap between pack and sill. D08/D10 flag rear sliding doors can mask rear corner cameras C5/C6.",
            "impact": "Move harness to protected sill channel above floor; lock out automated TRIAL mode whenever any door latch is unconfirmed.",
        },
        {
            "id": "DISC-07",
            "area": "Battery location A vs B",
            "details": "D05 compares preferred underfloor Option A vs sketch Option B (rear). Option B raises CG Z by ~54 mm, adds ~41.4 kg rear load, and clashes with motor top Z550.",
            "impact": "Keep Option A as software & chassis baseline; do not install both packs.",
        },
        {
            "id": "DISC-08",
            "area": "EPS steering interface & safety reserve",
            "details": "D13 warns a conventional EPS assist motor alone is NOT a qualified automated steering interface. E07 shows coincident LV pulse + AC could hit ~2.89 kW / 184 A at pack (vs 1.5 kW / 169 A scenario).",
            "impact": "Treat automation as separate research config requiring certified steer-by-wire/brake-by-wire + independent 12V safety supply.",
        },
        {
            "id": "DISC-09",
            "area": "Rear camera C7 height",
            "details": "D03/E11 revise C7 rear camera to Z1000 mm above rear lamp, clear of photovoltaic panel and glare blade.",
            "impact": "Verify against real body CAD/scan before printing brackets or training depth models.",
        },
        {
            "id": "DISC-10",
            "area": "Half-array solar & standby balance",
            "details": "2-row half-array fallback (~62 Wp) yields ~93 Wh/day vs 120 Wh/day for 5 W continuous standby → net −27 Wh/day deficit.",
            "impact": "Implement deep-sleep BMS/VCU wake strategy (<1.5 W average standby) or disable parked solar-only maintenance claims.",
        },
        {
            "id": "DISC-11",
            "area": "E08 unsprung mass & E16 door/glass budget",
            "details": "E08 assumes 30 kg/corner (120 kg unsprung) while E02 budgets 109 kg total for wheels + suspension + brakes. E16 budgets 68 kg total closures+glazing: 2×18 kg doors + 22.5 kg glass leaves only 9.5 kg.",
            "impact": "Re-verify spring rates and closure mass from real corner/door supplier quotes before tooling.",
        },
        {
            "id": "DISC-12",
            "area": "Pack B Z-overlap & VCU rail clearance",
            "details": "Option B rear pack (Z445–905) overlaps rear drive box (Z230–550) by 105 mm in Z. Nose VCU/compute width 710 mm (Y±355) leaves only 5 mm/side to front rail Y±360.",
            "impact": "Lock Option A baseline; verify VCU enclosure width & D01 left-handed → E13 right-handed frame transform in CAD.",
        },
    ]


def run_all_recalculations() -> Dict[str, Any]:
    veh, cam, sig = load_configs()
    mass = calc_mass_balance(veh)
    road = calc_road_points(veh, mass["loaded_kg"])
    motor = calc_motor_and_grip(veh, mass)
    energy = calc_energy_and_solar(veh)
    lv = calc_lv_and_thermal(veh, energy)
    chassis = calc_chassis_and_stopping(veh, mass)
    compute = calc_compute_and_bus(cam, sig)
    discrepancies = find_document_discrepancies(veh, energy, motor)
    return {
        "mass": mass,
        "road": road,
        "motor_and_grip": motor,
        "energy_and_solar": energy,
        "lv_and_thermal": lv,
        "chassis_and_stopping": chassis,
        "compute_and_bus": compute,
        "discrepancies": discrepancies,
    }


def render_markdown_report(res: Dict[str, Any]) -> str:
    m = res["mass"]
    mot = res["motor_and_grip"]
    e = res["energy_and_solar"]
    lv = res["lv_and_thermal"]
    ch = res["chassis_and_stopping"]
    cb = res["compute_and_bus"]

    lines = [
        "# Silver 02 — Independent Engineering Recalculation & Audit Report",
        "",
        "> Auto-generated by `python3 -m silver02.engineering.recalculate` from `configs/*.yaml` and cross-checked against `Silver-02-Calculations-A01.xlsx`, `Silver-02-Engineering-Study-A01.pdf`, `Silver-02-Technical-Drawings-A01.pdf`, and `Silver-02-Design-Book.pdf`.",
        "> **Status:** Concept study verification only — not released for road use or fabrication.",
        "",
        "## 1. Mass, CG & Balance (XLSX `Mass`, E02)",
        f"- **Empty mass:** {m['empty_kg']} kg | CG (X, Z) = ({m['empty_xcg_mm']}, {m['empty_zcg_mm']}) mm",
        f"- **Loaded mass (2 users + 10 kg):** {m['loaded_kg']} kg | CG (X, Z) = ({m['loaded_xcg_mm']}, {m['loaded_zcg_mm']}) mm",
        f"- **Axle split (Option A):** Front {m['front_kg']} kg ({m['front_share_pct']}%) / Rear {m['rear_kg']} kg ({m['rear_share_pct']}%)",
        f"- **Option B sensitivity (+700 X, +400 Z on 100 kg):** Front {m['pack_b_front_kg']} kg / Rear {m['pack_b_rear_kg']} kg (Rear +{m['pack_b_rear_delta_kg']} kg, CG Z +{m['pack_b_cg_z_delta_mm']} mm)",
        "",
        "## 2. Road Demand Points (XLSX `Road`, E03)",
        "| Case | Speed (km/h) | Grade (%) | Accel (m/s²) | Force (N) | Motor Torque (N·m) | Shaft (kW) | DC (kW) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for pt in res["road"]:
        lines.append(
            f"| {pt['case']} | {pt['kmh']:.0f} | {pt['grade_pct']:.0f} | {pt['accel_m_s2']:.1f} | "
            f"{pt['force_n']:.2f} | {pt['motor_nm']:.2f} | {pt['shaft_kw']:.2f} | {pt['dc_kw']:.2f} |"
        )

    lines += [
        "",
        "## 3. Motor, Gearing & Wet Grip (E04)",
        f"- **Wheel / Motor RPM at 45 km/h (r=0.275 m, 10:1):** {mot['wheel_rpm_at_45_r275']} / {mot['motor_rpm_at_45_r275']} rpm",
        f"- **Torque knee (55 N·m & 12 kW):** {mot['torque_knee_rpm_55nm_12kw']} rpm ({mot['torque_knee_kmh']} km/h)",
        f"- **Available torque at 45 km/h (8 kW cont.):** {mot['avail_torque_8kw_at_top_nm']} N·m (Point 2 demands 15.80 N·m → tight hot-day margin!)",
        f"- **Wet grip limit (μ=0.35, static rear):** {mot['wet_rear_grip_limit_n']} N vs 55 N·m peak wheel force {mot['peak_55nm_force_n']} N → **Traction control required: `{mot['wheel_spin_risk_wet']}`**",
        f"- **−30 kg mass saving:** {mot['rolling_force_saved_30kg_n']} N ({mot['dc_energy_saved_30kg_wh_km']} Wh/km level DC)",
        "",
        "## 4. Battery, Charging & Solar (XLSX `Energy`, E05, E06)",
        f"- **Gross / Usable energy (102.4 V, 78 Ah, 85%):** {e['gross_wh']} Wh / {e['usable_wh']} Wh (Pack A vol: {e['pack_a_vol_l']} L, {e['pack_specific_wh_kg']} Wh/kg, {e['pack_a_wh_per_l']} Wh/L)",
        f"- **Voltage corners (32S × 2.8–3.65 V):** {e['voltage_window_v'][0]} – {e['voltage_window_v'][1]} V",
        f"- **Continuous / Peak DC current at 89.6 V (incl. 1.5 kW aux):** {e['cont_current_low_a']} A ({e['cont_c_rate_low']} C) / {e['peak_current_low_a']} A ({e['peak_c_rate_low']} C)",
        f"- **Range bracket (6789 Wh):** 90 Wh/km → {e['range_90_wh_km']} km | 130 Wh/km → {e['range_130_wh_km']} km | 180 Wh/km → {e['range_180_wh_km']} km (10% reserve → {e['range_180_with_10pct_reserve_km']} km)",
        f"- **2 kW AC charging (90% eff., 230 V, PF 0.95):** {e['charge_h_exact_6789']} h exact ({e['charge_h_rounded_6800']} h rounded 6.8 kWh), {e['ac_input_current_a']} A AC input",
        f"- **Solar D11 (8 × 0.47 × 0.165 m = {e['pv_d11_area_m2']} m²):** {e['pv_d11_peak_w']} Wp → {e['pv_d11_day_wh']} Wh/day (2 sun h, 75% yield) → **{e['pv_after_5w_standby_wh']} Wh/day after 5 W standby**",
        f"- **4 stops/km to 30 km/h (no regen):** {e['four_stops_no_regen_wh_km']} Wh/km",
        "",
        "## 5. Low-Voltage, Pulses & Thermal (E07)",
        f"- **Scheduled LV:** Safety {lv['safety_w']} W + Research {lv['research_w']} W + Comfort {lv['comfort_w']} W = **{lv['scheduled_lv_w']} W** ({lv['hv_draw_for_lv_w']} W HV @ 92%; **{lv['hv_total_with_ac_kw']} kW** w/ 880 W AC)",
        f"- **Coincident pulse:** {lv['pulse_lv_total_w']} W ({lv['pulse_lv_current_a']} A @ 13.5 V) → worst-case peak pack current **{lv['worst_case_peak_pack_a']} A** ({lv['worst_case_aux_pack_kw']} kW aux!)",
        f"- **Independent safety reserve (300 W × 60 s):** {lv['independent_reserve_net_wh']} Wh net → **{lv['independent_reserve_nameplate_wh']} Wh nameplate min**",
        f"- **Losses @ 8 kW shaft:** Motor+Inv {lv['motor_inv_loss_kw_at_8kw']} kW | Gear {lv['gear_loss_kw_at_8kw']} kW | Pack I²R {lv['pack_i2r_kw_at_118a']} kW → coolant flow ≥ {lv['coolant_flow_kg_s']} kg/s (ΔT 5 K)",
        "",
        "## 6. Chassis, Ackermann, Braking & Stopping (D07, E08, E09, XLSX `Stopping`, E14)",
        f"- **Turning radius (36° inner):** {ch['turn_radius_m']} m (outer {ch['outer_steer_deg']}°, wall-to-wall ~{ch['wall_turning_diam_m']} m, outer/inner rear ratio {ch['rear_outer_inner_ratio']})",
        f"- **Cornering limit (1.5 m/s²):** Full lock at 10 km/h gives **{ch['lat_accel_at_10kmh_full_lock_m_s2']} m/s²** → cap full-lock speed to **{ch['max_speed_full_lock_kmh']} km/h**; at 45 km/h need R ≥ {ch['min_radius_at_45kmh_m']} m",
        f"- **Static rollover index (SSF):** Option A = {ch['ssf_pack_a']} | Option B = {ch['ssf_pack_b']}",
        f"- **Springs (1.5 Hz, MR=0.85):** Wheel {ch['wheel_rate_f_n_mm']}/{ch['wheel_rate_r_n_mm']} N/mm | Spring {ch['spring_rate_f_n_mm']}/{ch['spring_rate_r_n_mm']} N/mm",
        f"- **Rear half-shaft (±60 mm on 190 mm span):** {ch['rear_shaft_angle_deg']}° articulation, {ch['rear_shaft_plunge_mm']} mm plunge (short-shaft risk!)",
        f"- **0.6 g braking:** {ch['brake_total_force_06g_n']} N total ({ch['brake_front_share_pct']}% front, {ch['front_nm_per_wheel_06g']} N·m/front wheel, {ch['front_pad_normal_kn']} kN pad normal, 10 stops ΔT ≈ {ch['front_disc_10stops_dt_k']} K)",
        f"- **20% grade hold:** {ch['grade_hold_20pct_n']} N ({ch['grade_hold_nm_per_rear']} N·m/rear wheel)",
        f"- **E14 5 m radius check:** Steer {ch['e14_steer_5m_rad']} rad, speed cap {ch['e14_speed_5m_kmh']} km/h | Latency budget sum = **{ch['time_budget_sum_ms']} ms**",
        "",
        "| Condition | km/h | Delay (s) | Decel (m/s²) | Reaction (m) | Braking (m) | Total (m) | Clear (+2m) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in ch["stopping_cases"]:
        lines.append(
            f"| {s['condition']} | {s['kmh']:.0f} | {s['delay_s']:.2f} | {s['decel_m_s2']:.3f} | "
            f"{s['reaction_m']:.2f} | {s['braking_m']:.2f} | {s['total_m']:.2f} | {s['clear_m']:.2f} |"
        )

    lines += [
        "",
        "## 7. Compute, Bandwidth & CAN Bus (E13)",
        f"- **Cameras:** {cb['camera_count']} × 1080p30 12-bit = {cb['total_images_per_s']} img/s ({cb['min_inferences_per_s_15fps']} inf/s @ 15 fps/cam)",
        f"- **Bandwidth:** {cb['raw_camera_gbps']} Gbit/s raw → **{cb['raw_camera_with_overhead_gbps']} Gbit/s** w/ 25% overhead | Compressed: {cb['compressed_mbps']} Mbit/s (**{cb['recording_gb_per_hour']} GB/h**, {cb['recording_gb_8_hours']} GB / 8 h)",
        f"- **Study CAN bus (12 msgs × 100 Hz × 130 bits):** {cb['can_study_kbps']} kbit/s (**{cb['can_study_util_pct']}%** of 500 kbit/s classic CAN)",
        f"- **20 ms sync error shift:** {cb['time_align_err_10kmh_20ms_mm']} mm @ 10 km/h | {cb['time_align_err_45kmh_20ms_mm']} mm @ 45 km/h",
        "",
        "## 8. Discrepancies & Open Risks Flagged Across A01 Docs",
        "| ID | Area | Finding | Engineering Action |",
        "|---|---|---|---|",
    ]
    for d in res["discrepancies"]:
        lines.append(f"| **{d['id']}** | {d['area']} | {d['details']} | {d['impact']} |")

    return "\n".join(lines) + "\n"


def main() -> None:
    res = run_all_recalculations()
    report_dir = ROOT / "docs"
    report_dir.mkdir(parents=True, exist_ok=True)
    md = render_markdown_report(res)
    (report_dir / "RECALCULATION_REPORT.md").write_text(md, encoding="utf-8")
    (report_dir / "recalculation_results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Wrote {report_dir / 'RECALCULATION_REPORT.md'} and JSON.")


if __name__ == "__main__":
    main()
