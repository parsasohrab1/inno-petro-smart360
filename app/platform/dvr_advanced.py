"""Configurable, provenance-aware data validation and reconciliation gate.

This is a deterministic quality gate, not a physical mass/energy-balance solver.
Tag-specific limits and engineering approvals must come from each customer.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

ALLOWED_PROVENANCE = {"synthetic", "public_real", "customer_real", "derived"}


def _parse_time(value: Any) -> datetime | None:
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            return None
        return stamp.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def validate_records(
    records: list[dict[str, Any]],
    *,
    tenant_id: str,
    site_id: str,
    tag_rules: dict[str, dict[str, Any]] | None = None,
    max_future_seconds: int = 300,
) -> dict[str, Any]:
    """Validate schema, provenance, scope, units, range, cadence and rate of change.

    Rules are optional and must be approved per-site. Historical public benchmarks
    may disable freshness checks; timestamps are still required and timezone-aware.
    """
    rules = tag_rules or {}
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    prior: dict[str, tuple[datetime, float]] = {}
    now = datetime.now(timezone.utc)

    for index, record in enumerate(records):
        issues: list[dict[str, str]] = []

        def issue(rule: str, field: str, message: str, severity: str = "error") -> None:
            issues.append({"rule": rule, "field": field, "severity": severity, "message": message})

        required = ("tag_id", "timestamp_utc", "value", "unit", "provenance", "source_id")
        missing = [key for key in required if record.get(key) in (None, "")]
        for key in missing:
            issue("required_field", key, f"{key} is required")

        tag = str(record.get("tag_id", ""))
        stamp_text = str(record.get("timestamp_utc", ""))
        stamp = _parse_time(stamp_text)
        if not missing:
            if stamp is None:
                issue("timestamp_timezone", "timestamp_utc", "ISO-8601 timestamp with timezone is required")
            elif (stamp - now).total_seconds() > max_future_seconds:
                issue("future_timestamp", "timestamp_utc", "timestamp is too far in the future")

        value = None
        if not missing:
            try:
                value = float(record["value"])
                if not math.isfinite(value):
                    raise ValueError("non-finite")
            except (TypeError, ValueError):
                issue("numeric_value", "value", "value must be finite numeric")

        if record.get("provenance") not in ALLOWED_PROVENANCE:
            issue("provenance_enum", "provenance", "unknown provenance class")
        if record.get("tenant_id") not in (None, tenant_id) or record.get("site_id") not in (None, site_id):
            issue("scope_mismatch", "tenant_id/site_id", "record scope does not match request scope")

        duplicate_key = (tag, stamp_text)
        if duplicate_key in seen:
            issue("duplicate_timestamp", "tag_id/timestamp_utc", "duplicate tag timestamp in batch")
        seen.add(duplicate_key)

        rule = rules.get(tag, {})
        if rule and not issues:
            expected_unit = rule.get("unit")
            if expected_unit and record.get("unit") != expected_unit:
                issue("unit_mismatch", "unit", f"expected {expected_unit}, received {record.get('unit')}")
            if value is not None:
                minimum, maximum = rule.get("min_valid"), rule.get("max_valid")
                if minimum is not None and value < float(minimum):
                    issue("engineering_range_low", "value", f"value is below approved minimum {minimum}")
                if maximum is not None and value > float(maximum):
                    issue("engineering_range_high", "value", f"value exceeds approved maximum {maximum}")
            if stamp is not None and value is not None:
                previous = prior.get(tag)
                max_rate = rule.get("max_rate_per_second")
                if previous and max_rate is not None:
                    old_stamp, old_value = previous
                    elapsed = (stamp - old_stamp).total_seconds()
                    if elapsed > 0 and abs(value - old_value) / elapsed > float(max_rate):
                        issue("rate_of_change", "value", "rate of change exceeds approved tag limit")
                prior[tag] = (stamp, value)

            interval = rule.get("expected_interval_seconds")
            if interval and stamp is not None:
                previous_stamp = prior.get(f"{tag}::__cadence")
                if previous_stamp:
                    gap = abs((stamp - previous_stamp[0]).total_seconds())
                    if gap > float(interval) * 1.5:
                        issue("sampling_gap", "timestamp_utc", f"sampling gap {gap:.1f}s exceeds 1.5x expected interval")
                prior[f"{tag}::__cadence"] = (stamp, value or 0.0)

        item = {"index": index, "tag_id": record.get("tag_id"), "issues": issues}
        (rejected if issues else accepted).append(item if issues else {"index": index, **record})

    return {
        "received": len(records),
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "accepted": accepted,
        "rejected": rejected,
        "status": "passed" if not rejected else ("failed" if not accepted else "partial"),
        "quality_gate": "schema+provenance+scope+duplicates+approved_tag_rules",
        "rules_applied": len(rules),
        "note": "No automatic unit conversion or physical mass/energy reconciliation is performed.",
    }
