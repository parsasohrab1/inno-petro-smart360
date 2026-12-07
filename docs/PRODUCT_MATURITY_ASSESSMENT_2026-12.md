# PetroMind 360 — Product Maturity Assessment
Assessment date: 2026-12-07
Repository: https://github.com/parsasohrab1/inno-ppt-petromind360

## 1. Executive assessment
**Overall verdict:** PetroMind 360 is a credible integrated product concept and a working demonstration prototype, but it is not yet an industrially deployable platform. The repository has a runnable FastAPI application, Persian RTL dashboard, nine-module inventory, data catalog, a real-data forecasting benchmark, documentation, tests and CI. The implemented runtime remains predominantly demonstration logic and synthetic KPIs. There is no production identity/access layer, operational database, live historian/LIMS/CMMS integration, site-calibrated process model, industrial anomaly detection model, or customer-site acceptance evidence.

### Maturity scale
- M0 — Concept: requirements and product definition only.
- M1 — Demonstrator: UI, static/sample data and illustrative flows.
- M2 — Functional prototype: executable APIs, repeatable data/model pipelines and automated tests.
- M3 — Integrated pilot candidate: controlled ingestion, persistence, security, model registry/monitoring and a defined pilot use case.
- M4 — Site-validated pilot: approved site data, independent validation, user acceptance and measured KPIs.
- M5 — Production-ready product: resilient, secure, supportable, multi-site deployment with governance, operations and repeatable commercial rollout.

**Current overall level: M2 (functional prototype), with several modules still at M0–M1. Industrial readiness: M1–M2.** No site integration or site validation evidence is present.

## 2. Evidence-based current state
### Implemented and verifiable
- FastAPI application and endpoints for health, modules, overview, illustrative scenario, water demo, planning recommendation and simulated security events.
- Persian RTL frontend and nine-module executive view.
- Data catalog API and separation of synthetic, public observed, national-statistics, lab/pilot and transfer-benchmark data classes.
- ETTh1 real transformer telemetry file and repeatable next-hour oil-temperature forecasting pipeline.
- Iranian petrochemical effluent 2018 published channel-summary CSV and provenance/limitations documentation.
- BRS, SRS, architecture, technical defense, pilot plan and data strategy documents.
- Unit/API tests, Python compile check, JavaScript syntax check and CI pipeline.
- Latest observed PetroMind 360 CI run (47649401508) completed successfully, including tests, ETTh1 training and artifact upload.

### Not implemented or not evidenced
- No production database, time-series store, migrations or backup/restore.
- No authentication, SSO, RBAC enforcement, tenant/site data isolation or production audit log.
- No live or approved read-only OT connector, historian, LIMS, CMMS, ERP or market-data connector.
- No deployed data quality/DVR service with quarantine, reconciliation, lineage or operator workflow.
- No process-grade digital twin calibrated against a real petrochemical site.
- No anomaly-detection model trained and evaluated on the TUM continuous-distillation dataset.
- No model registry, model serving lifecycle, drift monitoring or retraining approval workflow.
- No end-to-end recommendation lifecycle (review, accept/reject, reason, expiry, audit).
- No load, resilience, penetration, backup recovery or operational acceptance evidence.
- No customer pilot, site KPI baseline or verified economic-benefit report.

### Dataset acquisition status
- ETTh1 is present and the forecasting benchmark training is included in successful CI. It is transformer telemetry, not petrochemical process data.
- The Iran petrochemical effluent file contains published channel-level summaries, not the underlying 150 sample-level measurements; it is not sufficient for supervised/time-series model fitting.
- TUM continuous distillation source is registered and an acquisition workflow exists. The latest acquisition run (47649424146) failed at the download/checksum/extraction step; no successful artifact was confirmed. The precise failure reason has not been verified from accessible job logs. Do not mark the dataset as downloaded or claim anomaly-model training.
- NoBOOM and batch-distillation datasets are catalogued as acquisition-pending. NoBOOM's industrial/lab/pilot subsets require provenance and per-file license review.
- No public Iranian petrochemical DCS/Historian time series suitable for plant anomaly training has been verified.

