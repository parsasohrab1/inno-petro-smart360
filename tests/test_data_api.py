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
