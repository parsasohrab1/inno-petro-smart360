# Open chemical-process datasets for anomaly detection

This directory is reserved for source-preserving copies of openly licensed measured chemical-process datasets. Do not mix these with synthetic data or national statistics.

## Priority 1 — continuous distillation mini-plant (download target)

- Repository: Zenodo record 17628963
- DOI: https://doi.org/10.5281/zenodo.17628963
- Landing page: https://zenodo.org/records/17628963
- Publication: https://www.nature.com/articles/s41597-026-08308-7
- License: CC BY 4.0 (verify the record metadata again at acquisition time)
- Reported coverage: 28 experiments; Zenodo record says 630 h. The associated Scientific Data paper reports approximately 580 h; preserve this discrepancy in metadata rather than silently choosing one.
- Sampling: 30 s time steps
- Scenarios: water distillation; heteroazeotropic n-butanol/water; reactive distillation for OME
- Signals: temperatures, pressures, flows, differential pressures, valve positions and other sensor/actuator channels; scenario B includes GC/Karl-Fischer concentration data.
- Labels/context: normal and anomalous experiment CSVs, sensor feature descriptions, per-experiment YAML metadata and anomaly event timing.
- Intended modules: PetroMonitor first; PetroTwin/PetroOptimize/PetroQuality as secondary transfer-learning or exploratory use.
- Local target: `data/real/world/chemical_process/continuous_distillation/`
- Status: **downloaded and verified on 2026-12-07** by GitHub Actions run [47759380645](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759380645). The workflow discovered the archive from live Zenodo metadata, verified the source checksum, passed ZIP/path validation and uploaded 75 files (7,021,739 bytes) as artifact [tum-continuous-distillation-zenodo-17628963](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759380645/artifacts/16033667048). Artifact retention expires 2027-03-07. The dataset is currently in the Actions artifact, not committed to Git; download the artifact and retain its acquisition_manifest.json before local training. The repository CI run [47759391473](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759391473) also completed successfully: compile checks, JavaScript syntax, pytest (including new acquisition tests), ETTh1 real-data training and model artifact upload all passed.

## Priority 2 — NoBOOM chemical-process anomaly benchmark

- Paper: NeurIPS 2025 Datasets & Benchmarks Track
- Dataset page: https://www.kaggle.com/datasets/faebs94/noboom-anomaly-detection-in-chemical-processes
- Code: https://github.com/wagner-d/noboom
- Paper/benchmark: https://proceedings.neurips.cc/paper_files/paper/2025/hash/96f8c5e879c339dae55e6c2188b02a33-Abstract-Datasets_and_Benchmarks_Track.html
- License displayed on Kaggle: CC BY 4.0; verify per-file provenance and terms before mirroring.
- Includes a mix of industrial partner BASF process data and laboratory/pilot-scale process data. Not all industrial process details are disclosed.
- Intended use: independent cross-dataset benchmark; keep industrial, pilot and laboratory subsets separately identified.
- Status: identified; not downloaded into this repository.

## Priority 3 — batch distillation anomaly dataset

- Current Zenodo record found: https://zenodo.org/records/21535243 (version 1.1.2, July 24 2026)
- Related publication and data description: https://www.nature.com/articles/s41597-026-07124-3
- License: CC BY 4.0
- Coverage: 119 laboratory-scale batch experiments; multivariate sensor/actuator series, uncertainty estimates, event annotations and supporting modalities. The paper describes 1-second sampling and recommends splitting by whole experiment.
- Intended use: separate batch-process benchmark, not to be pooled blindly with continuous distillation.
- Status: identified; not downloaded. Older release files were reported as very large; inspect current record file sizes before acquisition.

## Other benchmark sources to retain in the comparison register

| Source | What it provides | Why it is not the primary training set |
|---|---|---|
| Tennessee Eastman Process / Harvard Dataverse | Process simulation benchmark | Simulated, not measured plant data |
| MIMII / MIMII-DG | Machine audio anomalies | Equipment acoustics, not process-variable time series |
| SWaT / WADI | Water-treatment ICS testbed telemetry | Access/terms restrictions; not distillation |
| ETTh1 | Real transformer telemetry | Power equipment, not chemical process |
| Iran petrochemical effluent 2018 in `data/real/iran/` | Published measured water-quality summaries | Aggregated channel summaries, not a time series and too small to fit AD models |

## Acquisition and governance rules

1. Preserve the downloaded archive unchanged and record URL, retrieval date, byte size, checksum, DOI, license and version.
2. Extract into a dataset-specific folder; never overwrite another version.
3. Keep source files immutable. Derived/cleaned data belong in a separate `processed/` subfolder with reproducible scripts.
4. Split by complete experiment/operating point, never random individual rows, to prevent temporal leakage.
5. For unsupervised AD, use normal runs for fitting and anomaly labels only for evaluation. For supervised comparisons, document class balance and use experiment-grouped splits.
6. No dataset from a lab or pilot plant may be described as Petrochemical plant historian/DCS data. It is a public process benchmark for transfer and method validation.
7. Cite the source paper and dataset DOI in every external report or publication.
