#!/usr/bin/env python3
"""Compare forecasting algorithms on real ETTh1; reject candidates that fail baseline gates."""
from __future__ import annotations
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real/world/ett/ETTh1.csv"
MODEL_DIR = ROOT / "models/real/ett"
FEATURE_NAMES = ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL", "OT_now",
                 "OT_lag_1", "OT_lag_24", "OT_lag_168", "hour", "day_of_week", "month"]

def load_rows(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    timestamps = [datetime.strptime(r["date"], "%Y-%m-%d %H:%M:%S") for r in rows]
    values = {k: np.asarray([float(r[k]) for r in rows], dtype=np.float64)
              for k in ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL", "OT"]}
    X, y = [], []
    for i in range(168, len(rows) - 1):
        t = timestamps[i]
        X.append([values[k][i] for k in ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL"]]
                 + [values["OT"][i], values["OT"][i-1], values["OT"][i-24],
                    values["OT"][i-168], t.hour, t.weekday(), t.month])
        y.append(values["OT"][i+1])
    return np.asarray(X), np.asarray(y)

def scores(y_true, prediction):
    return {"mae": float(mean_absolute_error(y_true, prediction)),
            "rmse": float(np.sqrt(mean_squared_error(y_true, prediction))),
            "r2": float(r2_score(y_true, prediction))}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, default=MODEL_DIR)
    args = parser.parse_args()
    X, y = load_rows(args.data)
    n = len(y)
    train_end, val_end = int(n * .70), int(n * .85)
    X_train, y_train = X[:train_end], y[:train_end]
    X_val, y_val = X[train_end:val_end], y[train_end:val_end]
    X_test, y_test = X[val_end:], y[val_end:]
    validation_baseline = scores(y_val, X_val[:, 6])
    test_baseline = scores(y_test, X_test[:, 6])

    candidates = {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "HistGradientBoostingRegressor": HistGradientBoostingRegressor(
            max_iter=180, learning_rate=.06, max_leaf_nodes=15,
            l2_regularization=1.0, random_state=42),
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=160, min_samples_leaf=2, max_features=.8,
            n_jobs=-1, random_state=42),
        "ExtraTreesRegressor": ExtraTreesRegressor(
            n_estimators=160, min_samples_leaf=2, max_features=.8,
            n_jobs=-1, random_state=42),
    }
    validation_scores = {}
    for name, candidate in candidates.items():
        candidate.fit(X_train, y_train)
        validation_scores[name] = scores(y_val, candidate.predict(X_val))
    selected_name = min(validation_scores, key=lambda name: validation_scores[name]["mae"])
    selected = candidates[selected_name]
    selected.fit(np.vstack([X_train, X_val]), np.concatenate([y_train, y_val]))
    prediction = selected.predict(X_test)
    test_scores = scores(y_test, prediction)

    validation_gate = validation_scores[selected_name]["mae"] < validation_baseline["mae"]
    test_gate = test_scores["mae"] < test_baseline["mae"]
    promoted = bool(validation_gate and test_gate)
    metrics = {
        "dataset": "ETTh1", "source": "https://github.com/zhouhaoyi/ETDataset",
        "license": "CC BY-ND 4.0; raw dataset redistributed unchanged",
        "task": "next-hour transformer oil-temperature forecasting", "target": "OT",
        "features": FEATURE_NAMES,
        "split": {"train": train_end, "validation": val_end-train_end, "test": len(y_test),
                  "method": "chronological; no random shuffling"},
        "selection_metric": "validation MAE",
        "validation_baseline": validation_baseline,
        "validation_scores": validation_scores,
        "selected_model": selected_name,
        "test": test_scores,
        "persistence_baseline": test_baseline,
        "promotion_gates": {"validation_beats_persistence": validation_gate,
                            "test_beats_persistence": test_gate},
        "promotion_status": "approved_for_transfer_benchmark_only" if promoted else "not_promoted_baseline_not_beaten",
        "relative_mae_improvement_percent": (test_baseline["mae"]-test_scores["mae"])/test_baseline["mae"]*100.0,
        "warning": "Transfer benchmark only. Not a petrochemical asset model and not site-calibrated.",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": selected, "model_name": selected_name,
                 "features": FEATURE_NAMES, "target": "OT", "dataset": "ETTh1",
                 "data_class": "public_real_transfer_benchmark",
                 "promotion_status": metrics["promotion_status"]},
                args.output / "ett_ot_forecast.joblib")
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
