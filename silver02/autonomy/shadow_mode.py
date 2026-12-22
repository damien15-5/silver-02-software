"""E10 Shadow-mode logger: compares proposed AI commands vs actual manual driver without actuator access."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List


class ShadowModeLogger:
    def __init__(self) -> None:
        self.records: List[Dict[str, float]] = []

    def record(
        self,
        t_s: float,
        human_speed_kmh: float,
        human_steer_rad: float,
        ai_speed_kmh: float,
        ai_steer_rad: float,
        ai_vetoed: bool,
    ) -> None:
        # Strictly observational — never returns an actuator command!
        self.records.append({
            "t_s": round(t_s, 3),
            "human_speed_kmh": round(human_speed_kmh, 3),
            "human_steer_rad": round(human_steer_rad, 4),
            "ai_speed_kmh": round(ai_speed_kmh, 3),
            "ai_steer_rad": round(ai_steer_rad, 4),
            "speed_delta_kmh": round(ai_speed_kmh - human_speed_kmh, 3),
            "steer_delta_rad": round(ai_steer_rad - human_steer_rad, 4),
            "ai_vetoed": float(ai_vetoed),
        })

    def summary(self) -> Dict[str, float]:
        if not self.records:
            return {"count": 0}
        n = len(self.records)
        mae_spd = sum(abs(r["speed_delta_kmh"]) for r in self.records) / n
        mae_str = sum(abs(r["steer_delta_rad"]) for r in self.records) / n
        vetoes = sum(int(r["ai_vetoed"]) for r in self.records)
        return {
            "count": n,
            "mae_speed_kmh": round(mae_spd, 3),
            "mae_steer_rad": round(mae_str, 4),
            "veto_count": vetoes,
        }

    def export_jsonl(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            for rec in self.records:
                f.write(json.dumps(rec) + "\n")
