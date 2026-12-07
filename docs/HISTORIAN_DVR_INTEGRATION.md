# Read-only Historian + DVR integration

## What is now available

The integration is intentionally read-only at the source boundary. No endpoint or protocol in this slice writes to a plant Historian, OPC UA server, PLC, DCS or SIS.

### Prepared data sources

| Dataset | Provenance | Location / endpoint | Intended use | Boundary |
|---|---|---|---|---|
| Deterministic synthetic process signals | `synthetic` | `data/synthetic/historian_seed.csv`; `GET .../historian/synthetic/seed` | Connector tests, rule tests and labelled deviation scenarios | Generated demo data, not a plant measurement |
| Synthetic live-like simulator | `synthetic` | Existing `GET .../historian/simulator/sample` | Fresh timestamped synthetic readings | Generated on request |
| ETTh1 public benchmark | `public_real` | `data/real/world/ett/ETTh1.csv`; `GET .../historian/public/ett/sample` | Verify real-data read path and timestamp/value handling | Measured transformer telemetry; not petrochemical process data |
| Iran petrochemical effluent 2018 published summaries | `real_observed_public` in catalog | `data/real/iran/petrochemical_effluent_2018_summary.csv` | Water-quality schema/range context | Aggregated channel summaries, not row-level time series; not served as a Historian stream |
| Customer site feed | `customer_real` | Existing tenant-scoped ingestion API | Site-specific operations after authorization and tag mapping | No customer feed is currently connected or present in this repository |

Synthetic and public-real rows retain separate `provenance`, `source_id` and `dataset_version` values. Do not combine them into one undifferentiated training set.

## API flow

All endpoints below require OIDC/JWKS authentication in non-test environments and tenant/site scope authorization.

1. Read source data:
   - `GET /api/v1/tenants/{tenant_id}/sites/{site_id}/historian/synthetic/seed?count=72`
   - `GET /api/v1/tenants/{tenant_id}/sites/{site_id}/historian/simulator/sample?count=10`
   - `GET /api/v1/tenants/{tenant_id}/sites/{site_id}/historian/public/ett/sample?count=100&tags=ETTH1-OT,ETTH1-HUFL`
2. Validate a batch without persisting it:
   - `POST /api/v1/tenants/{tenant_id}/sites/{site_id}/telemetry/dvr/validate`
   - Body: `{"records":[...],"tag_rules":{"TAG-101":{"unit":"degC","min_valid":0,"max_valid":250,"max_rate_per_second":2,"expected_interval_seconds":10}}}`
3. Validate and persist only accepted rows:
   - `POST /api/v1/tenants/{tenant_id}/sites/{site_id}/telemetry/dvr/ingest`
   - Response includes accepted/rejected counts and accepted provenance counts.

## DVR stages

- Required fields and ISO-8601 timezone-aware timestamps
- Finite numeric values
- Provenance enum and tenant/site scope consistency
- Duplicate tag/timestamp detection within a batch
- Optional customer-approved tag unit checks
- Optional engineering low/high bounds
- Optional maximum rate-of-change checks
- Optional sampling-gap checks
- Persist only accepted records; rejected rows are returned with rule IDs
- Audit event for read, validate and ingest operations

Tag rules are supplied by the caller in this initial vertical slice. Before production, persist and version the site-approved tag dictionary, require owner approval, and define rule effective dates. Do not use generic example limits as safe operating limits.

## Data reconciliation boundary

The current DVR is a data-quality gate, not a complete industrial Data Validation & Reconciliation solver. It does not yet perform unit conversion, sensor redundancy estimation, weighted least squares, mass/energy balance closure, bad-sensor isolation or uncertainty propagation. Those require a site-specific process model, validated instrument metadata, engineering constraints and approved uncertainty assumptions.

## Real OT Historian deployment path

A production connector must be deployed in the customer-approved OT DMZ/edge zone, with read-only service credentials, certificate validation, allow-listed nodes/tags, rate limits, timeouts, audit logs and outbound-only transfer to the application boundary. Supported adapters (OPC UA, AVEVA PI or other vendor APIs) must be implemented and security-reviewed against the customer's exact topology. This repository does not claim a live plant connection.

## Verification

Automated tests cover:
- Prepared synthetic seed reading and injected-deviation label
- Public-real ETTh1 reading and provenance
- Tag-specific unit/range/rate checks
- Authenticated tenant/site isolation
- Mixed synthetic + public-real validation and persistence with provenance counts

The ETTh1 source is distributed under CC BY-ND 4.0 as described in its dataset README; review upstream terms before downstream redistribution or derivative publication.
