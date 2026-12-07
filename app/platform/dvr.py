from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

ALLOWED_PROVENANCE = {"synthetic", "public_real", "customer_real", "derived"}

def validate_record(record: dict[str, Any], *, tenant_id: str, site_id: str) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    required = ("tag_id", "timestamp_utc", "value", "unit", "provenance", "source_id")
    for field in required:
        if field not in record or record[field] in (None, ""):
            issues.append({"rule": "required_field", "field": field, "severity": "error", "message": f"{field} is required"})
    if issues:
        return issues
    try:
        stamp = datetime.fromisoformat(str(record["timestamp_utc"]).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("timezone missing")
    except (TypeError, ValueError):
        issues.append({"rule": "timestamp_timezone", "field": "timestamp_utc", "severity": "error", "message": "timestamp must be ISO-8601 with timezone"})
    try:
        value = float(record["value"])
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("non-finite")
    except (TypeError, ValueError):
        issues.append({"rule": "numeric_value", "field": "value", "severity": "error", "message": "value must be finite numeric"})
    if not isinstance(record.get("unit"), str) or len(record["unit"]) > 40:
        issues.append({"rule": "unit_format", "field": "unit", "severity": "error", "message": "unit must be a short string"})
    if record.get("provenance") not in ALLOWED_PROVENANCE:
        issues.append({"rule": "provenance_enum", "field": "provenance", "severity": "error", "message": "unknown provenance class"})
    if record.get("tenant_id") not in (None, tenant_id) or record.get("site_id") not in (None, site_id):
        issues.append({"rule": "scope_mismatch", "field": "tenant_id/site_id", "severity": "error", "message": "record scope does not match request scope"})
    return issues

def validate_batch(records: list[dict[str, Any]], *, tenant_id: str, site_id: str) -> dict[str, Any]:
    accepted, rejected = [], []
    seen: set[tuple[str, str]] = set()
    for index, record in enumerate(records):
        issues = validate_record(record, tenant_id=tenant_id, site_id=site_id)
        key = (str(record.get("tag_id", "")), str(record.get("timestamp_utc", "")))
        if key in seen:
            issues.append({"rule": "duplicate_timestamp", "field": "tag_id/timestamp_utc", "severity": "error", "message": "duplicate tag timestamp in batch"})
        seen.add(key)
        item = {"index": index, "tag_id": record.get("tag_id"), "issues": issues}
        (rejected if issues else accepted).append(item if issues else {"index": index, **record})
    return {"received": len(records), "accepted_count": len(accepted), "rejected_count": len(rejected),
            "accepted": accepted, "rejected": rejected, "status": "passed" if not rejected else ("failed" if not accepted else "partial")}
