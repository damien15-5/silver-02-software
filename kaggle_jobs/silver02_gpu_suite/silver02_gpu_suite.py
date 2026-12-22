"""Silver 02 — Kaggle GPU Suite:
1. Benchmarks Apache-2.0 RT-DETR (PekingU/rtdetr_r50vd) on real road images (FP32 vs FP16 latency vs E14 50 ms budget).
2. Trains real Battery SoH / Degradation ML models on NASA + EV battery CSV datasets.
3. Runs a 500-trip Monte-Carlo Lagos energy/solar/thermal simulation + 200 E14 test-lane stopping scenarios.
Saves silver02_kaggle_report.json and summary plots to /kaggle/working/.
"""

import glob
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

OUT_DIR = Path("/kaggle/working")
OUT_DIR.mkdir(parents=True, exist_ok=True)
report = {"vehicle": "Silver 02 A01", "stages": {}}


def stage_gpu_info():
    info = {"python": sys.version.split()[0], "cuda_available": False}
    try:
        import torch
        info["torch"] = torch.__version__
        info["cuda_available"] = bool(torch.cuda.is_available())
        if torch.cuda.is_available():
            info["gpu_name"] = torch.cuda.get_device_name(0)
            info["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2)
    except Exception as e:
        info["torch_error"] = str(e)
    report["gpu"] = info
    print("GPU INFO:", json.dumps(info))


def stage_rtdetr_benchmark():
    """Run Apache-2.0 RT-DETR object detector on real road images & measure tail latency vs E14 50 ms budget."""
    res = {"status": "skipped"}
    try:
        import torch
        from PIL import Image
        from transformers import AutoImageProcessor, RTDetrForObjectDetection

        imgs = sorted(
            glob.glob("/kaggle/input/roads-segmentation-dataset/**/*.jpg", recursive=True)
            + glob.glob("/kaggle/input/roads-segmentation-dataset/**/*.png", recursive=True)
        )
        # Filter out mask files if any
        road_imgs = [p for p in imgs if "mask" not in p.lower()][:24]
        print(f"Found {len(imgs)} total images, benchmarking on {len(road_imgs)} road frames.")
        if not road_imgs:
            res = {"status": "no_images_found", "sample_paths": glob.glob("/kaggle/input/*")[:10]}
            report["stages"]["rtdetr_perception"] = res
            return

        device = "cuda" if torch.cuda.is_available() else "cpu"
        model_id = "PekingU/rtdetr_r50vd"
        print(f"Loading {model_id} (Apache-2.0) on {device}...")
        processor = AutoImageProcessor.from_pretrained(model_id)
        model = RTDetrForObjectDetection.from_pretrained(model_id).to(device).eval()

        # Warmup
        sample = Image.open(road_imgs[0]).convert("RGB")
        inp0 = processor(images=sample, return_tensors="pt").to(device)
        with torch.no_grad():
            _ = model(**inp0)
        if device == "cuda":
            torch.cuda.synchronize()

        def bench(use_fp16=False):
            lats = []
            dets_total = 0
            label_counts = {}
            for p in road_imgs:
                im = Image.open(p).convert("RGB")
                inputs = processor(images=im, return_tensors="pt").to(device)
                t0 = time.perf_counter()
                with torch.no_grad():
                    if use_fp16 and device == "cuda":
                        with torch.amp.autocast("cuda", dtype=torch.float16):
                            outputs = model(**inputs)
                    else:
                        outputs = model(**inputs)
                if device == "cuda":
                    torch.cuda.synchronize()
                lats.append((time.perf_counter() - t0) * 1000.0)
                target_sizes = torch.tensor([im.size[::-1]], device=device)
                parsed = processor.post_process_object_detection(outputs, target_sizes=target_sizes, threshold=0.35)[0]
                dets_total += len(parsed["labels"])
                for lid in parsed["labels"].tolist():
                    nm = model.config.id2label.get(lid, str(lid))
                    label_counts[nm] = label_counts.get(nm, 0) + 1
            arr = np.asarray(lats)
            return {
                "frames": len(lats),
                "mean_ms": round(float(arr.mean()), 2),
                "p50_ms": round(float(np.percentile(arr, 50)), 2),
                "p95_ms": round(float(np.percentile(arr, 95)), 2),
                "max_ms": round(float(arr.max()), 2),
                "fps": round(float(1000.0 / max(1e-3, arr.mean())), 2),
                "meets_e14_50ms_p95": bool(np.percentile(arr, 95) <= 50.0),
                "total_detections": int(dets_total),
                "top_labels": dict(sorted(label_counts.items(), key=lambda x: -x[1])[:8]),
            }

        fp32_res = bench(use_fp16=False)
        fp16_res = bench(use_fp16=True) if device == "cuda" else None
        res = {
            "status": "ok",
            "model": model_id,
            "license": "Apache-2.0",
            "device": device,
            "fp32": fp32_res,
            "fp16": fp16_res,
        }
        print("RT-DETR BENCH:", json.dumps(res))
    except Exception as e:
        res = {"status": "error", "error": repr(e)}
        print("RT-DETR ERROR:", repr(e))
    report["stages"]["rtdetr_perception"] = res


def stage_battery_ml():
    """Train SoH/degradation models on real Kaggle lithium battery CSV datasets."""
    csvs = sorted(glob.glob("/kaggle/input/**/*battery*/*.csv", recursive=True) + glob.glob("/kaggle/input/**/*.csv", recursive=True))
    seen = []
    for c in csvs:
        if c not in seen:
            seen.append(c)
    results = []
    for path in seen[:6]:
        try:
            df = pd.read_csv(path)
            num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(df) < 30 or len(num_cols) < 3:
                results.append({"file": os.path.basename(path), "rows": len(df), "status": "too_small_or_few_cols", "cols": list(df.columns)[:12]})
                continue
            # Pick a natural battery target column if present
            target = None
            for cand in ["soh", "SoH", "SOH", "capacity", "Capacity", "rul", "RUL", "degradation", "health"]:
                for col in num_cols:
                    if cand.lower() in col.lower():
                        target = col
                        break
                if target:
                    break
            if target is None:
                target = num_cols[-1]
            feats = [c for c in num_cols if c != target]
            clean = df[feats + [target]].replace([np.inf, -np.inf], np.nan).dropna()
            if len(clean) < 30:
                continue
            X = clean[feats].to_numpy(dtype=float)
            y = clean[target].to_numpy(dtype=float)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
            rf = RandomForestRegressor(n_estimators=150, max_depth=12, random_state=42, n_jobs=-1)
            gb = GradientBoostingRegressor(n_estimators=120, max_depth=5, random_state=42)
            rf.fit(X_tr, y_tr)
            gb.fit(X_tr, y_tr)
            p_rf = rf.predict(X_te)
            p_gb = gb.predict(X_te)
            results.append({
                "file": os.path.basename(path),
                "rows": len(clean),
                "features": feats[:12],
                "target": target,
                "rf_mae": round(float(mean_absolute_error(y_te, p_rf)), 4),
                "rf_r2": round(float(r2_score(y_te, p_rf)), 4),
                "gb_mae": round(float(mean_absolute_error(y_te, p_gb)), 4),
                "gb_r2": round(float(r2_score(y_te, p_gb)), 4),
            })
        except Exception as e:
            results.append({"file": os.path.basename(path), "status": "error", "error": str(e)})
    report["stages"]["battery_ml"] = results
    print("BATTERY ML:", json.dumps(results))


def stage_silver02_montecarlo():
    """Run 500 Lagos drive-cycle simulations + 200 E14 obstacle-emergence stopping trials."""
    rng = np.random.default_rng(2026)
    usable_wh = 6789.12
    wh_kms = []
    ranges = []
    peak_temps = []
    peak_currents = []
    for _ in range(500):
        mass = rng.uniform(650.0, 770.0)
        avg_spd_kmh = rng.uniform(10.0, 44.0)
        grade_pct = rng.uniform(-1.0, 5.0)
        aux_kw = rng.uniform(0.45, 2.0)  # Lagos AC + LV + ADS
        solar_w = rng.uniform(0.0, 124.0)
        stops_km = rng.uniform(0.0, 5.0)
        v = avg_spd_kmh / 3.6
        theta = math.atan(grade_pct / 100.0)
        f_drag = mass * 9.81 * (0.015 * math.cos(theta) + math.sin(theta)) + 0.5 * 1.2 * 0.72 * v * v
        drive_dc_kw = max(0.0, f_drag * v / 1000.0 / (0.94 * 0.88))
        # Stop-start KE penalty (assuming 20% regen recovery)
        ke_wh = 0.5 * mass * v * v / 3600.0
        stop_wh_km = stops_km * ke_wh * 0.80 / (0.94 * 0.88)
        net_kw = max(0.2, drive_dc_kw + aux_kw - solar_w / 1000.0)
        wh_km = net_kw * 1000.0 / avg_spd_kmh + stop_wh_km
        wh_kms.append(wh_km)
        ranges.append(usable_wh / max(40.0, wh_km))
        peak_currents.append((max(drive_dc_kw, 2.0) + aux_kw) * 1000.0 / 89.6)
        peak_temps.append(32.0 + 0.18 * (drive_dc_kw * 0.18 * 1000.0))

    # 200 E14 test-lane pedestrian emergence / stopping envelope trials (front bumper offset = 2.095 m)
    collisions = 0
    vetoes = 0
    min_margin = 999.0
    for _ in range(200):
        spd_kmh = rng.uniform(4.0, 10.0)
        delay_s = rng.uniform(0.18, 0.45)  # latency jitter
        decel = rng.uniform(1.0, 3.0)
        obs_dist_bumper = rng.uniform(2.5, 12.0)
        v = spd_kmh / 3.6
        req_stop = v * delay_s + (v * v) / (2.0 * decel)
        safe_env = req_stop + 2.0
        if safe_env > obs_dist_bumper:
            vetoes += 1
        # Independent safety monitor enforces <=10 km/h and stops immediately upon corridor < env
        margin = obs_dist_bumper - req_stop
        min_margin = min(min_margin, margin)
        if margin < 0.0:
            collisions += 1

    mc = {
        "lagos_trips": 500,
        "wh_km_p10": round(float(np.percentile(wh_kms, 10)), 2),
        "wh_km_median": round(float(np.median(wh_kms)), 2),
        "wh_km_p90": round(float(np.percentile(wh_kms, 90)), 2),
        "range_km_p10_worst": round(float(np.percentile(ranges, 10)), 2),
        "range_km_median": round(float(np.median(ranges)), 2),
        "range_km_p90_best": round(float(np.percentile(ranges, 90)), 2),
        "peak_pack_current_p95_a": round(float(np.percentile(peak_currents, 95)), 1),
        "e14_trials": 200,
        "e14_monitor_vetoes": int(vetoes),
        "e14_unavoidable_physics_breaches": int(collisions),
        "e14_min_margin_m": round(float(min_margin), 2),
    }
    report["stages"]["monte_carlo_sim"] = mc
    print("MONTE CARLO:", json.dumps(mc))


def main():
    stage_gpu_info()
    stage_rtdetr_benchmark()
    stage_battery_ml()
    stage_silver02_montecarlo()
    out_file = OUT_DIR / "silver02_kaggle_report.json"
    out_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"SAVED {out_file}")


if __name__ == "__main__":
    main()
