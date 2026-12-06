# PetroMind 360 Data Catalog

| Dataset | Geography | Type | Module(s) | Current status | Use / limitation |
|---|---|---|---|---|---|
| ETTh1 | China, two transformer stations | Real hourly equipment time series | PetroMonitor, PetroOptimize | Downloaded unchanged; benchmark model trained | Transfer benchmark only; not petrochemical data |
| Iran petrochemical effluent 2018 | Iran, anonymized petrochemical complex | Real measured published channel summaries; 28 water-quality variables | PetroWater AI, PetroDecision | Table 3 values transcribed and stored in `data/real/iran/petrochemical_effluent_2018_summary.csv` | Published channel-level summaries only; not the 150 raw hourly samples; too small for model fitting |
| World Bank IRN indicators | Iran, national | Real national statistics | PetroWater context, PetroDecision, PetroMarket | Downloaded: 162 observations across 3 indicators; manifest stored | Annual macro context only; not plant telemetry; water series have repeated adjacent-year values and need quality review |
| Iran Data Portal spreadsheets | Iran | Government-source statistics | PetroDecision, PetroMarket | Catalogued; per-file access/license review pending | Some files downloadable; cite original government source |
| Iran Open Data | Iran | Energy, market, trade, environment | PetroDecision, PetroMarket | Catalogued; bulk downloads may be subscription-gated | Review subscription terms and dataset licenses |
| IEA World Energy Balances | Iran + global | Energy balances | PetroDecision, PetroOptimize context | Catalogued; licensed database | Not assumed freely redistributable |
| SWaT / WADI | Singapore testbeds | Real testbed ICS telemetry | PetroWater, PetroSecure, PetroMonitor | Access request required | Do not download/mirror without iTrust approval |
| CWRU / Paderborn bearing | USA / Germany | Real bearing vibration test data | PetroMonitor | Acquisition pending | Confirm source license and official train/test protocol before use |
| NASA CMAPSS / IMS | NASA test datasets | Run-to-failure / condition monitoring | PetroMonitor | Acquisition pending | Transfer benchmark only; not compressor-specific |

## Evidence labels
- `real_observed_public`: measured or published observation from an identified source.
- `real_testbed`: measured on a research testbed, not a production plant.
- `real_national_statistic`: official or compiled national indicator.
- `synthetic_demo`: generated data.
- `site_confidential`: site-provided data held outside public Git.

Never collapse these labels into a generic “real data” flag.

| TUM continuous distillation mini-plant | Germany, laboratory mini-plant | Real measured multivariate process time series with anomaly events | PetroMonitor, PetroTwin, PetroOptimize, PetroQuality | Source verified; acquisition workflow added; binary data pending workflow run | 28 experiments; 3 scenarios; 30-second sampling; Zenodo record reports 630 h while paper reports ~580 h; CC BY 4.0 |
| NoBOOM chemical-process benchmark | BASF partner + lab/pilot chemical processes | Real chemical process anomaly benchmark | PetroMonitor, PetroTwin | Identified; acquisition and per-subset license/provenance review pending | Do not merge subsets or imply all data are BASF production data |
| Batch distillation anomaly benchmark | Germany, laboratory batch plant | Real measured sensor/actuator series, anomaly labels and uncertainty | PetroMonitor, PetroTwin | Identified; not downloaded | 119 runs; separate batch benchmark; CC BY 4.0 |