## 3. Module-by-module maturity
| Module | Current level | Evidence | Main blocker to next level |
|---|---:|---|---|
| PetroWater AI | M1 | Synthetic water summary; Iranian published effluent summary catalogued | Real synchronized flow/lab data, water balance, DVR, site validation |
| PetroQuality AI | M0–M1 | Product definition and demo KPI only | Batch/grade/LIMS/process-tag dataset, leakage-safe quality model and validation |
| PetroSecure AI | M0–M1 | Simulated event endpoint and architecture | Passive OT inventory/event integration, access controls, incident workflow |
| PetroTwin | M1 | What-if concept and illustrative scenario; no calibrated process model | First-principles or hybrid model, parameter estimation, validation against site data |
| PetroOptimize | M1 | Descriptive KPI and advisory positioning | Objective/constraints, validated twin, robust optimizer and operator approval |
| PetroMonitor | M2 (benchmark pipeline only) | ETTh1 forecasting pipeline and public TUM source integration scaffold | Complete TUM acquisition, anomaly model, event-level metrics and site asset data |
| PetroPlan | M1–M2 | Simplified planning recommendation endpoint and tests | Formal optimization model, realistic constraints, solver, scenario persistence |
| PetroMarket | M0–M1 | Module definition and sample indicators | Licensed price/market connectors, source timestamps, currency/basis normalization |
| PetroDecision | M1 | Executive dashboard and synthetic KPIs | Governed KPI definitions, persisted lineage, multi-site access and finance-approved benefits |

A module's level is not a claim of industrial certification. PetroMonitor's M2 refers only to the maturity of a transferable research benchmark pipeline, not a petrochemical-site anomaly product.

## 4. Principal product risks
1. Demo data can be mistaken for measured site performance. The UI must display a per-widget provenance badge: Synthetic / Public benchmark / Lab pilot / Site-approved / Stale / Unavailable.
2. The current scenario endpoint is an illustrative weighted-index calculation. It must not be presented as an optimizer, process forecast, financial margin forecast or operational recommendation.
3. Dataset metadata and acquisition state can drift. Catalog status must be generated from verified manifests/artifacts, not manually asserted.
4. No production security boundary exists yet. The product must not be connected to plant networks before identity, site scoping, secure gateway and threat review are implemented.
5. Nine modules are too broad for first industrial validation. Build a vertical slice around one use case and one site before expanding the full suite.
6. No measured benefit evidence exists. Avoid percentage savings, availability improvements or revenue claims until a controlled baseline and customer sign-off exist.

## 5. Recommended maturity roadmap
### P0 — Make the data foundation trustworthy (next sprint)
1. Repair the TUM acquisition workflow: retrieve current Zenodo record metadata at runtime; discover exact file keys, byte sizes and checksums from the record; download to a temporary path with retries/resume; verify source-provided checksum; validate archive contents; emit a machine-readable manifest; upload artifact only after all checks pass. Avoid hard-coded checksum/name assumptions unless pinned to a specific immutable record version and documented.
2. Add acquisition tests using mocked Zenodo metadata, checksum mismatch, interrupted download, path traversal and already-existing destination cases.
3. Make /api/data/catalog derive availability from manifests and file existence. Report identified, download_in_progress, download_failed, downloaded_verified, processed and model_trained as distinct states.
4. Build a dataset inspection report: file inventory, row counts, columns, units, sampling interval, timestamp gaps, experiment IDs, class counts, anomaly intervals and missingness.
5. Preserve source archive immutable; keep extracted raw data, processed data and features in separate folders. Store SHA-256 in addition to the source MD5.
**Exit gate:** TUM archive is checksum-verified, extracted, schema-validated and visible in the dashboard with a provenance manifest.

### P1 — Deliver a defensible anomaly-detection vertical slice
1. Normalize TUM files into a common schema while preserving scenario, experiment, operating point, sensor, unit and original timestamp.
2. Implement data-quality checks and a data-quality report before model fitting.
3. Train an unsupervised model using normal training experiments only; evaluate against labelled anomalous experiments.
4. Use group-wise experiment split; do not randomly split adjacent time rows.
5. Compare robust rolling baseline, Isolation Forest and LOF; evaluate autoencoder only if sample volume and experiment count justify it.
6. Report event-level precision/recall/F1, PR-AUC, false alarms/hour, detection delay, per-scenario metrics and confidence intervals where feasible.
7. Save a reproducible bundle: model, feature schema, preprocessing, threshold, source manifest, commit SHA, metrics and limitations.
8. Add inference API and an operator-facing alert review queue; keep outputs advisory.
**Exit gate:** reproducible benchmark report and model artifact; performance exceeds a predeclared baseline on held-out experiments; limitations visible in UI.

