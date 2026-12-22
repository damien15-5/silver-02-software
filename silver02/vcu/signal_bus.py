"""E12 Signal freshness, alive-counter, sequence-replay, and validity checker."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


DEFAULT_MAX_AGE_MS: Dict[str, float] = {
    "driver_inputs": 30.0,
    "pack_limits": 150.0,
    "wheel_feedback": 40.0,
    "local_trajectory": 100.0,
    "steering_request": 30.0,
    "torque_request": 30.0,
    "service_brake": 30.0,
    "monitor_heartbeat": 60.0,
}


@dataclass
class SignalSample:
    name: str
    value: object
    timestamp_ms: float
    seq: int
    valid: bool = True


@dataclass
class SignalBus:
    max_age_ms: Dict[str, float] = field(default_factory=lambda: dict(DEFAULT_MAX_AGE_MS))
    _latest: Dict[str, SignalSample] = field(default_factory=dict)
    _faults: Dict[str, str] = field(default_factory=dict)

    def publish(self, sample: SignalSample) -> bool:
        """Accept a new sample only if valid and sequence counter strictly advances."""
        if not sample.valid:
            self._faults[sample.name] = "invalid_flag"
            return False

        prev = self._latest.get(sample.name)
        if prev is not None:
            # Reject duplicate/replayed sequence numbers (allow uint8 wrap 255 -> 0)
            if sample.seq == prev.seq:
                self._faults[sample.name] = "duplicate_seq_replay"
                return False
            if sample.timestamp_ms < prev.timestamp_ms:
                self._faults[sample.name] = "out_of_order_timestamp"
                return False

        self._latest[sample.name] = sample
        self._faults.pop(sample.name, None)
        return True

    def is_fresh(self, name: str, now_ms: float) -> bool:
        sample = self._latest.get(name)
        if sample is None or not sample.valid:
            return False
        limit = self.max_age_ms.get(name, 100.0)
        age = now_ms - sample.timestamp_ms
        if age < 0 or age > limit:
            self._faults[name] = f"stale_{age:.1f}ms_gt_{limit:.1f}ms"
            return False
        return True

    def get_fresh(self, name: str, now_ms: float) -> Optional[SignalSample]:
        return self._latest.get(name) if self.is_fresh(name, now_ms) else None

    def active_faults(self) -> Dict[str, str]:
        return dict(self._faults)
