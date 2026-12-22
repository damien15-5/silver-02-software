"""Silver 02 adaptive hand controls plausibility validator (D13, E09, E10, E12).

Models the dual-channel spring-return thumb rocker (A/B) and proportional hand
brake paddle, enforcing mismatch checks, deadband, range limits, stuck/frozen
input checks, and unconditional brake priority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass
class DriverInputRaw:
    rocker_a: float          # normalized [-1.0, 1.0], + = accel, - = slow/regen
    rocker_b: float          # redundant channel [-1.0, 1.0]
    brake_paddle: float      # normalized [0.0, 1.0]
    brake_switch: bool       # independent hardwired switch
    supply_ok: bool = True   # sensor reference voltage OK
    timestamp_ms: float = 0.0
    age_ms: float = 0.0


@dataclass
class DriverInputResult:
    valid: bool
    drive_demand: float      # [0.0, 1.0]
    brake_demand: float      # [0.0, 1.0]
    brake_active: bool
    neutral: bool
    conflict_latched: bool
    fault_reason: str = ""


class HandControlValidator:
    def __init__(
        self,
        deadband: float = 0.05,
        mismatch_tol: float = 0.08,
        max_age_ms: float = 30.0,
    ) -> None:
        self.deadband = deadband
        self.mismatch_tol = mismatch_tol
        self.max_age_ms = max_age_ms
        self._conflict_latched = False

    def reset_latch(self, rocker_is_neutral: bool, brake_released: bool) -> bool:
        """Conflict latch clears only when both commands return to neutral/released."""
        if rocker_is_neutral and brake_released:
            self._conflict_latched = False
            return True
        return False

    def evaluate(self, raw: DriverInputRaw) -> DriverInputResult:
        # 1. Freshness & supply checks (E12)
        if not raw.supply_ok:
            return DriverInputResult(False, 0.0, max(0.0, raw.brake_paddle), raw.brake_switch, False, self._conflict_latched, "sensor_supply_fault")
        if raw.age_ms > self.max_age_ms or raw.age_ms < 0:
            return DriverInputResult(False, 0.0, max(0.0, raw.brake_paddle), raw.brake_switch, False, self._conflict_latched, "input_stale")

        # 2. Range check
        if not (-1.05 <= raw.rocker_a <= 1.05 and -1.05 <= raw.rocker_b <= 1.05 and 0.0 <= raw.brake_paddle <= 1.05):
            return DriverInputResult(False, 0.0, 0.0, raw.brake_switch, False, self._conflict_latched, "input_out_of_range")

        # 3. Dual-channel plausibility check (rocker A vs B)
        if abs(raw.rocker_a - raw.rocker_b) > self.mismatch_tol:
            return DriverInputResult(False, 0.0, max(0.0, min(1.0, raw.brake_paddle)), raw.brake_switch or raw.brake_paddle > 0.05, False, self._conflict_latched, "rocker_channel_mismatch")

        rocker_avg = max(-1.0, min(1.0, 0.5 * (raw.rocker_a + raw.rocker_b)))
        brake_cmd = max(0.0, min(1.0, raw.brake_paddle))
        neutral = abs(rocker_avg) <= self.deadband
        brake_active = raw.brake_switch or brake_cmd > 0.05

        # 4. Brake priority & persistent conflict latch (E10)
        if brake_active and rocker_avg > self.deadband:
            self._conflict_latched = True
            return DriverInputResult(True, 0.0, brake_cmd, True, False, True, "brake_override_drive_conflict")

        if self._conflict_latched:
            if neutral and not brake_active:
                self._conflict_latched = False
            else:
                return DriverInputResult(True, 0.0, brake_cmd, brake_active, neutral, True, "awaiting_neutral_after_conflict")

        drive_demand = 0.0 if neutral else max(0.0, (rocker_avg - self.deadband) / (1.0 - self.deadband))
        return DriverInputResult(True, drive_demand, brake_cmd, brake_active, neutral, False, "")


def apply_pedal_map(drive_demand: float, mode: str = "normal") -> float:
    """Bounded demand curve tuned to adaptive hand-control driver comfort."""
    x = max(0.0, min(1.0, drive_demand))
    exponents: dict[str, float] = {"eco": 1.7, "normal": 1.3, "sport": 1.0}
    caps: dict[str, float] = {"eco": 0.65, "normal": 0.85, "sport": 1.0}
    exp = exponents.get(mode, 1.3)
    cap = caps.get(mode, 0.85)
    return min(cap, x ** exp)


def enforce_direction_transition(current_gear: str, requested_gear: str, speed_kmh: float, brake_active: bool) -> Tuple[str, str]:
    """E04/E10: forward <-> reverse allowed only while stopped with confirmed brake and neutral."""
    if requested_gear == current_gear:
        return current_gear, ""
    if requested_gear == "N":
        return "N", ""
    if abs(speed_kmh) > 0.5:
        return current_gear, "gear_change_denied_vehicle_moving"
    if not brake_active:
        return current_gear, "gear_change_denied_brake_required"
    if {current_gear, requested_gear} == {"D", "R"}:
        return "N", "must_pass_through_neutral"
    return requested_gear, ""
