"""E19 Hazard & fault-injection test suite for Silver 02 VCU, hand controls, and signal bus."""

from silver02.vcu.inputs import (
    DriverInputRaw,
    HandControlValidator,
    enforce_direction_transition,
)
from silver02.vcu.signal_bus import SignalBus, SignalSample
from silver02.vcu.state_machine import Silver02StateMachine, VCUStatusInputs, VehicleState
from silver02.vcu.torque_controller import TorqueController


def test_e19_unintended_accel_non_neutral_rocker_blocks_ready():
    sm = Silver02StateMachine()
    sm.step(VCUStatusInputs(key_on=True))
    assert sm.state == VehicleState.CHECK
    sm.step(VCUStatusInputs(key_on=True, authenticated_enable=True, brake_active=True, rocker_neutral=False))
    assert sm.state == VehicleState.CHECK
    assert not sm.drive_enabled


def test_e19_rocker_channel_mismatch_cancels_drive():
    hv = HandControlValidator()
    res = hv.evaluate(DriverInputRaw(rocker_a=0.40, rocker_b=0.10, brake_paddle=0.0, brake_switch=False))
    assert not res.valid
    assert res.drive_demand == 0.0
    assert res.fault_reason == "rocker_channel_mismatch"


def test_e19_stale_input_and_supply_fault_cancel_drive():
    hv = HandControlValidator()
    stale = hv.evaluate(DriverInputRaw(0.5, 0.5, 0.0, False, age_ms=35.0))
    assert not stale.valid and stale.drive_demand == 0.0
    sup = hv.evaluate(DriverInputRaw(0.5, 0.5, 0.0, False, supply_ok=False))
    assert not sup.valid and sup.drive_demand == 0.0


def test_e19_brake_priority_and_persistent_conflict_latch():
    hv = HandControlValidator()
    both = hv.evaluate(DriverInputRaw(0.6, 0.6, 0.4, True))
    assert both.drive_demand == 0.0
    assert both.conflict_latched is True
    # Releasing brake alone must NOT resume drive until rocker returns neutral
    still = hv.evaluate(DriverInputRaw(0.6, 0.6, 0.0, False))
    assert still.drive_demand == 0.0
    assert still.conflict_latched is True
    # Return to neutral clears latch
    cleared = hv.evaluate(DriverInputRaw(0.0, 0.0, 0.0, False))
    assert not cleared.conflict_latched


def test_e10_reverse_transition_and_charge_lockout():
    assert enforce_direction_transition("D", "R", speed_kmh=5.0, brake_active=True)[0] == "D"
    assert enforce_direction_transition("D", "R", speed_kmh=0.0, brake_active=False)[0] == "D"
    assert enforce_direction_transition("D", "R", speed_kmh=0.0, brake_active=True)[0] == "N"

    sm = Silver02StateMachine()
    sm.step(VCUStatusInputs(key_on=True, charge_plug_connected=True, speed_kmh=0.0))
    assert sm.state == VehicleState.CHARGE
    assert not sm.drive_enabled


def test_e10_no_trial_takeover_while_moving_and_door_open_stops():
    sm = Silver02StateMachine()
    base = VCUStatusInputs(
        key_on=True, authenticated_enable=True, brake_active=True,
        rocker_neutral=True, doors_latched=True, gear="N",
    )
    sm.step(base)  # OFF -> CHECK
    sm.step(base)  # CHECK -> READY
    assert sm.state == VehicleState.READY

    manual_inp = VCUStatusInputs(**{**base.__dict__, "request_manual": True, "gear": "D"})
    sm.step(manual_inp)
    assert sm.state == VehicleState.MANUAL

    # Attempt automation takeover while moving at 12 km/h -> rejected!
    moving_trial = VCUStatusInputs(**{
        **manual_inp.__dict__, "speed_kmh": 12.0, "request_trial": True, "trial_confirm": True,
        "mapped_lane_ok": True, "localization_ok": True, "sensors_ok": True,
        "safety_monitor_ok": True, "reserve_power_ok": True,
    })
    sm.step(moving_trial)
    assert sm.state == VehicleState.MANUAL
    assert not sm.automation_enabled

    # Door opens during manual -> STOP with restart latch!
    door_open = VCUStatusInputs(**{**manual_inp.__dict__, "doors_latched": False, "speed_kmh": 5.0})
    sm.step(door_open)
    assert sm.state == VehicleState.STOP
    assert sm.restart_latched is True
    assert not sm.drive_enabled


def test_e12_signal_bus_replay_and_staleness():
    bus = SignalBus()
    assert bus.publish(SignalSample("torque_request", 10.0, timestamp_ms=100.0, seq=1)) is True
    assert bus.publish(SignalSample("torque_request", 10.0, timestamp_ms=110.0, seq=1)) is False  # replay!
    assert bus.publish(SignalSample("torque_request", 12.0, timestamp_ms=90.0, seq=2)) is False   # out of order!
    assert bus.is_fresh("torque_request", now_ms=125.0) is True
    assert bus.is_fresh("torque_request", now_ms=131.0) is False  # >30 ms expired!


def test_torque_controller_instant_withdrawal_and_wet_tcs():
    tc = TorqueController()
    t1 = tc.compute(
        drive_demand=1.0, gear="D", speed_kmh=5.0, mode="sport",
        drive_enabled=True, brake_active=False, automation_active=False,
        bms_discharge_limit_nm=55.0, bms_charge_limit_nm=20.0,
        motor_temp_c=40.0, rear_slip_ratio=0.02, dt_s=0.1,
    )
    assert t1 > 0.0
    # Brake cancels positive torque immediately
    t_brk = tc.compute(
        drive_demand=1.0, gear="D", speed_kmh=5.0, mode="sport",
        drive_enabled=True, brake_active=True, automation_active=False,
        bms_discharge_limit_nm=55.0, bms_charge_limit_nm=20.0,
        motor_temp_c=40.0, rear_slip_ratio=0.02, dt_s=0.1,
    )
    assert t_brk <= 0.0
    # Wet slip derates torque sharply
    t_dry = tc.compute(1.0, "D", 10.0, "sport", True, False, False, 55.0, 20.0, 40.0, 0.02, 1.0)
    t_wet = tc.compute(1.0, "D", 10.0, "sport", True, False, False, 55.0, 20.0, 40.0, 0.30, 1.0)
    assert t_wet < t_dry
    # Trial speed cap strictly <= 10 km/h
    t_trial = tc.compute(1.0, "D", 10.5, "sport", True, False, True, 55.0, 20.0, 40.0, 0.0, 1.0)
    assert t_trial == 0.0
