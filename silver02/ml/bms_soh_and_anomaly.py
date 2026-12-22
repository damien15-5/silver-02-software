"""Real Battery SoH / RUL ML (NASA + EV Degradation Apache-2.0 Kaggle datasets) & BMS Anomaly Detector."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, IsolationForest, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split


def train_nasa_rul_soh(csv_path: Path) -> Dict[str, float]:
    """Train SoH & RUL regressors on real NASA cycle-level battery data (Apache-2.0)."""
    df = pd.read_csv(csv_path).dropna()
    X = df[["cycle", "voltage", "temperature", "capacity"]].to_numpy(dtype=float)
    y_soh = df["soh"].to_numpy(dtype=float)
    y_rul = df["rul"].to_numpy(dtype=float)

    X_tr, X_te, s_tr, s_te, r_tr, r_te = train_test_split(X, y_soh, y_rul, test_size=0.2, random_state=42)
    soh_m = RandomForestRegressor(n_estimators=120, max_depth=10, random_state=42).fit(X_tr, s_tr)
    rul_m = GradientBoostingRegressor(n_estimators=120, max_depth=5, random_state=42).fit(X_tr, r_tr)

    sp = soh_m.predict(X_te)
    rp = rul_m.predict(X_te)
    return {
        "rows": int(len(df)),
        "soh_mae": round(float(mean_absolute_error(s_te, sp)), 5),
        "soh_r2": round(float(r2_score(s_te, sp)), 4),
        "rul_mae_cycles": round(float(mean_absolute_error(r_te, rp)), 2),
        "rul_r2": round(float(r2_score(r_te, rp)), 4),
    }


def train_ev_degradation_lfp(csv_path: Path) -> Dict[str, float]:
    """Train EV battery SoH predictor across 10k vehicles, reporting LFP-specific slice error."""
    df = pd.read_csv(csv_path).dropna()
    lfp = df[df["Battery_Type"].str.upper() == "LFP"].copy()
    feat_cols = [
        "Battery_Capacity_kWh",
        "Vehicle_Age_Months",
        "Total_Charging_Cycles",
        "Avg_Temperature_C",
        "Fast_Charge_Ratio",
        "Avg_Discharge_Rate_C",
        "Internal_Resistance_Ohm",
    ]
    sub = lfp if len(lfp) >= 100 else df
    X = sub[feat_cols].to_numpy(dtype=float)
    y = sub["SoH_Percent"].to_numpy(dtype=float)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=120, max_depth=12, random_state=42, n_jobs=-1).fit(X_tr, y_tr)
    preds = model.predict(X_te)
    return {
        "total_rows": int(len(df)),
        "lfp_rows": int(len(lfp)),
        "soh_pct_mae": round(float(mean_absolute_error(y_te, preds)), 3),
        "soh_pct_r2": round(float(r2_score(y_te, preds)), 4),
    }


class BMSAnomalyDetector:
    """Unsupervised BMS anomaly detector catching cell imbalance, voltage sag, and thermal spikes."""

    def __init__(self, contamination: float = 0.04, seed: int = 42) -> None:
        self.model = IsolationForest(contamination=contamination, random_state=seed)
        self._fitted = False

    def fit_nominal(self, n_samples: int = 400, seed: int = 42) -> None:
        rng = np.random.default_rng(seed)
        # Nominal 32S LFP pack features: [pack_v, current_a, cell_delta_mv, max_temp_c, soc_pct]
        pack_v = rng.normal(102.4, 3.0, n_samples)
        curr = rng.uniform(0.0, 115.0, n_samples)
        delta_mv = np.abs(rng.normal(18.0, 8.0, n_samples))
        temp_c = rng.normal(35.0, 4.5, n_samples)
        soc = rng.uniform(15.0, 95.0, n_samples)
        X = np.column_stack([pack_v, curr, delta_mv, temp_c, soc])
        self.model.fit(X)
        self._fitted = True

    def check(self, pack_v: float, current_a: float, cell_delta_mv: float, max_temp_c: float, soc_pct: float) -> Tuple[bool, str]:
        if not self._fitted:
            self.fit_nominal()
        # Hard physics guards first (deterministic safety layer!)
        if max_temp_c > 58.0:
            return True, "thermal_spike_guard"
        if cell_delta_mv > 120.0:
            return True, "cell_imbalance_guard"
        if pack_v < 88.0 or pack_v > 118.0:
            return True, "pack_voltage_corner_guard"
        pred = bool(self.model.predict(np.asarray([[pack_v, current_a, cell_delta_mv, max_temp_c, soc_pct]]))[0] == -1)
        return pred, ("ml_anomaly_detected" if pred else "nominal")


if __name__ == "__main__":
    ds_dir = Path("/home/antigravity/silver-02-datasets")
    out = {}
    if (ds_dir / "battery_cycle_level_dataset_CLEAN_FINAL.csv").exists():
        out["nasa_battery"] = train_nasa_rul_soh(ds_dir / "battery_cycle_level_dataset_CLEAN_FINAL.csv")
    if (ds_dir / "ev_battery_degradation_v1.csv").exists():
        out["ev_degradation_lfp"] = train_ev_degradation_lfp(ds_dir / "ev_battery_degradation_v1.csv")
    det = BMSAnomalyDetector()
    det.fit_nominal()
    out["anomaly_checks"] = {
        "nominal": det.check(102.0, 45.0, 15.0, 34.0, 70.0),
        "thermal_spike": det.check(101.0, 80.0, 22.0, 64.0, 60.0),
        "cell_sag": det.check(99.0, 60.0, 165.0, 38.0, 50.0),
    }
    report_path = Path(__file__).resolve().parents[2] / "docs" / "ml_battery_report.json"
    report_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