### P2 — Establish the minimum production platform
1. PostgreSQL for metadata/configuration and a selected time-series store after deployment testing.
2. Database migrations, backup/restore tests, retention and data deletion policy.
3. OIDC/SSO, RBAC, site/tenant scoping and secrets management.
4. Structured logs, metrics, tracing, health/readiness endpoints and alerting.
5. Audit events for data imports, model runs, recommendation review and configuration changes.
6. API versioning, pagination, validation, rate limiting and standardized error responses.
7. Docker compose for local development and a documented production deployment profile.
**Exit gate:** security review, restore drill, multi-site authorization tests, operational runbook and service monitoring.

### P3 — Pilot-ready industrial integration
1. Select one site and one use case, preferably a narrow PetroMonitor or PetroWater workflow.
2. Obtain authorized Tag List, units, timestamp/time zone, historian extracts, lab/maintenance context, OEM limits and approved network architecture.
3. Build read-only connector behind the customer's approved OT gateway/DMZ; no direct cloud-to-PLC route.
4. Implement DVR checks: range, rate-of-change, freshness, duplicates, missingness, sensor status, unit consistency and process-balance reconciliation.
5. Calibrate model on one period and independently test on another; document operating modes and out-of-distribution handling.
6. Run advisory-only with operator feedback and compare against an agreed KPI baseline.
**Exit gate:** customer IT/OT and process approval, independent validation, user acceptance and a signed pilot report.

### P4 — Productize and scale to M5
- Multi-site/holding data model and KPI dictionary.
- Model registry, staged promotion, rollback, drift detection and retraining governance.
- Recommendation lifecycle and approvals.
- Resilience, disaster recovery, load/security testing, deployment automation and support SLA.
- Repeatable onboarding pack, data contracts, integration adapters, admin guide and commercial service model.
- Independently verified business outcomes and reference deployment.

## 6. Suggested sequencing and focus
Do not attempt to mature all nine modules simultaneously. Recommended sequence:
1. PetroMonitor — establish measured-process anomaly detection on TUM, then transfer-validation with NoBOOM.
2. PetroWater AI — use the Iranian effluent publication for reference analytics, then require a site's paired flow and lab time series.
3. PetroTwin + PetroOptimize — develop only after a defined process unit, validated mass/energy balance and site data become available.
4. PetroDecision — make this the governed holding-level aggregation layer after module KPIs have provenance and consistent definitions.
5. PetroQuality, PetroPlan, PetroMarket and PetroSecure — develop as separate vertical slices once their required data owners, licenses and acceptance criteria are secured.

## 7. Recommended KPIs for maturity tracking
| Dimension | KPI |
|---|---|
| Data | % tags with owner/unit/timezone/source; completeness; freshness; invalid-value rate |
| Integration | connector availability; ingestion lag; replay success; data loss |
| ML | event recall; precision; PR-AUC; false alarms/hour; detection delay; drift |
| Product use | active users; alerts reviewed; recommendation accept/reject rate; review latency |
| Reliability | API availability; p95 latency; failed jobs; restore time |
| Security | MFA/SSO coverage; RBAC test pass rate; audit coverage; unresolved critical findings |
| Business | baseline-normalized energy/water/quality/maintenance KPI; finance/operations sign-off |

## 8. Product claims and positioning
**Safe current positioning:** Integrated petrochemical intelligence demonstrator with nine modular applications, a public-data benchmark pipeline and a defined read-only industrial pilot architecture.
**Do not currently claim:** production-ready, connected to live plant, site-calibrated digital twin, validated petrochemical anomaly detection, autonomous optimization, verified savings, or certified OT cybersecurity.

