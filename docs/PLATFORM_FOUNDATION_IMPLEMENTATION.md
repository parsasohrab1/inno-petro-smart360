# Platform Foundation — Implemented API Slice

Updated: 2026-12-07

This increment implements a first authenticated, tenant-scoped API slice. It is not a declaration of M5 readiness.

## Implemented

- SQLAlchemy persistence models for tenants, sites, telemetry and audit events.
- PostgreSQL connection support through `DATABASE_URL`; SQLite is the local/test default.
- Alembic initial schema migration. Production Compose runs `alembic upgrade head` before starting the API.
- OIDC JWT verification using issuer discovery and JWKS, audience/issuer/expiry checks, RS256/ES256 signature validation.
- Role checks and tenant/site scope checks on the new `/api/v1` routes.
- Test-only identity headers, enabled only when `APP_ENV=test`; they are not accepted in development/production.
- DVR validation for required fields, timezone-aware ISO timestamps, finite numeric values, units, provenance classes, scope consistency and duplicate tag/timestamp pairs within a batch.
- Accepted telemetry persistence; rejected records are not persisted.
- Audit events for tenant/site creation, DVR validation and telemetry ingestion.
- PostgreSQL trigger preventing UPDATE/DELETE of audit events.

## Routes

| Method | Route | Required roles |
|---|---|---|
| POST | `/api/v1/tenants` | platform_admin |
| POST | `/api/v1/tenants/{tenant_id}/sites` | tenant_admin / site_admin |
| POST | `/api/v1/tenants/{tenant_id}/sites/{site_id}/telemetry/validate` | data_engineer / process_engineer / site_admin |
| POST | `/api/v1/tenants/{tenant_id}/sites/{site_id}/telemetry` | data_engineer / site_admin |
| GET | `/api/v1/tenants/{tenant_id}/sites/{site_id}/telemetry` | authorized site roles |
| GET | `/api/v1/tenants/{tenant_id}/audit` | auditor / tenant_admin / platform_admin |

## Local setup

Set `APP_ENV=development` and install `requirements.txt`. The development/test environment creates the local schema automatically. For production, set `APP_ENV=production`, provide a PostgreSQL `DATABASE_URL`, `OIDC_ISSUER`, `OIDC_AUDIENCE` and, if discovery is not available, `OIDC_JWKS_URL`. Run `alembic upgrade head` before starting the API.

The identity provider must issue role claims (`roles` or `groups`) and tenant/site scope claims (`tenant_ids` and `site_ids`, or the aliases `tenants` and `sites`). Map the customer's IdP claims to this contract as part of deployment onboarding.

## Explicit limitations

- No customer OIDC provider has been configured or tested; issuer/audience/claim mapping is deployment-specific.
- No production PostgreSQL instance has been provisioned or load/security-tested.
- This is a first DVR gate, not full industrial DVR: approved tag-range/rate-of-change rules, freshness, sensor quality, unit conversion, mass/energy reconciliation and historian-specific semantics remain to be implemented with each site's tag dictionary.
- No OPC UA or commercial Historian connector is included yet.
- Audit is append-only at the PostgreSQL trigger layer; deployment DB credentials and privileged DBA access remain within the customer's security governance.
- No client data has been received; all tests use synthetic records.
- Do not use the test identity headers outside automated test execution.
- No PLC/DCS/SIS write path exists.

## Next acceptance gates

1. Run the full CI and confirm the new tests pass.
2. Run Alembic migration against a disposable PostgreSQL instance and test the audit mutation trigger.
3. Add client-specific tag dictionary and range/rate/freshness rules to DVR.
4. Add historian simulator and read-only OPC UA adapter tests.
5. Add model registry, model approval/rollback, data drift and model monitoring.
6. Perform independent tenant-isolation, security, backup/restore and load tests.


## CI integration evidence

GitHub Actions run [47760218806](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760218806) completed successfully:
- Python compile and frontend syntax checks passed.
- Pytest: **21 passed**.
- PostgreSQL 16 initial Alembic migration passed.
- PostgreSQL append-only audit trigger test passed for both UPDATE and DELETE.
- ETTh1 benchmark training and artifact upload passed. Artifact: [petromind360-ett-real-data-model](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760218806/artifacts/16032968843).

This validates the first technical vertical slice, not a production deployment or M5 release. Customer IdP integration, site-specific DVR, Historian adapter, model lifecycle and customer validation remain open.


## Read-only Historian contract and simulator

A read-only `HistorianReader` protocol and `SyntheticHistorianSimulator` have been added in `app/platform/historian.py`. The authenticated endpoint `GET /api/v1/tenants/{tenant_id}/sites/{site_id}/historian/simulator/sample` emits clearly labelled synthetic temperature, pressure and flow observations. Its output can be submitted to the existing DVR/ingestion endpoint. The simulator has no OT connection and exposes no write operation.

A real OPC UA / PI / other historian adapter remains a separate deployment task: implement the same read-only interface inside the approved customer DMZ/edge zone, configure certificate-based security and node/tag mapping, and run integration tests against the customer's approved test endpoint. Do not expose an OT endpoint directly to the public internet.


## Latest end-to-end CI after simulator addition

Run [47760432548](https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47760432548) completed successfully with **22 pytest tests passed**, PostgreSQL 16 migration success, append-only audit trigger success, ETTh1 benchmark training and model artifact upload. The suite includes the synthetic Historian simulator → DVR → tenant-scoped persistence path. This is not a live OT/Historian connection.
