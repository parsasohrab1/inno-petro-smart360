# Trained model outputs

The GitHub Actions workflow trains the ETTh1 real-data transfer benchmark and uploads:
- `ett_ot_forecast.joblib`
- `metrics.json`

Download the artifact named `petromind360-ett-real-data-model` from the successful workflow run. The model is a research benchmark for transformer oil-temperature forecasting, not a petrochemical-site model.


## Latest evaluation decision
The latest multi-algorithm run selected Ridge by validation MAE, but it did **not** beat the persistence baseline on validation. The test MAE was lower than persistence, but the model failed the pre-defined validation gate and is marked `not_promoted_baseline_not_beaten`. Keep it as a research artifact only; do not deploy it.

Latest artifact: https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47648489919/artifacts/15986747980
