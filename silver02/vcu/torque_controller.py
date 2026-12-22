"""VCU torque limiter, rate/jerk limiter, grip cap, thermal derating, and regen blending."""

from __future__ import annotations

from dataclasses import dataclass

from silver02.vcu.inputs import apply_pedal_map


@dataclass
class TorqueLimits:
    max_motor_nm: float = 55.0
    max_regen_nm: float = 20.0
    max_rate_nm_per_s: float = 90.0
    max_manual_speed_kmh: float = 45.0
    max_trial_speed_kmh: float = 10.0
    max_reverse_speed_kmh: float = 8.0
    motor_temp_derate_start_c: float = 80.0
    motor_temp_cutoff_c: float = 110.0
    wheel_slip_ratio_limit: float = 0.12


class TorqueController:
    def __init__(self, limits: TorqueLimits | None = None) -> None:
        self.limits = limits or TorqueLimits()
        self._last_torque_nm: float = 0.0

    def reset(self) -> None:
        self._last_torque_nm = 0.0

    def compute(
        self,
        drive_demand: float,
        gear: str,
        speed_kmh: float,
        mode: str,
        drive_enabled: bool,
        brake_active: bool,
        automation_active: bool,
        bms_discharge_limit_nm: float,
        bms_charge_limit_nm: float,
        motor_temp_c: float,
        rear_slip_ratio: float,
        dt_s: float,
        abs_active: bool = False,
        requested_regen_nm: float = 0.0,
    ) -> float:
        """Compute safe signed motor shaft torque (N·m)."""
        if not drive_enabled or gear == "N" or brake_active:
            # Immediate positive torque withdrawal on brake or inhibit (E10/E19)
            self._last_torque_nm = 0.0
            if brake_active and not abs_active and bms_charge_limit_nm > 0.0 and abs(speed_kmh) > 3.0 and drive_enabled:
                return -min(requested_regen_nm, self.limits.max_regen_nm, bms_charge_limit_nm)
            return 0.0

        shaped = apply_pedal_map(drive_demand, mode=mode)
        target_nm = shaped * self.limits.max_motor_nm

        # Speed cap per mode
        speed_cap = (
            self.limits.max_trial_speed_kmh
            if automation_active
            else (self.limits.max_reverse_speed_kmh if gear == "R" else self.limits.max_manual_speed_kmh)
        )
        if abs(speed_kmh) >= speed_cap:
            target_nm = 0.0
        elif abs(speed_kmh) > speed_cap - 2.0:
            # Soft taper over final 2 km/h
            target_nm *= max(0.0, (speed_cap - abs(speed_kmh)) / 2.0)

        # BMS discharge cap
        target_nm = min(target_nm, max(0.0, bms_discharge_limit_nm))

        # Thermal derating
        if motor_temp_c >= self.limits.motor_temp_cutoff_c:
            target_nm = 0.0
        elif motor_temp_c > self.limits.motor_temp_derate_start_c:
            frac = 1.0 - (motor_temp_c - self.limits.motor_temp_derate_start_c) / (
                self.limits.motor_temp_cutoff_c - self.limits.motor_temp_derate_start_c
            )
            target_nm *= max(0.15, frac)

        # Wet-surface traction control (E04: 55 N·m causes spin at μ=0.35!)
        if rear_slip_ratio > self.limits.wheel_slip_ratio_limit:
            slip_factor = max(0.25, 1.0 - (rear_slip_ratio - self.limits.wheel_slip_ratio_limit) * 3.0)
            target_nm *= slip_factor

        # Rate limit (jerk limiting) on rising demand; always allow instant drop to zero
        max_step = self.limits.max_rate_nm_per_s * max(1e-3, dt_s)
        if target_nm > self._last_torque_nm:
            cmd = min(target_nm, self._last_torque_nm + max_step)
        else:
            cmd = target_nm

        self._last_torque_nm = cmd
        return -cmd if gear == "R" else cmd
