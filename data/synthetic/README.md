# Synthetic data only
All demo values are generated examples. They are not measured site data, compliance evidence, production forecasts or validated savings.

## Prepared Historian seed

- File: `historian_seed.csv`
- Version: `synthetic-seed-1`
- Rows: 72 (24 hourly timestamps × 3 process-style tags)
- Tags: `DIST-TEMP-101` (degC), `DIST-PRESS-101` (bar), `DIST-FLOW-101` (m3/h)
- Contains one deliberately injected deviation at the 17:00 UTC sample, labelled `injected_demo_deviation`.
- Provenance: `synthetic`; source ID: `petromind360-seeded-synthetic-v1`.
- Use only for connector/DVR tests and demonstrations. Values are not plant measurements or operating limits.
- Read-only API: `GET /api/v1/tenants/{tenant_id}/sites/{site_id}/historian/synthetic/seed`.
