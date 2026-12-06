from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]

def test_ett_dataset_is_present_and_has_expected_schema():
    path = ROOT / "data/real/world/ett/ETTh1.csv"
    assert path.exists()
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ["date", "HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL", "OT"]
        first = next(reader)
        assert first["date"].startswith("2016-07-01")
        assert float(first["OT"]) > 0

def test_iran_data_acquisition_script_is_present():
    path = ROOT / "data/scripts/download_worldbank_iran.py"
    assert path.exists()
    assert "api.worldbank.org" in path.read_text(encoding="utf-8")
