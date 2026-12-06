# Chemical-process anomaly detection: data strategy

## Decision

Use the TUM continuous-distillation dataset (Zenodo 17628963) as the first real measured process dataset for PetroMonitor AD. It has normal and anomalous experiments, explicit event metadata and 30-second multivariate records. The dataset is a laboratory mini-plant operated in an industry-like manner; it is not commercial refinery/petrochemical historian data.

Use NoBOOM as a second, heterogeneous benchmark after per-subset provenance review. Use batch distillation as a separate benchmark. Do not pool all three into one model without scenario-aware feature mapping and group-level validation.

## Candidate sources reviewed

| Dataset | Measurement setting | Data and labels | License/access | Decision |
|---|---|---|---|---|
| TUM continuous distillation, Zenodo 17628963 | Continuous lab mini-plant | 28 experiments; 3 process scenarios; normal/anomaly series; 30-second rows; YAML anomaly metadata | CC BY 4.0; open | Priority 1 |
| NoBOOM (NeurIPS 2025; Kaggle) | Industrial partner BASF + lab/pilot chemical processes | Real chemical process TSAD collection, annotations and process context | Kaggle lists CC BY 4.0; verify individual data provenance | Priority 2 |
| Batch distillation, Zenodo 21535243 | Laboratory batch plant | 119 runs; sensors/actuators; uncertainty and event metadata | CC BY 4.0; open | Priority 3 |
| Tennessee Eastman / Harvard Dataverse | Simulated chemical process | Multivariate process variables and injected faults | Public research benchmark; verify exact record terms | Baseline only |
| MIMII / MIMII-DG | Industrial machine acoustic testbeds | Audio anomalies | Dataset-specific terms | Equipment-audio extension only |
| SWaT / WADI | Water treatment ICS testbeds | Sensor/actuator telemetry and attacks | Access request/terms | Security benchmark only |
| Iran public petrochemical effluent 2018 | Anonymized operating petrochemical complex | Published channel-level summaries, 28 parameters | CC BY 4.0 article | Water-quality reference only; not time-series training data |
| ETTh1 | Transformer substations | Hourly measured power-equipment telemetry | Public benchmark | Transfer benchmark only |

## Acquisition status (do not overstate)

- TUM continuous distillation: source and checksum identified; downloader/workflow added. Actual binary acquisition and extraction remain pending until the workflow completes successfully.
- NoBOOM: source identified; not mirrored.
- Batch distillation: source identified; not mirrored.
- No Iranian petrochemical DCS/Historian time series with openly downloadable labels has been verified in this review.

## Model-development protocol

1. Validate source archive checksum and ZIP integrity; record exact Zenodo version, license and retrieval timestamp.
2. Parse scenario, operating point, experiment ID, normal/anomalous class, anomaly type and event intervals from CSV/YAML files.
3. Preserve raw files. Build a normalized long-form feature table with timestamp, scenario_id, operating_point_id, experiment_id, tag, value, unit, quality flag and anomaly label.
4. Exclude metadata identifiers and future event fields from model features. Use labels only for evaluation in the unsupervised track.
5. Fit robust scaling and feature selection on normal training experiments only.
6. Compare at least: robust rolling-statistics baseline, Isolation Forest, Local Outlier Factor (novelty mode), and an autoencoder only if sample volume and group count justify it.
7. Split by entire experiment/operating point. Never randomly split rows. Report event-level precision/recall/F1, point-adjusted F1, PR-AUC, false alarms per hour and detection delay; also report results per scenario.
8. Calibrate thresholds on held-out normal validation experiments; test once on held-out anomalous experiments.
9. Export model, feature schema, threshold, training manifest and metrics. Label the model as research/transfer benchmark, not site-validated.
10. Later adapt to a partner plant only after receiving its approved tag list, units, historian extracts, operating modes, maintenance logs and operator-validated anomaly events.

## Source references

- TUM dataset: https://doi.org/10.5281/zenodo.17628963
- TUM data descriptor: https://www.nature.com/articles/s41597-026-08308-7
- NoBOOM benchmark: https://proceedings.neurips.cc/paper_files/paper/2025/hash/96f8c5e879c339dae55e6c2188b02a33-Abstract-Datasets_and_Benchmarks_Track.html
- NoBOOM dataset: https://www.kaggle.com/datasets/faebs94/noboom-anomaly-detection-in-chemical-processes
- Batch distillation dataset: https://zenodo.org/records/21535243
- Batch distillation descriptor: https://www.nature.com/articles/s41597-026-07124-3
- Iran effluent study: https://pmc.ncbi.nlm.nih.gov/articles/PMC6139488/
