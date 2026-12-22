"""Generate and validate Silver 02 semantic CAN DBC file (500 kbit/s classic CAN study).

NOTE: These are study IDs matching E12 semantic signals, NOT supplier OEM CAN IDs.
Swap IDs/scaling once BMS, inverter, OBC, and MPPT datasheets arrive.
"""

from __future__ import annotations

from pathlib import Path

import cantools
from cantools.database.can import Database, Message, Signal
from cantools.database.conversion import BaseConversion


OUT_DBC = Path(__file__).resolve().parent / "silver02.dbc"


def _sig(
    name: str,
    start: int,
    length: int,
    *,
    scale: float = 1.0,
    offset: float = 0.0,
    minimum: float | None = None,
    maximum: float | None = None,
    unit: str | None = None,
    is_signed: bool = False,
) -> Signal:
    return Signal(
        name=name,
        start=start,
        length=length,
        byte_order="little_endian",
        is_signed=is_signed,
        conversion=BaseConversion.factory(scale=scale, offset=offset, is_float=False),
        minimum=minimum,
        maximum=maximum,
        unit=unit,
    )


def build_database() -> Database:
    db = Database(version="0.1.0")

    db.messages.append(
        Message(
            frame_id=0x101,
            name="VCU_DriverInputs",
            length=8,
            cycle_time=10,  # 100 Hz
            comment="E12 Dual-channel thumb rocker A/B & brake paddle (max age 30 ms)",
            signals=[
                _sig("RockerA", 0, 16, scale=0.001, offset=-1.0, minimum=-1.0, maximum=1.0, unit="norm"),
                _sig("RockerB", 16, 16, scale=0.001, offset=-1.0, minimum=-1.0, maximum=1.0, unit="norm"),
                _sig("BrakePaddle", 32, 12, scale=0.001, offset=0.0, minimum=0.0, maximum=1.0, unit="norm"),
                _sig("BrakeSwitch", 44, 1, unit="bool"),
                _sig("SupplyOk", 45, 1, unit="bool"),
                _sig("GearReq", 46, 2, unit="enum"),  # 0=N, 1=D, 2=R
                _sig("AliveCounter", 48, 8, minimum=0, maximum=255),
                _sig("Checksum", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x110,
            name="BMS_PackLimits",
            length=8,
            cycle_time=50,  # 20 Hz
            comment="E12 BMS voltage, current limits, SoC, temp, isolation (max age 150 ms)",
            signals=[
                _sig("PackVoltage_V", 0, 12, scale=0.1, minimum=0.0, maximum=150.0, unit="V"),
                _sig("MaxDisch_A", 12, 10, scale=0.5, minimum=0.0, maximum=300.0, unit="A"),
                _sig("MaxChg_A", 22, 10, scale=0.5, minimum=0.0, maximum=200.0, unit="A"),
                _sig("Soc_pct", 32, 8, scale=0.5, minimum=0.0, maximum=100.0, unit="%"),
                _sig("MaxCellTemp_C", 40, 8, offset=-40, minimum=-40, maximum=120, unit="degC"),
                _sig("IsolationOk", 48, 1, unit="bool"),
                _sig("ContactorClosed", 49, 1, unit="bool"),
                _sig("FaultActive", 50, 1, unit="bool"),
                _sig("AliveCounter", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x120,
            name="VCU_TorqueRequest",
            length=8,
            cycle_time=10,  # 100 Hz
            comment="E12 Signed motor shaft torque command (max age 30 ms)",
            signals=[
                _sig("TorqueCmd_Nm", 0, 16, scale=0.1, is_signed=True, minimum=-60.0, maximum=60.0, unit="Nm"),
                _sig("Direction", 16, 2, unit="enum"),  # 0=N, 1=Fwd, 2=Rev
                _sig("DriveEnable", 18, 1, unit="bool"),
                _sig("Mode", 19, 3, unit="enum"),  # 0=OFF,1=CHECK,2=READY,3=MANUAL,4=TRIAL,5=STOP,6=CHARGE
                _sig("AliveCounter", 48, 8, minimum=0, maximum=255),
                _sig("Checksum", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x130,
            name="INV_Status",
            length=8,
            cycle_time=10,  # 100 Hz
            comment="Inverter feedback: actual torque, motor rpm, temp, faults",
            signals=[
                _sig("ActualTorque_Nm", 0, 16, scale=0.1, is_signed=True, minimum=-80.0, maximum=80.0, unit="Nm"),
                _sig("MotorSpeed_rpm", 16, 16, is_signed=True, minimum=-6000, maximum=6000, unit="rpm"),
                _sig("InverterTemp_C", 32, 8, offset=-40, minimum=-40, maximum=150, unit="degC"),
                _sig("MotorTemp_C", 40, 8, offset=-40, minimum=-40, maximum=180, unit="degC"),
                _sig("FaultFlags", 48, 8),
                _sig("AliveCounter", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x140,
            name="BRK_WheelFeedback",
            length=8,
            cycle_time=10,  # 100 Hz
            comment="E12 Four signed wheel speeds, brake pressure, ABS (max age 40 ms)",
            signals=[
                _sig("WheelFL_kmh", 0, 12, scale=0.1, is_signed=True, minimum=-60.0, maximum=60.0, unit="km/h"),
                _sig("WheelFR_kmh", 12, 12, scale=0.1, is_signed=True, minimum=-60.0, maximum=60.0, unit="km/h"),
                _sig("WheelRL_kmh", 24, 12, scale=0.1, is_signed=True, minimum=-60.0, maximum=60.0, unit="km/h"),
                _sig("WheelRR_kmh", 36, 12, scale=0.1, is_signed=True, minimum=-60.0, maximum=60.0, unit="km/h"),
                _sig("Pressure_bar", 48, 8, scale=0.5, minimum=0.0, maximum=127.5, unit="bar"),
                _sig("AbsActive", 56, 1, unit="bool"),
                _sig("AliveCounter", 57, 7, minimum=0, maximum=127),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x150,
            name="SAF_MonitorHeartbeat",
            length=8,
            cycle_time=20,  # 50 Hz
            comment="E12 Independent Safety Monitor heartbeat & veto (max age 60 ms)",
            signals=[
                _sig("VetoActive", 0, 1, unit="bool"),
                _sig("SafeStopReq", 1, 1, unit="bool"),
                _sig("DoorsLatched", 2, 1, unit="bool"),
                _sig("ChargePlugged", 3, 1, unit="bool"),
                _sig("EstopPressed", 4, 1, unit="bool"),
                _sig("PermittedSpeed_kmh", 8, 8, scale=0.25, minimum=0.0, maximum=63.75, unit="km/h"),
                _sig("VetoReasonCode", 16, 16),
                _sig("AliveCounter", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x160,
            name="ADS_SteerAndBrakeReq",
            length=8,
            cycle_time=10,  # 100 Hz
            comment="E12 Autoware-bridged steer & service brake requests (max age 30 ms)",
            signals=[
                _sig("SteerAngle_rad", 0, 16, scale=0.001, is_signed=True, minimum=-0.8, maximum=0.8, unit="rad"),
                _sig("BrakeDecel_ms2", 16, 12, scale=0.01, minimum=0.0, maximum=10.0, unit="m/s^2"),
                _sig("SteerEnable", 28, 1, unit="bool"),
                _sig("BrakeEnable", 29, 1, unit="bool"),
                _sig("AliveCounter", 48, 8, minimum=0, maximum=255),
                _sig("Checksum", 56, 8, minimum=0, maximum=255),
            ],
        )
    )

    db.messages.append(
        Message(
            frame_id=0x170,
            name="PV_SolarStatus",
            length=8,
            cycle_time=1000,  # 1 Hz
            comment="D11/D12 Rear flexible solar MPPT telemetry",
            signals=[
                _sig("SolarPower_W", 0, 12, scale=0.25, minimum=0.0, maximum=500.0, unit="W"),
                _sig("SolarVoltage_V", 12, 12, scale=0.1, minimum=0.0, maximum=200.0, unit="V"),
                _sig("MpptActive", 24, 1, unit="bool"),
                _sig("PanelTemp_C", 32, 8, offset=-40, minimum=-40, maximum=120, unit="degC"),
            ],
        )
    )

    return db


def main() -> None:
    db = build_database()
    cantools.database.dump_file(db, str(OUT_DBC))
    reloaded = cantools.database.load_file(str(OUT_DBC))
    print(f"Generated and verified {OUT_DBC} with {len(reloaded.messages)} messages.")


if __name__ == "__main__":
    main()
