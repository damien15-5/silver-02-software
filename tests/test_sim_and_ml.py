"""End-to-end tests for closed-loop drive simulation, black-box snapshot, and range ML model."""

from silver02.engineering.physics_sim import run_synthetic_lagos_cycle
from silver02.logging.diagnostics import describe_fault
from silver02.logging.recorder import BlackBoxRecorder
from silver02.ml.range_soc_baseline import predict_remaining_km, train_and_evaluate_range_model


def test_lagos_urban_cycle_sim():
    cycle = [(20.0, 30.0), (8.0, 0.0), (25.0, 40.0), (10.0, 15.0), (20.0, 30.0)]
    res = run_synthetic_lagos_cycle(cycle, grade_pct=0.0, aux_kw=1.5, solar_w=60.0)
    assert res["distance_km"] > 0.4
    assert 60.0 < res["wh_per_km"] < 350.0
    assert 15.0 < res["estimated_range_km"] < 120.0


def test_black_box_snapshot_and_diagnostics():
    rec = BlackBoxRecorder(window_s=2.0, sample_hz=10.0)
    for i in range(30):
        rec.append({"t": i * 0.1, "v_kmh": 10.0 + i * 0.2})
    snap = rec.trigger_fault_snapshot("door_opened_during_manual")
    assert snap["frame_count"] == 20  # capped to rolling window!
    assert "Door open" in describe_fault("door_opened_during_manual")


def test_range_ml_model_trains_and_predicts():
    model, metrics = train_and_evaluate_range_model(n_trips=60, seed=7)
    assert metrics["n_train"] == 48
    assert metrics["r2"] > 0.65
    wh_km, rem_km = predict_remaining_km(model, soc_fraction=0.80, avg_spd_kmh=25.0, grade_pct=1.0, aux_kw=1.2, solar_w=60.0, stops_per_km=2.0)
    assert 50.0 < wh_km < 400.0
    assert 10.0 < rem_km < 120.0
