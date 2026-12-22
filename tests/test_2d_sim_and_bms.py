"""Tests for 2D closed-loop autonomy simulator, BMS anomaly detector, and compiled C firmware."""

import subprocess
from pathlib import Path

from silver02.ml.bms_soh_and_anomaly import BMSAnomalyDetector
from silver02.sim.closed_loop_2d import run_all_scenarios


ROOT = Path(__file__).resolve().parents[1]


def test_all_2d_closed_loop_scenarios_pass():
    results = run_all_scenarios()
    assert len(results) == 8
    for r in results:
        assert r.passed, f"Scenario {r.name} failed: {r.notes} (clr={r.min_bumper_clearance_m}, max={r.max_speed_kmh})"
        assert not r.collision


def test_bms_anomaly_detector():
    det = BMSAnomalyDetector()
    det.fit_nominal()
    anom_ok, _ = det.check(102.2, 40.0, 16.0, 34.0, 75.0)
    assert anom_ok is False
    anom_temp, reason_t = det.check(101.0, 60.0, 20.0, 64.0, 60.0)
    assert anom_temp is True and reason_t == "thermal_spike_guard"
    anom_cell, reason_c = det.check(99.5, 50.0, 150.0, 38.0, 50.0)
    assert anom_cell is True and reason_c == "cell_imbalance_guard"


def test_c_firmware_compiles_and_passes():
    out_bin = Path("/tmp/test_silver02_fw")
    cmd = [
        "gcc", "-Wall", "-Wextra", "-Werror", "-O2",
        "-I", str(ROOT / "firmware/vcu_stm32/include"),
        "-I", str(ROOT / "firmware/safety_monitor/include"),
        str(ROOT / "firmware/vcu_stm32/src/silver02_vcu.c"),
        str(ROOT / "firmware/safety_monitor/src/silver02_monitor.c"),
        str(ROOT / "firmware/tests/test_firmware.c"),
        "-lm", "-o", str(out_bin),
    ]
    subprocess.check_call(cmd)
    run = subprocess.check_output([str(out_bin)], text=True)
    assert "ALL C FIRMWARE TESTS PASSED" in run
