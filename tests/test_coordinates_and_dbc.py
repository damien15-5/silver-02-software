"""Tests for E13 coordinate bridge, E11 camera intercepts, and real cantools DBC round-trip."""

from pathlib import Path

import cantools
import pytest

from silver02.perception.coordinates import (
    audit_camera_register,
    camera_ground_intercept_m,
    d02_to_rear_axle_m,
    object_pixel_height_equiangular,
    rear_axle_m_to_d02_mm,
)

DBC_PATH = Path(__file__).resolve().parents[1] / "can" / "silver02.dbc"


def test_e13_coordinate_bridge_matches_c3_example():
    # Sheet E13 example: C3 (670, -700, 1000) -> (1.425, +0.700, 1.000) m
    x, y, z = d02_to_rear_axle_m(670, -700, 1000)
    assert (x, y, z) == pytest.approx((1.425, 0.700, 1.000), abs=1e-6)
    assert rear_axle_m_to_d02_mm(x, y, z) == pytest.approx((670, -700, 1000), abs=1e-6)


def test_e11_ground_intercepts_and_pixel_density():
    assert camera_ground_intercept_m(1.44, 2.0, 60.0) == pytest.approx(2.30, abs=0.02)
    assert camera_ground_intercept_m(0.56, 20.0, 90.0) == pytest.approx(0.26, abs=0.02)
    assert object_pixel_height_equiangular(0.5, 25.0, 110.0, 1920) == pytest.approx(20.0, abs=0.5)
    reg = audit_camera_register()
    assert len(reg) == 7
    assert reg["C5_left_rear"]["door_occlusion_risk"] is True
    assert reg["C6_right_rear"]["door_occlusion_risk"] is True


def test_cantools_dbc_roundtrip():
    loaded = cantools.database.load_file(str(DBC_PATH))
    assert len(loaded.messages) == 8
    msg = loaded.get_message_by_name("BMS_PackLimits")
    payload = msg.encode({
        "PackVoltage_V": 102.4,
        "MaxDisch_A": 169.0,
        "MaxChg_A": 25.0,
        "Soc_pct": 85.0,
        "MaxCellTemp_C": 36,
        "IsolationOk": 1,
        "ContactorClosed": 1,
        "FaultActive": 0,
        "AliveCounter": 42,
    })
    decoded = msg.decode(payload)
    assert decoded["PackVoltage_V"] == pytest.approx(102.4, abs=0.2)
    assert decoded["Soc_pct"] == pytest.approx(85.0, abs=0.5)
    assert decoded["AliveCounter"] == 42
