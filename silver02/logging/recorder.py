"""Black-box rolling ring buffer with protected pre-fault snapshot export (E13)."""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any, Deque, Dict, List


class BlackBoxRecorder:
    def __init__(self, window_s: float = 30.0, sample_hz: float = 10.0) -> None:
        self.maxlen = max(1, int(round(window_s * sample_hz)))
        self._ring: Deque[Dict[str, Any]] = deque(maxlen=self.maxlen)
        self.snapshots: List[Dict[str, Any]] = []

    def append(self, frame: Dict[str, Any]) -> None:
        self._ring.append(dict(frame))

    def trigger_fault_snapshot(self, fault_code: str, out_dir: Path | None = None) -> Dict[str, Any]:
        snap = {
            "fault_code": fault_code,
            "frame_count": len(self._ring),
            "frames": list(self._ring),
        }
        self.snapshots.append(snap)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            path = out_dir / f"snapshot_{len(self.snapshots):03d}_{fault_code}.json"
            path.write_text(json.dumps(snap, indent=2), encoding="utf-8")
        return snap
