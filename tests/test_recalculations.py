"""Tests asserting every recalculated Silver 02 figure matches XLSX/PDF A01 within rounding tolerance."""

import pytest

from silver02.engineering.recalculate import run_all_recalculations


@pytest.fixture(scope="module")
def audit():
    return run_all_recalculations()


def test_mass_and_balance(audit):
    m = audit["mass"]
    assert m["empty_kg"] == pytest.approx(582.0, abs=0.1)
    assert m["loaded_kg"] == pytest.approx(742.0, abs=0.1)
    assert m["loaded_xcg_mm"] == pytest.approx(1270.24, abs=0.2)
    assert m["loaded_zcg_mm"] == pytest.approx(584.14, abs=0.2)
    assert m["front_kg"] == pytest.approx(362.11, abs=0.2)
    assert m["rear_kg"] == pytest.approx(379.89, abs=0.2)
    assert m["pack_b_rear_delta_kg"] == pytest.approx(41.4, abs=0.3)
    assert m["pack_b_cg_z_delta_mm"] == pytest.approx(53.9, abs=0.5)


def test_road_points(audit):
    pts = {p["case"]: p for p in audit["road"]}
    assert pts["Point 1"]["force_n"] == pytest.approx(176.69, abs=0.1)
    assert pts["Point 1"]["dc_kw"] == pytest.approx(2.67, abs=0.05)
    assert pts["Point 2"]["shaft_kw"] == pytest.approx(7.18, abs=0.05)
    assert pts["Point 2"]["dc_kw"] == pytest.approx(8.16, abs=0.05)
    assert pts["Point 4"]["motor_nm"] == pytest.approx(24.76, abs=0.1)
    assert pts["Point 5"]["force_n"] == pytest.approx(1191.08, abs=0.2)
    assert pts["Point 6"]["motor_nm"] == pytest.approx(47.77, abs=0.1)
    assert pts["Point 7"]["shaft_kw"] == pytest.approx(7.81, abs=0.05)


def test_motor_and_wet_grip(audit):
    mot = audit["motor_and_grip"]
    assert mot["wheel_rpm_at_45_r275"] == pytest.approx(434.1, abs=0.5)
    assert mot["wheel_rpm_at_45_r285_book"] == pytest.approx(418.8, abs=0.5)
    assert mot["torque_knee_rpm_55nm_12kw"] == pytest.approx(2083.0, abs=3.0)
    assert mot["avail_torque_8kw_at_top_nm"] == pytest.approx(17.6, abs=0.2)
    assert mot["wheel_spin_risk_wet"] is True


def test_energy_and_solar(audit):
    e = audit["energy_and_solar"]
    assert e["gross_wh"] == pytest.approx(7987.2, abs=0.5)
    assert e["usable_wh"] == pytest.approx(6789.12, abs=0.5)
    assert e["voltage_window_v"] == [89.6, 116.8]
    assert e["peak_current_low_a"] == pytest.approx(168.93, abs=0.2)
    assert e["range_130_wh_km"] == pytest.approx(52.22, abs=0.2)
    assert e["pv_d11_peak_w"] == pytest.approx(124.08, abs=0.2)
    assert e["pv_d11_day_wh"] == pytest.approx(186.12, abs=0.2)
    assert e["pv_after_5w_standby_wh"] == pytest.approx(66.12, abs=0.2)


def test_lv_thermal_and_worst_case(audit):
    lv = audit["lv_and_thermal"]
    assert lv["safety_w"] == 90.0
    assert lv["research_w"] == 195.0
    assert lv["comfort_w"] == 285.0
    assert lv["scheduled_lv_w"] == 570.0
    assert lv["worst_case_peak_pack_a"] == pytest.approx(184.5, abs=0.5)
    assert lv["independent_reserve_nameplate_wh"] == pytest.approx(11.76, abs=0.2)


def test_chassis_stopping_and_compute(audit):
    ch = audit["chassis_and_stopping"]
    assert ch["turn_radius_m"] == pytest.approx(2.976, abs=0.01)
    assert ch["wall_turning_diam_m"] == pytest.approx(8.55, abs=0.1)
    assert ch["max_speed_full_lock_kmh"] == pytest.approx(7.61, abs=0.1)
    assert ch["ssf_pack_a"] == pytest.approx(1.11, abs=0.02)
    assert ch["time_budget_sum_ms"] == 250
    assert ch["stopping_cases"][0]["clear_m"] == pytest.approx(5.266, abs=0.01)
    assert ch["stopping_cases"][3]["clear_m"] == pytest.approx(57.208, abs=0.01)
    assert ch["stopping_cases"][4]["clear_m"] == pytest.approx(18.398, abs=0.01)

    cb = audit["compute_and_bus"]
    assert cb["raw_camera_with_overhead_gbps"] == pytest.approx(6.53, abs=0.05)
    assert cb["recording_gb_per_hour"] == pytest.approx(18.9, abs=0.2)
    assert cb["can_study_util_pct"] == pytest.approx(31.2, abs=0.2)
    assert len(audit["discrepancies"]) >= 12
