"""Read-only historian contract and deterministic simulator.

The protocol intentionally exposes read_snapshot only; there are no write methods.
A customer OPC UA/PI/other historian implementation must live in an approved OT
DMZ/edge zone and comply with the customer's certificate and access policies.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Protocol, Sequence

class HistorianReader(Protocol):
    def read_snapshot(self, tag_ids: Sequence[str], *, count: int = 10) -> list[dict[str, Any]]:
        """Return timestamped values from an authorized read-only source."""
        ...

class SyntheticHistorianSimulator:
    """Synthetic signal generator for connector-contract and ingestion tests."""
    source_id = "petromind360-synthetic-historian"

    def read_snapshot(self, tag_ids: Sequence[str], *, count: int = 10) -> list[dict[str, Any]]:
        if not 1 <= count <= 1000:
            raise ValueError("count must be between 1 and 1000")
        now = datetime.now(timezone.utc).replace(microsecond=0)
        units = {"DIST-TEMP-101": "degC", "DIST-PRESS-101": "bar", "DIST-FLOW-101": "m3/h"}
        bases = {"DIST-TEMP-101": 82.0, "DIST-PRESS-101": 1.35, "DIST-FLOW-101": 12.0}
        records = []
        for index in range(count):
            stamp = now - timedelta(seconds=30 * (count - index - 1))
            for tag in tag_ids:
                if tag not in bases:
                    continue
                value = bases[tag] + ((index % 7) - 3) * (0.15 if tag == "DIST-TEMP-101" else 0.01)
                records.append({
                    "tag_id": tag,
                    "timestamp_utc": stamp.isoformat().replace("+00:00", "Z"),
                    "value": round(value, 4),
                    "unit": units[tag],
                    "provenance": "synthetic",
                    "source_id": self.source_id,
                    "quality_flag": "good",
                })
        return records
