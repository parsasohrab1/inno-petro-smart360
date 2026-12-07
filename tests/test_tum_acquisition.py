from __future__ import annotations

import hashlib
import importlib.util
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "data" / "scripts" / "download_continuous_distillation.py"
SPEC = importlib.util.spec_from_file_location("tum_acquisition", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(module)


def test_choose_archive_requires_single_zip(monkeypatch):
    monkeypatch.setattr(module, "EXPECTED_FILENAME", "")
    item = module.choose_archive([{"key": "readme.txt"}, {"key": "dataset.zip"}])
    assert item["key"] == "dataset.zip"


def test_choose_archive_fails_on_ambiguous_zip(monkeypatch):
    monkeypatch.setattr(module, "EXPECTED_FILENAME", "")
    try:
        module.choose_archive([{"key": "a.zip"}, {"key": "b.zip"}])
    except RuntimeError as exc:
        assert "exactly one ZIP" in str(exc)
    else:
        raise AssertionError("ambiguous archives must fail closed")


def test_source_checksum_is_verified(tmp_path):
    payload = b"petromind-checksum-test"
    path = tmp_path / "source.bin"
    path.write_bytes(payload)
    expected = hashlib.sha256(payload).hexdigest()
    algorithm, actual = module.verify_source_checksum(path, f"sha256:{expected}")
    assert algorithm == "sha256"
    assert actual == expected


def test_checksum_mismatch_fails(tmp_path):
    path = tmp_path / "source.bin"
    path.write_bytes(b"wrong")
    try:
        module.verify_source_checksum(path, "md5:00000000000000000000000000000000")
    except RuntimeError as exc:
        assert "mismatch" in str(exc)
    else:
        raise AssertionError("checksum mismatch must fail")


def test_safe_extract_rejects_path_traversal(tmp_path):
    archive = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("../escape.txt", "not allowed")
    destination = tmp_path / "extract"
    destination.mkdir()
    try:
        module.safe_extract(archive, destination)
    except RuntimeError as exc:
        assert "Unsafe archive path" in str(exc)
    else:
        raise AssertionError("path traversal must fail")