## 9. Immediate acceptance checklist
- [ ] TUM archive acquired and source checksum verified.
- [ ] Dataset inventory/schema/quality report committed.
- [ ] Group-wise anomaly benchmark and metrics committed.
- [ ] Model artifact and inference API available.
- [ ] Provenance badges and verified catalog status displayed.
- [ ] Recommendation review and audit trail implemented.
- [ ] PostgreSQL + migrations + backup/restore tested.
- [ ] Authentication/RBAC/site isolation tested.
- [ ] Read-only gateway integration reviewed by site IT/OT.
- [ ] Site-specific independent validation and pilot report completed.

## 10. Engineering update — 2026-12-07

The following repository artifacts have now been added:
- `docs/PRODUCTION_PLATFORM_BLUEPRINT.md`: target architecture, security boundary, M5 release gate and M6 site-pilot gate.
- `docs/CLIENT_DATA_ONBOARDING.md`: client authorization, intake, data-quality, calibration and acceptance workflow.
- `data/contracts/client_telemetry.schema.json`, `client_dataset_manifest.template.json`, and `client_tag_dictionary_template.csv`: versionable data contracts and client intake templates.
- `infrastructure/docker-compose.production.yml` and `.env.production.example`: PostgreSQL-backed deployment profile template with secret injection placeholders and isolated private network.
- TUM acquisition downloader hardened to discover current Zenodo ZIP key/checksum dynamically, retry downloads, verify byte size/checksum, safely extract, create a SHA-256 provenance manifest and atomically publish the dataset.
- `tests/test_tum_acquisition.py`: tests for archive selection, checksum verification and path-traversal rejection.

### What this update does and does not prove

These are committed engineering foundations and safer acquisition logic. They do **not** by themselves provide a running production database, production OIDC/RBAC enforcement, immutable audit service, operational DVR service, live Historian connector, model registry, site-calibrated twin or customer pilot evidence. The production Compose file is a deployment template and must not be interpreted as a validated production deployment.

**Maturity rating remains M2 until runtime implementation and CI evidence exist.** The next implementation sprint must wire the data contracts and platform blueprint into tested services: PostgreSQL migrations and tenant-scoped persistence; OIDC token verification and RBAC enforcement; append-only audit events; DVR/quarantine APIs; read-only OPC UA/DMZ historian adapter with simulator tests; model registry/promotion/rollback; and end-to-end multi-tenant security tests. M5 cannot be declared until the release acceptance criteria in the platform blueprint are evidenced. M6 remains per-customer and requires authorized site data plus independent validation.

### New customer intake links

- [Production platform blueprint](PRODUCTION_PLATFORM_BLUEPRINT.md)
- [Client data onboarding pack](CLIENT_DATA_ONBOARDING.md)
- [Telemetry JSON Schema](../data/contracts/client_telemetry.schema.json)
- [Dataset manifest template](../data/contracts/client_dataset_manifest.template.json)
- [Tag dictionary template](../data/contracts/client_tag_dictionary_template.csv)


### 10.1 Verified dataset acquisition result — 2026-12-07

The TUM acquisition workflow was repaired and rerun successfully:
- Workflow run: [47759380645](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759380645)
- Acquisition job: success; download, checksum/safe extraction and artifact upload all succeeded.
- GitHub Actions artifact: [tum-continuous-distillation-zenodo-17628963](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759380645/artifacts/16033667048)
- 75 files uploaded; artifact size 7,021,739 bytes; artifact SHA-256 digest: `56af08d158d1951c7c96fe79e2ad2ce2cf8005a08548fce22e7574d3f4c4efa9`.
- Artifact retention expiry: 2027-03-07.

The artifact is held in GitHub Actions storage and is not committed to the repository. Download it and preserve the embedded `acquisition_manifest.json` before proceeding to schema inventory and model training. The acquisition success proves source archive retrieval and integrity checks; it does not prove that the dataset has been normalized, inspected for all anomalies or used to train a validated anomaly model.

### 10.2 Revised next gates

