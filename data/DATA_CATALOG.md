# PetroMind 360 Data Catalog

| Dataset | Geography | Type | Module(s) | Current status | Use / limitation |
|---|---|---|---|---|---|
| ETTh1 | China, two transformer stations | Real hourly equipment time series | PetroMonitor, PetroOptimize | Downloaded into repo unchanged | Transfer benchmark for time-series forecasting; not petrochemical data |
| World Bank IRN indicators | Iran, national | Real national statistics | PetroDecision, PetroMarket; contextual covariates for Water/Energy | Downloader implemented; execute on a network-enabled host | Not plant telemetry; indicators retain original units/definitions |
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
