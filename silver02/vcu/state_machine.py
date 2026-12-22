"""Silver 02 VCU motion state machine implementing Sheet E10 exactly.

States:
  OFF -> CHECK -> READY -> MANUAL -> TRIAL -> STOP
  CHARGE (locks out drive at supervisory layer whenever plugged in)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class VehicleState(str, Enum):
    OFF = "OFF"
    CHECK = "CHECK"
    READY = "READY"
    MANUAL = "MANUAL"
    TRIAL = "TRIAL"
    STOP = "STOP"
    CHARGE = "CHARGE"


@dataclass
class VCUStatusInputs:
    key_on: bool = False
    authenticated_enable: bool = False
    brake_active: bool = False
    rocker_neutral: bool = True
    rocker_valid: bool = True
    doors_latched: bool = True
    charge_plug_connected: bool = False
    park_brake_set: bool = True
    supply_ok: bool = True
    isolation_ok: bool = True
    bms_ready: bool = True
    inverter_ready: bool = True
    self_test_ok: bool = True
    speed_kmh: float = 0.0
    gear: str = "N"  # N, D, R
    request_manual: bool = False
    request_trial: bool = False
    trial_confirm: bool = False
    mapped_lane_ok: bool = False
    localization_ok: bool = False
    sensors_ok: bool = False
    safety_monitor_ok: bool = False
    reserve_power_ok: bool = False
    fault_active: bool = False
    veto_active: bool = False
    estop_pressed: bool = False
    fault_reasons: List[str] = field(default_factory=list)


class Silver02StateMachine:
    def __init__(self) -> None:
        self.state: VehicleState = VehicleState.OFF
        self.reason: str = "initial_off"
        self.restart_latched: bool = False
        self.drive_enabled: bool = False
        self.automation_enabled: bool = False
        self._fresh_selection_seen: bool = False

    def step(self, inp: VCUStatusInputs) -> VehicleState:
        """Evaluate one VCU control tick (100 Hz) and return updated state."""
        # Hard emergency / veto / fault handling takes highest priority
        if inp.estop_pressed or inp.veto_active:
            self.state = VehicleState.STOP
            self.reason = "estop_pressed" if inp.estop_pressed else "safety_monitor_veto"
            self.restart_latched = True
            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if inp.charge_plug_connected:
            if abs(inp.speed_kmh) < 0.5:
                self.state = VehicleState.CHARGE
                self.reason = "charge_plug_connected_drive_inhibited"
            else:
                self.state = VehicleState.STOP
                self.reason = "plug_conflict_while_moving"
                self.restart_latched = True
            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if not inp.key_on:
            self.state = VehicleState.OFF
            self.reason = "key_off"
            self.drive_enabled = False
            self.automation_enabled = False
            self._fresh_selection_seen = False
            return self.state

        # Transitions
        if self.state == VehicleState.OFF:
            self.state = VehicleState.CHECK
            self.reason = "wake_self_test"
            self.drive_enabled = False
            self.automation_enabled = False
            self._fresh_selection_seen = False
            return self.state

        if self.state == VehicleState.CHARGE:
            # Unplugged -> must re-run CHECK (never jump directly to drive)
            self.state = VehicleState.CHECK
            self.reason = "unplugged_recheck"
            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if self.state == VehicleState.STOP:
            # No automatic restart! Require standstill, neutral, brake, cleared faults, fresh key/enable.
            clear = (
                abs(inp.speed_kmh) < 0.2
                and inp.rocker_neutral
                and inp.gear == "N"
                and inp.brake_active
                and not inp.fault_active
                and not inp.veto_active
                and not inp.estop_pressed
                and inp.rocker_valid
                and inp.doors_latched
                and inp.isolation_ok
            )
            if clear and not self.restart_latched:
                self.state = VehicleState.CHECK
                self.reason = "stop_cleared_recheck"
            elif clear and inp.authenticated_enable:
                # Explicit fresh auth clears restart latch into CHECK only
                self.restart_latched = False
                self.state = VehicleState.CHECK
                self.reason = "explicit_restart_to_check"
            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if self.state == VehicleState.CHECK:
            ok_ready = (
                inp.brake_active
                and inp.rocker_neutral
                and inp.rocker_valid
                and inp.gear == "N"
                and inp.authenticated_enable
                and inp.doors_latched
                and inp.supply_ok
                and inp.isolation_ok
                and inp.bms_ready
                and inp.inverter_ready
                and inp.self_test_ok
                and not inp.fault_active
            )
            if ok_ready:
                self.state = VehicleState.READY
                self.reason = "checks_passed_hold_zero_drive"
                self._fresh_selection_seen = False
            else:
                self.reason = "check_inhibit"
            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if self.state == VehicleState.READY:
            if not (inp.doors_latched and inp.isolation_ok and inp.bms_ready and inp.inverter_ready and inp.rocker_valid and not inp.fault_active):
                self.state = VehicleState.CHECK
                self.reason = "ready_lost_precondition"
                self.drive_enabled = False
                self.automation_enabled = False
                return self.state

            # Stationary TRIAL entry requires ALL preconditions + positive confirmation
            if (
                inp.request_trial
                and inp.trial_confirm
                and abs(inp.speed_kmh) < 0.2
                and inp.mapped_lane_ok
                and inp.localization_ok
                and inp.sensors_ok
                and inp.safety_monitor_ok
                and inp.reserve_power_ok
            ):
                self.state = VehicleState.TRIAL
                self.reason = "automated_trial_authorized"
                self.drive_enabled = True
                self.automation_enabled = True
                return self.state

            if inp.request_manual and inp.gear in ("D", "R") and abs(inp.speed_kmh) < 0.5 and inp.brake_active:
                self.state = VehicleState.MANUAL
                self.reason = "manual_drive_selected"
                self.drive_enabled = True
                self.automation_enabled = False
                return self.state

            self.drive_enabled = False
            self.automation_enabled = False
            return self.state

        if self.state == VehicleState.MANUAL:
            # Reject automation takeover while moving (E10)!
            if inp.request_trial and abs(inp.speed_kmh) >= 0.2:
                self.reason = "trial_rejected_while_moving"
            if not inp.doors_latched:
                self.state = VehicleState.STOP
                self.reason = "door_opened_during_manual"
                self.restart_latched = True
                self.drive_enabled = False
                self.automation_enabled = False
                return self.state
            if inp.fault_active or not (inp.bms_ready and inp.inverter_ready and inp.isolation_ok and inp.rocker_valid):
                self.state = VehicleState.STOP
                self.reason = "manual_fault_stop"
                self.restart_latched = True
                self.drive_enabled = False
                self.automation_enabled = False
                return self.state
            if inp.gear == "N" and abs(inp.speed_kmh) < 0.5:
                self.state = VehicleState.READY
                self.reason = "returned_to_neutral"
                self.drive_enabled = False
                self.automation_enabled = False
                return self.state
            if (
                inp.request_trial
                and inp.trial_confirm
                and abs(inp.speed_kmh) < 0.2
                and inp.brake_active
                and inp.mapped_lane_ok
                and inp.localization_ok
                and inp.sensors_ok
                and inp.safety_monitor_ok
                and inp.reserve_power_ok
            ):
                self.state = VehicleState.TRIAL
                self.reason = "stationary_transition_to_trial"
                self.drive_enabled = True
                self.automation_enabled = True
                return self.state
            self.drive_enabled = True
            self.automation_enabled = False
            return self.state

        if self.state == VehicleState.TRIAL:
            # ANY lost precondition in TRIAL immediately drops to STOP (no silent fallback to drive!)
            ok_trial = (
                inp.doors_latched
                and inp.mapped_lane_ok
                and inp.localization_ok
                and inp.sensors_ok
                and inp.safety_monitor_ok
                and inp.reserve_power_ok
                and inp.bms_ready
                and inp.inverter_ready
                and inp.isolation_ok
                and not inp.fault_active
            )
            if not ok_trial:
                self.state = VehicleState.STOP
                self.reason = "trial_boundary_or_health_lost"
                self.restart_latched = True
                self.drive_enabled = False
                self.automation_enabled = False
                return self.state
            # Manual brake takeover cancels automation cleanly
            if inp.brake_active and not inp.request_trial:
                self.state = VehicleState.READY if abs(inp.speed_kmh) < 0.5 else VehicleState.MANUAL
                self.reason = "driver_takeover"
                self.automation_enabled = False
                self.drive_enabled = self.state == VehicleState.MANUAL
                return self.state
            self.drive_enabled = True
            self.automation_enabled = True
            return self.state

        return self.state
