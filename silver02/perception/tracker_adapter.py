"""Radar-camera association & uncertainty-aware multi-object tracker stub (E15).

Implements E15 rule: never delete an uncertain track immediately and treat its
space as verified free — retain occluded hypotheses briefly with growing covariance.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Detection:
    x_m: float
    y_m: float
    vx_m_s: float = 0.0
    vy_m_s: float = 0.0
    label: str = "obstacle"
    confidence: float = 0.9
    source: str = "camera"  # camera | radar | fused
    timestamp_s: float = 0.0


@dataclass
class Track:
    track_id: int
    x_m: float
    y_m: float
    vx_m_s: float
    vy_m_s: float
    label: str
    last_seen_s: float
    missed_frames: int = 0
    uncertainty_m: float = 0.25
    status: str = "confirmed"  # confirmed | occluded_retained

    def ttc_s(self, ego_vx_m_s: float) -> float:
        rel_closing = ego_vx_m_s - self.vx_m_s
        if self.x_m <= 0.0 or rel_closing <= 0.05:
            return math.inf
        return self.x_m / rel_closing


class ConservativeTracker:
    def __init__(self, assoc_dist_m: float = 1.8, max_retain_misses: int = 6) -> None:
        self.assoc_dist_m = assoc_dist_m
        self.max_retain_misses = max_retain_misses
        self._next_id = 1
        self.tracks: Dict[int, Track] = {}

    def update(self, detections: List[Detection], now_s: float, dt_s: float) -> List[Track]:
        # Predict existing tracks forward
        for tr in self.tracks.values():
            tr.x_m += tr.vx_m_s * dt_s
            tr.y_m += tr.vy_m_s * dt_s

        matched_ids = set()
        for det in detections:
            best_id = None
            best_d = self.assoc_dist_m
            for tid, tr in self.tracks.items():
                if tid in matched_ids:
                    continue
                d = math.hypot(det.x_m - tr.x_m, det.y_m - tr.y_m)
                if d < best_d:
                    best_d = d
                    best_id = tid
            if best_id is not None:
                tr = self.tracks[best_id]
                # Fuse smoothly (radar velocity weighted higher if present)
                alpha = 0.7 if det.source == "radar" else 0.5
                tr.x_m = 0.6 * det.x_m + 0.4 * tr.x_m
                tr.y_m = 0.6 * det.y_m + 0.4 * tr.y_m
                tr.vx_m_s = alpha * det.vx_m_s + (1.0 - alpha) * tr.vx_m_s
                tr.vy_m_s = alpha * det.vy_m_s + (1.0 - alpha) * tr.vy_m_s
                tr.last_seen_s = now_s
                tr.missed_frames = 0
                tr.uncertainty_m = max(0.15, 0.25 if det.source == "radar" else 0.35)
                tr.status = "confirmed"
                matched_ids.add(best_id)
            else:
                tid = self._next_id
                self._next_id += 1
                self.tracks[tid] = Track(
                    track_id=tid,
                    x_m=det.x_m,
                    y_m=det.y_m,
                    vx_m_s=det.vx_m_s,
                    vy_m_s=det.vy_m_s,
                    label=det.label,
                    last_seen_s=now_s,
                    uncertainty_m=0.35 if det.source == "camera" else 0.25,
                )
                matched_ids.add(tid)

        # Retain occluded tracks with growing uncertainty (E15 rule)
        to_drop = []
        for tid, tr in self.tracks.items():
            if tid not in matched_ids:
                tr.missed_frames += 1
                tr.uncertainty_m += 0.30
                tr.status = "occluded_retained"
                if tr.missed_frames > self.max_retain_misses:
                    to_drop.append(tid)
        for tid in to_drop:
            del self.tracks[tid]

        return list(self.tracks.values())
