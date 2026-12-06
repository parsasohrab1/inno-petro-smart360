# PetroMind 360 ML training

## First real-data benchmark

ETTh1 is a real-world electricity-transformer time series, not petrochemical plant telemetry. It establishes a reproducible forecasting baseline for transferable methods in PetroMonitor/PetroOptimize.

Install: `pip install -r requirements.txt`
Train: `python ml/train_ett_forecast.py`

Outputs:
- `models/real/ett/ett_ot_forecast.joblib`
- `models/real/ett/metrics.json`

The script uses a chronological 70/15/15 train/validation/test split, predicts the next hour's transformer oil temperature, and compares against a persistence baseline. A successful benchmark does not establish validity for petrochemical assets; site tags, calibration, operating context and independent site validation are required.
