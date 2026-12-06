from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_real_data_catalog_is_exposed_and_classified():
    response = client.get("/api/data/catalog")
    assert response.status_code == 200
    payload = response.json()
    ett = next(item for item in payload["datasets"] if item["id"] == "ett_h1")
    iran = next(item for item in payload["datasets"] if item["id"] == "iran_worldbank")
    assert ett["status"] == "downloaded"
    assert ett["data_class"] == "real_observed_public"
    assert iran["data_class"] == "real_national_statistic"
    assert "not plant telemetry" in iran["limitation"]

def test_ml_status_discloses_transfer_only_limitations():
    response = client.get("/api/ml/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["site_calibrated"] is False
    assert payload["data_class"] == "real_observed_public_transfer_benchmark"

def test_iran_petrochemical_effluent_is_in_catalog_and_file_is_present():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    response = client.get("/api/data/catalog")
    assert response.status_code == 200
    record = next(item for item in response.json()["datasets"]
                  if item["id"] == "iran_petrochemical_effluent_2018")
    assert record["status"] == "downloaded_published_summary"
    assert record["data_class"] == "real_observed_public_published_summary"
    assert (root / record["path"]).is_file()
