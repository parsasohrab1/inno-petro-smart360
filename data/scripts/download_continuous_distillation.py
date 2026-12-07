"""Acquire the TUM continuous-distillation dataset using live Zenodo metadata.

The downloader discovers the archive key and checksum from the record at runtime.
Set PETROMIND_TUM_FILENAME only when a reviewed immutable file key is required.
The destination is created atomically after checksum, ZIP and path checks pass.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

RECORD_ID = "17628963"
RECORD_API = f"https://zenodo.org/api/records/{RECORD_ID}"
EXPECTED_FILENAME = os.getenv("PETROMIND_TUM_FILENAME", "").strip()
DEST = Path("data/real/world/chemical_process/continuous_distillation")
USER_AGENT = "PetroMind360-dataset-acquisition/2.0"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def digest_file(path: Path, algorithm: str) -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def choose_archive(files: list[dict]) -> dict:
    candidates = [item for item in files if str(item.get("key", "")).lower().endswith(".zip")]
    if EXPECTED_FILENAME:
        candidates = [item for item in candidates if item.get("key") == EXPECTED_FILENAME]
    if len(candidates) != 1:
        keys = [item.get("key") for item in candidates]
        raise RuntimeError(
            "Expected exactly one ZIP archive (or set PETROMIND_TUM_FILENAME); "
            f"candidates={keys}"
        )
    return candidates[0]


def download_with_retries(url: str, destination: Path, attempts: int = 4) -> None:
    last_error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=300) as response, destination.open("wb") as out:
                shutil.copyfileobj(response, out, length=1024 * 1024)
            return
        except Exception as exc:  # retry transient network failures
            last_error = exc
            destination.unlink(missing_ok=True)
            if attempt + 1 < attempts:
                time.sleep(min(2 ** attempt, 15))
    raise RuntimeError(f"Dataset download failed after {attempts} attempts: {last_error}")


def verify_source_checksum(path: Path, checksum: str) -> tuple[str, str]:
    if not checksum or ":" not in checksum:
        raise RuntimeError("Zenodo did not provide a recognized checksum; refusing unverified archive")
    algorithm, expected = checksum.lower().split(":", 1)
    if algorithm not in {"md5", "sha256"}:
        raise RuntimeError(f"Unsupported Zenodo checksum algorithm: {algorithm}")
    actual = digest_file(path, algorithm)
    if actual != expected:
        raise RuntimeError(f"{algorithm} mismatch: expected {expected}, got {actual}")
    return algorithm, actual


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
    item = choose_archive(record.get("files", []))
    key = item["key"]
    links = item.get("links", {})
    download_url = links.get("download") or links.get("self")
    if not download_url:
        raise RuntimeError(f"Zenodo download URL missing for {key}")
    expected_size = item.get("size")

    DEST.parent.mkdir(parents=True, exist_ok=True)
    if DEST.exists():
        raise RuntimeError(f"Destination already exists; refusing overwrite: {DEST}")

    with tempfile.TemporaryDirectory(prefix="petromind-distill-") as tmp:
        tmpdir = Path(tmp)
        archive = tmpdir / Path(key).name
        download_with_retries(download_url, archive)
        if expected_size is not None and archive.stat().st_size != int(expected_size):
            raise RuntimeError(
                f"File size mismatch: Zenodo={expected_size}, downloaded={archive.stat().st_size}"
            )
        algorithm, source_digest = verify_source_checksum(archive, item.get("checksum", ""))

        staging = tmpdir / "staging"
        staging.mkdir()
        safe_extract(archive, staging)

        final_stage = tmpdir / "final"
        final_stage.mkdir()
        shutil.copy2(archive, final_stage / Path(key).name)
        for child in staging.iterdir():
            target = final_stage / child.name
            if target.exists():
                raise RuntimeError(f"Archive member collides with archive name: {child.name}")
            if child.is_dir():
                shutil.copytree(child, target)
            else:
                shutil.copy2(child, target)

        manifest = {
            "dataset": "TUM continuous distillation mini-plant",
            "zenodo_record": RECORD_ID,
            "doi": f"10.5281/zenodo.{RECORD_ID}",
            "record_version": record.get("metadata", {}).get("version"),
            "license": record.get("metadata", {}).get("license", {}).get("id", "verify-on-record"),
            "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            "archive": key,
            "archive_bytes": archive.stat().st_size,
            "zenodo_checksum": item.get("checksum"),
            "verified_checksum_algorithm": algorithm,
            "verified_checksum": source_digest,
            "archive_sha256": digest_file(archive, "sha256"),
            "record_file_size_bytes": expected_size,
            "source_url": f"https://zenodo.org/records/{RECORD_ID}",
            "note": "The associated paper reports approximately 580 h while the Zenodo description reports 630 h; retain both source statements.",
        }
        (final_stage / "acquisition_manifest.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8"
        )
        # Atomic publish: no partial destination is visible.
        final_stage.rename(DEST)

    print(f"Acquired and verified Zenodo record {RECORD_ID} at {DEST}")


if __name__ == "__main__":
    main()