1. Download the verified artifact; retain its manifest and source archive.
2. Build dataset inventory: file formats, experiment IDs, operating modes, tags, units, sampling, missingness and anomaly annotations.
3. Add a preprocessing pipeline with experiment-level train/validation/test splits.
4. Train and compare anomaly baselines; report event-level metrics and false alarms per hour.
5. Wire operational platform services described in `docs/PRODUCTION_PLATFORM_BLUEPRINT.md`.
6. Run the new acquisition unit tests and the full CI; verify the latest CI conclusion before marking tests passed.

The current maturity rating remains **M2**. TUM acquisition is now a verified data-foundation milestone, but production persistence, identity/RBAC, audit, DVR, historian integration, model lifecycle and site validation are not yet implemented and evidenced.


### 10.3 CI verification

CI run [47759391473](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759391473) completed successfully after the acquisition tests were added. Compile checks, frontend JavaScript syntax check, full pytest suite, ETTh1 real-data benchmark training and model artifact upload all passed. The ETTh1 model artifact is [petromind360-ett-real-data-model](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47759391473/artifacts/16033417740) (3,033 bytes; retention through 2027-03-07). This benchmark remains transformer telemetry, not petrochemical site data. A later CI run on the documentation-only follow-up commit was still running at the time of this assessment.

### 10.4 Tenant-scoped platform API implementation — 2026-12-07

A first executable vertical slice has been committed:
- SQLAlchemy models and persistence for tenants, sites, telemetry and audit events.
- Alembic initial PostgreSQL migration; production Compose applies migrations before API startup.
- OIDC discovery/JWKS-based JWT verification with issuer, audience, expiry and signature checks.
- Role-based authorization and explicit tenant/site scope enforcement.
- Test-only identity headers gated strictly by `APP_ENV=test`.
- DVR validation for required fields, timezone-aware timestamps, finite numeric values, units, provenance, scope mismatch and duplicate tag/time pairs within a batch.
- Accepted-only telemetry persistence and audit events for administrative and ingestion actions.
- PostgreSQL trigger preventing UPDATE/DELETE of audit events.
- API tests for missing authentication, role/scope denial, DVR rejection, accepted-only persistence and audit creation.

Routes and limitations are documented in [Platform Foundation Implementation](PLATFORM_FOUNDATION_IMPLEMENTATION.md).

CI run [47760020120](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760020120) passed compile, frontend syntax, pytest and ETTh1 benchmark training on the initial API slice. A further CI run [47760122405](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760122405) was started to validate the PostgreSQL migration and audit append-only trigger against a real PostgreSQL service; do not mark that integration gate passed until the run completes successfully.

**Maturity remains M2 / advancing toward M3.** This implementation does not yet include a configured customer IdP, production deployment, complete tag-specific DVR, Historian/OPC UA connector, model registry, drift monitoring, customer data or site validation. It is not M5.

The PostgreSQL integration gate subsequently passed in CI run [47760218806](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760218806): the initial Alembic migration applied successfully to PostgreSQL 16, and the smoke test confirmed both UPDATE and DELETE attempts against `audit_events` are rejected by the database trigger. The same run passed pytest (including the check that test identity headers cannot authenticate when `APP_ENV=production`). The ETTh1 benchmark step was still running when this note was written; do not infer its final status from the completed earlier run.


### 10.5 Historian simulator vertical slice

A read-only HistorianReader contract and synthetic simulator were added. An authenticated site-scoped API emits synthetic temperature, pressure and flow samples; the samples can be passed through the implemented DVR and telemetry ingestion path. A test now covers the full simulator → DVR → tenant-scoped persistence flow. This proves the connector interface contract and application data path only; it is **not** a live OPC UA/Historian connection. Customer-specific OPC UA certificates, tag/node mapping and DMZ deployment remain open.


### 10.6 Full CI verification after Historian simulator — 2026-12-07

The latest code CI run [47760432548](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760432548) completed all steps successfully:
- Python compile and frontend JavaScript syntax checks passed.
- **22 pytest tests passed**.
- PostgreSQL 16 Alembic migration passed.
- PostgreSQL append-only audit trigger rejected both UPDATE and DELETE attempts.
- ETTh1 real-data benchmark training and model artifact upload passed.

This includes the new test of the synthetic Historian simulator → DVR → tenant-scoped telemetry persistence path. It validates the simulator and API contract, not a live plant Historian connector.
