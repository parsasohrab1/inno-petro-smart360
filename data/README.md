# Data governance

- `real/world/`: public real-world datasets with source, license and intended-use metadata.
- `real/iran/`: public Iranian observations; national statistics are not plant telemetry.
- `synthetic/`: generated/demo values only.
- `schemas/`: canonical data contracts.
- Raw datasets must be immutable. Store derived/cleaned data in a separate versioned path.
- Every dataset must have a source URL, retrieval date, license, time coverage, units, known limitations and permitted use.
- Never commit confidential plant historian exports, credentials, personal data or restricted datasets.
- SWaT/WADI access is request-based through iTrust; do not mirror them in this repository without explicit permission.
