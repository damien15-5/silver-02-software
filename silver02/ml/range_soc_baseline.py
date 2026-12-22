"""Trainable baseline ML model for Silver 02 energy consumption (Wh/km) & range prediction.

Generates labeled synthetic drive-cycle logs using Silver 02's physics simulator
so the ML pipeline works end-to-end immediately — swap in real logged CSV/MDF4
drives from Google Drive/Kaggle once the vehicle is running!
"""

from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from silver02.engineering.physics_sim import VehicleParams, run_synthetic_lagos_cycle


def build_synthetic_dataset(n_trips: int = 120, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    X = []
    y = []
    for _ in range(n_trips):
        avg_spd = float(rng.uniform(10.0, 44.0))
        grade = float(rng.uniform(-3.0, 6.0))
        aux_kw = float(rng.uniform(0.35, 1.85))
        solar_w = float(rng.uniform(0.0, 120.0))
        stops_per_km = float(rng.uniform(0.0, 5.0))
        mass = float(rng.uniform(650.0, 770.0))

        # Build a short multi-segment trip matching those stats
        seg_dur = 25.0
        n_segs = 4
        cycle = []
        for i in range(n_segs):
            if stops_per_km > 1.5 and i % 2 == 1:
                cycle.append((6.0, 0.0))
            cycle.append((seg_dur, min(45.0, max(6.0, avg_spd + float(rng.normal(0, 3.0))))))

        res = run_synthetic_lagos_cycle(
            cycle,
            grade_pct=grade,
            aux_kw=aux_kw,
            solar_w=solar_w,
            dt_s=0.25,
            params=VehicleParams(mass_kg=mass),
        )
        X.append([avg_spd, grade, aux_kw, solar_w, stops_per_km, mass])
        y.append(res["wh_per_km"])
    return np.asarray(X, dtype=float), np.asarray(y, dtype=float)


def train_and_evaluate_range_model(n_trips: int = 120, seed: int = 42) -> Tuple[RandomForestRegressor, Dict[str, float]]:
    X, y = build_synthetic_dataset(n_trips=n_trips, seed=seed)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=seed)
    model = RandomForestRegressor(n_estimators=120, max_depth=10, random_state=seed)
    model.fit(X_tr, y_tr)
    preds = model.predict(X_te)
    mae = float(mean_absolute_error(y_te, preds))
    r2 = float(r2_score(y_te, preds))
    rmse = float(math.sqrt(np.mean((y_te - preds) ** 2)))
    return model, {
        "n_train": len(X_tr),
        "n_test": len(X_te),
        "mae_wh_km": round(mae, 2),
        "rmse_wh_km": round(rmse, 2),
        "r2": round(r2, 4),
    }


def predict_remaining_km(
    model: RandomForestRegressor,
    soc_fraction: float,
    avg_spd_kmh: float,
    grade_pct: float,
    aux_kw: float,
    solar_w: float,
    stops_per_km: float,
    mass_kg: float = 742.0,
    usable_wh: float = 6789.12,
) -> Tuple[float, float]:
    wh_km = float(model.predict(np.asarray([[avg_spd_kmh, grade_pct, aux_kw, solar_w, stops_per_km, mass_kg]]))[0])
    wh_km = max(40.0, wh_km)
    rem_km = (max(0.0, min(1.0, soc_fraction)) * usable_wh) / wh_km
    return round(wh_km, 2), round(rem_km, 2)
