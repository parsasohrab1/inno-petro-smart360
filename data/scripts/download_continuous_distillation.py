"""Download and safely extract the public TUM continuous-distillation dataset.

The script intentionally fails closed if the Zenodo record's file name or MD5
changes. It never writes to the source dataset directory unless the archive
passes its checksum and ZIP integrity checks.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

RECORD_ID = "17628963"
RECORD_API = f"https://zenodo.org/api/records/{RECORD_ID}"
EXPECTED_FILENAME = "ContinuousDistillationData.zip"
EXPECTED_MD5 = "9d57e894374486e130ff9885cd741f7e"
DEST = Path("data/real/world/chemical_process/continuous_distillation")


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "PetroMind360-dataset-acquisition/1.0"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def md5_file(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_extract(archive: Path, destination: Path) -> None:
    root = destination.resolve()
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"Corrupt ZIP member: {bad}")
        for member in zf.infolist():
            target = (destination / member.filename).resolve()
            if target != root and root not in target.parents:
                raise RuntimeError(f"Unsafe archive path: {member.filename}")
        zf.extractall(destination)


def main() -> None:
    record = fetch_json(RECORD_API)
    files = record.get("files", [])
    item = next((f for f in files if f.get("key") == EXPECTED_FILENAME), None)
    if not item:
        raise RuntimeError(f"Expected archive not found in Zenodo record {RECORD_ID}")
    checksum = item.get("checksum", "")
    if checksum and checksum.lower() != f"md5:{EXPECTED_MD5}":
        raise RuntimeError(f"Zenodo checksum changed: {checksum}; review record before updating pin")
    links = item.get("links", {})
    download_url = links.get("self") or links.get("download")
    if not download_url:
        raise RuntimeError("Zenodo file download URL missing")

    DEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="petromind-distill-") as tmp:
        tmpdir = Path(tmp)
        archive = tmpdir / EXPECTED_FILENAME
        req = urllib.request.Request(download_url, headers={"User-Agent": "PetroMind360-dataset-acquisition/1.0"})
        with urllib.request.urlopen(req, timeout=180) as response, archive.open("wb") as out:
            shutil.copyfileobj(response, out)
        actual_md5 = md5_file(archive)
        if actual_md5 != EXPECTED_MD5:
            raise RuntimeError(f"MD5 mismatch: expected {EXPECTED_MD5}, got {actual_md5}")

        staging = tmpdir / "extracted"
        staging.mkdir()
        safe_extract(archive, staging)

        if DEST.exists() and any(DEST.iterdir()):
            raise RuntimeError(f"Destination is not empty; refusing overwrite: {DEST}")
        DEST.mkdir(parents=True, exist_ok=True)
        shutil.copy2(archive, DEST / EXPECTED_FILENAME)
        for child in staging.iterdir():
            target = DEST / child.name
            if target.exists():
                raise RuntimeError(f"Extraction collision: {target}")
            if child.is_dir():
                shutil.copytree(child, target)
            else:
                shutil.copy2(child, target)

        manifest = {
            "dataset": "TUM continuous distillation mini-plant",
            "zenodo_record": RECORD_ID,
            "doi": f"10.5281/zenodo.{RECORD_ID}",
            "license": record.get("metadata", {}).get("license", {}).get("id", "verify-on-record"),
            "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            "archive": EXPECTED_FILENAME,
            "archive_bytes": archive.stat().st_size,
            "archive_md5": actual_md5,
            "record_file_size_bytes": item.get("size"),
            "source_url": f"https://zenodo.org/records/{RECORD_ID}",
            "note": "The associated paper reports ~580 h while the Zenodo description reports 630 h; retain both source statements.",
        }
        (DEST / "acquisition_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Acquired and verified dataset at {DEST}")


if __name__ == "__main__":
    main()
