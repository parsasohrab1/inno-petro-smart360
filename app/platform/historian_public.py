"""Read-only adapters for repository-pinned public benchmark data.

ETTh1 is measured transformer telemetry, not petrochemical process data. It is
exposed only to exercise the real-data connector contract and provenance path.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Protocol, Sequence


class ReadOnlyHistorian(Protocol):
    def read_snapshot(self, tag_ids: Sequence[str], *, count: int = 100) -> list[dict[str, Any]]: ...


class ETTh1PublicReader:
    source_id = "zhou-etdataset-etth1"
    dataset_version = "ETTh1-repository-pinned"
    columns = ("HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL", "OT")

    def __init__(self, path: Path | None = None):
        self.path = path or Path(__file__).resolve().parents[2] / "data/real/world/ett/ETTh1.csv"

    def read_snapshot(self, tag_ids: Sequence[str], *, count: int = 100) -> list[dict[str, Any]]:
        if not 1 <= count <= 1000:
            raise ValueError("count must be between 1 and 1000")
        if not self.path.is_file():
            raise FileNotFoundError(f"ETTh1 dataset not found at {self.path}")
        requested = set(tag_ids)
        unknown = requested - {f"ETTH1-{name}" for name in self.columns}
        if unknown:
            raise ValueError(f"Unsupported ETTh1 tags: {sorted(unknown)}")
        rows: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            for row in reader:
                timestamp = row.get("date")
                if not timestamp:
                    continue
                for column in self.columns:
                    tag = f"ETTH1-{column}"
                    if tag not in requested:
                        continue
                    raw = row.get(column)
                    if raw in (None, ""):
                        continue
                    rows.append({
                        "tag_id": tag,
                        "timestamp_utc": timestamp + "Z",
                        "value": float(raw),
                        "unit": "dataset_native",
                        "provenance": "public_real",
                        "source_id": self.source_id,
                        "dataset_version": self.dataset_version,
                        "quality_flag": "source_as_published",
                    })
                if len(rows) >= count:
                    break
        return rows


class SyntheticSeedReader:
    """Read the repository-pinned deterministic synthetic demo time series."""

    source_id = "petromind360-seeded-synthetic-v1"
    dataset_version = "synthetic-seed-1"

    def __init__(self, path: Path | None = None):
        self.path = path or Path(__file__).resolve().parents[2] / "data/synthetic/historian_seed.csv"

    def read_snapshot(self, tag_ids: Sequence[str], *, count: int = 100) -> list[dict[str, Any]]:
        if not 1 <= count <= 1000:
            raise ValueError("count must be between 1 and 1000")
        if not self.path.is_file():
            raise FileNotFoundError(f"Synthetic seed dataset not found at {self.path}")
        requested = set(tag_ids)
        rows: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if row.get("tag_id") not in requested:
                    continue
                rows.append({
                    "tag_id": row["tag_id"],
                    "timestamp_utc": row["timestamp_utc"],
                    "value": float(row["value"]),
                    "unit": row["unit"],
                    "provenance": "synthetic",
                    "source_id": self.source_id,
                    "dataset_version": self.dataset_version,
                    "quality_flag": row.get("quality_flag", "good"),
                })
                if len(rows) >= count:
                    break
        unknown = requested - {row["tag_id"] for row in rows}
        if unknown:
            raise ValueError(f"Unknown synthetic seed tags or no rows: {sorted(unknown)}")
        return rows
