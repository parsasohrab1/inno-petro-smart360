# PetroMind 360 — Customer Data Onboarding Pack

Version: 1.0 | 2026-12-07  
Purpose: a repeatable, secure process for receiving real data from each client and creating a site-specific validation workspace.

## 1. Non-negotiable onboarding rules

- Obtain written authorization from the data owner before receiving any plant data.
- Do not send passwords, VPN files, private keys, personal data or production credentials by email or GitHub.
- Do not upload customer data into the public Git repository. Use a customer-approved encrypted transfer channel and storage location.
- Start with read-only historian exports or a customer-approved DMZ/edge connector. Never request direct PLC/DCS/SIS access.
- Keep each customer and site isolated. No cross-client model training or data reuse without explicit contractual permission.
- Keep raw data immutable; work on versioned copies. Record checksum, source, owner, transfer time, schema and transformation history.

## 2. Required data package

### A. Site and process context
- Client legal entity and site code
- Process units, process-flow description and equipment hierarchy
- Operating modes, grade/campaign identifiers and known shutdown/maintenance periods
- Site timezone, daylight-saving policy and timestamp convention
- Process engineer and data owner contacts (stored in customer-controlled system)

### B. Historian tag dictionary
Use `data/contracts/client_tag_dictionary_template.csv`. Required columns:
`tag_id, description, unit, data_type, equipment_id, process_area, min_valid, max_valid, expected_interval_seconds, timezone, criticality, source_system, quality_flag_semantics, owner_approval_ref`.

### C. Time-series export
Preferred: CSV or Parquet with UTC timestamp, tag ID, value, unit, quality/status flag and source record ID. Preserve original timestamp and original unit in addition to normalized fields.

Minimum useful period depends on the use case. As an initial planning guide, request 4–12 weeks of representative operation, including multiple operating modes if available; this is not a universal statistical sufficiency rule and must be adjusted with the process owner.

### D. Supporting context
- Laboratory/LIMS measurements with sample time, result time, method, unit and sample ID
- CMMS work orders, failure/inspection events and asset IDs
- Production/grade/recipe changes, feedstock changes and operating mode
- OEM limits, engineering limits, alarm thresholds and approved operating envelope
- Relevant calibration certificates and sensor maintenance/status records

## 3. Intake validation

For every received file:
1. Malware scan in the customer's approved environment.
2. Compute SHA-256; record original filename, byte size and transfer timestamp.
3. Validate file encoding, schema, column types and delimiter.
4. Normalize timestamps to UTC while retaining source timestamp and timezone.
5. Validate units against the approved tag dictionary; do not infer units silently.
6. Profile missing, duplicate, stale, out-of-range and flatlined signals.
7. Check sampling intervals, clock drift and tag alignment.
8. Review mass/energy/process balances with a process engineer.
9. Publish a quality report and obtain owner sign-off before model development.

## 4. Site calibration and holdout

- Agree on a calibration period and a later independent holdout period before model fitting.
- Keep shutdowns, startups, grade changes and abnormal modes explicitly labelled.
- Avoid leakage by splitting by operating campaign, experiment or chronological block.
- Calibrate one site at a time; a model calibrated on Site A is not automatically valid for Site B.
- Compare against current operator practice and simple statistical baselines.
- Obtain process owner review of false alarms, missed events, detection delay and usefulness.

## 5. Customer handover deliverables

- Data receipt manifest and SHA-256 checksums
- Tag dictionary and mapping report
- Data quality/DVR report
- Dataset lineage and retention schedule
- Site-specific model card and validation report
- Read-only integration topology and security review
- Operator feedback and recommendation disposition report
- Pilot acceptance report, limitations and next-step plan

## 6. Data request status model

`not_requested → requested → authorized → received → quarantined → profiled → approved_for_analysis → calibrated → independently_validated → pilot_accepted`

A dataset may be rejected or returned for correction at any stage. No model is promoted based only on receipt of data.

## 7. Data-use authorization checklist

- [ ] Named data owner and authorized signatory
- [ ] Purpose and approved use cases
- [ ] Data categories and sensitivity classification
- [ ] Permitted storage location and geographic residency
- [ ] Access roles and named client users
- [ ] Retention, deletion and backup policy
- [ ] Cross-site/cross-client reuse explicitly addressed
- [ ] Model training, derived data and IP rights explicitly addressed
- [ ] Incident notification and secure transfer procedure
- [ ] Customer security/OT approval for any connector

## 8. Templates

- `data/contracts/client_tag_dictionary_template.csv`
- `data/contracts/client_dataset_manifest.template.json`
- `data/contracts/client_telemetry.schema.json`

Do not put real customer values into these templates in the public repository.