from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def headers(user, roles, tenants=(), sites=()):
    return {
        "X-Test-User": user,
        "X-Test-Roles": ",".join(roles),
        "X-Test-Tenants": ",".join(tenants),
        "X-Test-Sites": ",".join(sites),
    }

def setup_tenant_site():
    tenant = "tenant-" + uuid4().hex[:10]
    site = "site-" + uuid4().hex[:10]
    response = client.post("/api/v1/tenants", json={"id": tenant, "name": "Synthetic validation tenant"},
                           headers=headers("platform-test", ["platform_admin"]))
    assert response.status_code == 201, response.text
    response = client.post(f"/api/v1/tenants/{tenant}/sites",
                           json={"id": site, "name": "Synthetic test site", "timezone": "UTC"},
                           headers=headers("tenant-admin", ["tenant_admin"], [tenant]))
    assert response.status_code == 201, response.text
    return tenant, site

def test_platform_requires_authentication():
    response = client.get("/api/v1/tenants/nope/audit")
    assert response.status_code == 401

def test_tenant_site_scope_and_role_enforced():
    tenant, site = setup_tenant_site()
    denied_role = client.post(f"/api/v1/tenants/{tenant}/sites/{site}/telemetry",
        json={"records": []}, headers=headers("analyst", ["analyst"], [tenant], [site]))
    assert denied_role.status_code == 403
    denied_scope = client.get(f"/api/v1/tenants/{tenant}/sites/{site}/telemetry",
        headers=headers("other-tenant-user", ["analyst"], ["other-tenant"], [site]))
    assert denied_scope.status_code == 403

def test_dvr_rejects_bad_timestamp_and_unknown_provenance():
    tenant, site = setup_tenant_site()
    response = client.post(f"/api/v1/tenants/{tenant}/sites/{site}/telemetry/validate",
        json={"records": [
            {"tag_id":"T-01","timestamp_utc":"2026-12-07 10:00:00","value":12.3,"unit":"degC","provenance":"customer_real","source_id":"historian"},
            {"tag_id":"T-02","timestamp_utc":"2026-12-07T10:00:00Z","value":12.3,"unit":"degC","provenance":"imaginary","source_id":"historian"}
        ]},
        headers=headers("data-engineer", ["data_engineer"], [tenant], [site]))
    assert response.status_code == 200
    payload = response.json()
    assert payload["received"] == 2
    assert payload["accepted_count"] == 0
    assert payload["rejected_count"] == 2

def test_ingestion_persists_only_valid_rows_and_writes_audit():
    tenant, site = setup_tenant_site()
    response = client.post(f"/api/v1/tenants/{tenant}/sites/{site}/telemetry",
        json={"records": [
            {"tag_id":"P-101","timestamp_utc":"2026-12-07T10:00:00Z","value":5.2,"unit":"bar","provenance":"synthetic","source_id":"test-simulator"},
            {"tag_id":"P-102","timestamp_utc":"not-a-time","value":5.2,"unit":"bar","provenance":"synthetic","source_id":"test-simulator"}
        ]},
        headers=headers("ingest-user", ["data_engineer"], [tenant], [site]))
    assert response.status_code == 202, response.text
    assert response.json()["accepted_count"] == 1
    assert response.json()["rejected_count"] == 1

    rows = client.get(f"/api/v1/tenants/{tenant}/sites/{site}/telemetry",
        headers=headers("analyst", ["analyst"], [tenant], [site]))
    assert rows.status_code == 200
    assert rows.json()["count"] == 1
    assert rows.json()["records"][0]["tag_id"] == "P-101"

    audit = client.get(f"/api/v1/tenants/{tenant}/audit",
        headers=headers("auditor", ["auditor"], [tenant]))
    assert audit.status_code == 200
    assert any(event["action"] == "telemetry.ingest" for event in audit.json()["events"])


def test_test_identity_headers_are_disabled_outside_test_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    response = client.get("/api/v1/tenants/tenant-x/audit",
        headers=headers("forged-admin", ["platform_admin"]))
    assert response.status_code == 401


def test_synthetic_historian_read_only_simulator_flows_through_dvr():
    tenant, site = setup_tenant_site()
    auth = headers("historian-engineer", ["data_engineer"], [tenant], [site])
    sample = client.get(
        f"/api/v1/tenants/{tenant}/sites/{site}/historian/simulator/sample?count=2",
        headers=auth,
    )
    assert sample.status_code == 200
    payload = sample.json()
    assert payload["mode"] == "synthetic_simulator"
    assert payload["read_only"] is True
    assert len(payload["records"]) == 6
    assert all(record["provenance"] == "synthetic" for record in payload["records"])

    ingested = client.post(
        f"/api/v1/tenants/{tenant}/sites/{site}/telemetry",
        json={"records": payload["records"]},
        headers=auth,
    )
    assert ingested.status_code == 202
    assert ingested.json()["accepted_count"] == 6
