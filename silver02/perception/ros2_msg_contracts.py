"""Autoware Control.msg / Lateral.msg / Longitudinal.msg & ROS 2 Humble QoS contracts (E20).

Pure-Python mirror so control/planning pipelines run and pass tests everywhere
(cloud VM, Colab, CI) without requiring ROS 2 installed, and serialize identically
to Autoware message topics when bridged into ROS 2 Humble.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict


@dataclass
class LateralCmd:
    stamp_s: float
    control_time_s: float
    steering_tire_angle_rad: float
    steering_tire_rotation_rate_rad_s: float
    is_defined_steering_tire_rotation_rate: bool = True


@dataclass
class LongitudinalCmd:
    stamp_s: float
    control_time_s: float
    velocity_m_s: float
    acceleration_m_s2: float
    jerk_m_s3: float = 0.0
    is_defined_acceleration: bool = True
    is_defined_jerk: bool = False


@dataclass
class AutowareControlCmd:
    stamp_s: float
    control_time_s: float
    lateral: LateralCmd
    longitudinal: LongitudinalCmd

    def is_expired(self, now_s: float, lifespan_s: float = 0.100) -> bool:
        age = now_s - self.stamp_s
        return age < 0.0 or age > lifespan_s

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


# Recommended ROS 2 Humble QoS profiles per E12/E20
ROS2_QOS_PROFILES: Dict[str, Dict[str, object]] = {
    "control_cmd": {
        "reliability": "RELIABLE",
        "durability": "VOLATILE",
        "depth": 1,
        "deadline_ms": 30,
        "lifespan_ms": 30,
        "liveliness": "AUTOMATIC",
    },
    "local_trajectory": {
        "reliability": "RELIABLE",
        "durability": "VOLATILE",
        "depth": 1,
        "deadline_ms": 100,
        "lifespan_ms": 100,
        "liveliness": "AUTOMATIC",
    },
    "sensor_stream": {
        "reliability": "BEST_EFFORT",
        "durability": "VOLATILE",
        "depth": 5,
        "deadline_ms": 50,
        "lifespan_ms": 100,
        "liveliness": "AUTOMATIC",
    },
    "monitor_heartbeat": {
        "reliability": "RELIABLE",
        "durability": "VOLATILE",
        "depth": 1,
        "deadline_ms": 60,
        "lifespan_ms": 60,
        "liveliness": "MANUAL_BY_TOPIC",
    },
}
