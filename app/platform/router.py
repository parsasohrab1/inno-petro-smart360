from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.platform.auth import Principal, get_principal, require_roles, require_scope
from app.platform.db import get_db
from app.platform.dvr import validate_batch
from app.platform.models import AuditEvent, Site, Telemetry, Tenant
from app.platform.historian import SyntheticHistorianSimulator

router = APIRouter(prefix="/api/v1", tags=["platform-foundation"])

class TenantInput(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)

class SiteInput(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)
    timezone: str = "UTC"

class TelemetryBatch(BaseModel):
    records: list[dict[str, Any]] = Field(min_length=1, max_length=10000)

def write_audit(db: Session, actor: str, tenant: str, site: str | None, action: str,
                resource: str, outcome: str, details: dict[str, Any] | None = None):
    db.add(AuditEvent(actor_id=actor, tenant_id=tenant, site_id=site, action=action,
                      resource=resource, outcome=outcome,
                      details_json=json.dumps(details or {}, ensure_ascii=False, sort_keys=True)))
    db.commit()

@router.post("/tenants", status_code=201)
def create_tenant(payload: TenantInput, principal: Principal = Depends(require_roles("platform_admin")),
                  db: Session = Depends(get_db)):
    if db.get(Tenant, payload.id):
        raise HTTPException(status_code=409, detail="Tenant already exists")
    db.add(Tenant(id=payload.id, name=payload.name))
    db.commit()
    write_audit(db, principal.subject, payload.id, None, "tenant.create", payload.id, "success")
    return {"id": payload.id, "name": payload.name}

@router.post("/tenants/{tenant_id}/sites", status_code=201)
def create_site(tenant_id: str, payload: SiteInput,
                principal: Principal = Depends(require_roles("tenant_admin", "site_admin")),
                db: Session = Depends(get_db)):
    require_scope(principal, tenant_id)
    if not db.get(Tenant, tenant_id):
        raise HTTPException(status_code=404, detail="Tenant not found")
    if db.get(Site, payload.id):
        raise HTTPException(status_code=409, detail="Site already exists")
    site = Site(id=payload.id, tenant_id=tenant_id, name=payload.name, timezone=payload.timezone)
    db.add(site)
    db.commit()
    write_audit(db, principal.subject, tenant_id, payload.id, "site.create", payload.id, "success")
    return {"id": site.id, "tenant_id": tenant_id, "name": site.name}

@router.post("/tenants/{tenant_id}/sites/{site_id}/telemetry/validate")
def validate_telemetry(tenant_id: str, site_id: str, payload: TelemetryBatch,
                       principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "site_admin")),
                       db: Session = Depends(get_db)):
    require_scope(principal, tenant_id, site_id)
    site = db.get(Site, site_id)
    if not site or site.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Site not found in tenant")
    result = validate_batch(payload.records, tenant_id=tenant_id, site_id=site_id)
    write_audit(db, principal.subject, tenant_id, site_id, "telemetry.dvr", "telemetry_batch",
                "success" if result["rejected_count"] == 0 else "partial",
                {"received": result["received"], "accepted": result["accepted_count"], "rejected": result["rejected_count"]})
    return result

@router.post("/tenants/{tenant_id}/sites/{site_id}/telemetry", status_code=202)
def ingest_telemetry(tenant_id: str, site_id: str, payload: TelemetryBatch,
                     principal: Principal = Depends(require_roles("data_engineer", "site_admin")),
                     db: Session = Depends(get_db)):
    require_scope(principal, tenant_id, site_id)
    site = db.get(Site, site_id)
    if not site or site.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Site not found in tenant")
    result = validate_batch(payload.records, tenant_id=tenant_id, site_id=site_id)
    for accepted in result["accepted"]:
        db.add(Telemetry(tenant_id=tenant_id, site_id=site_id, tag_id=str(accepted["tag_id"]),
                         timestamp_utc=str(accepted["timestamp_utc"]), value=float(accepted["value"]),
                         unit=str(accepted["unit"]), quality_flag=accepted.get("quality_flag"),
                         provenance=str(accepted["provenance"]), source_id=str(accepted["source_id"]),
                         dataset_version=accepted.get("dataset_version")))
    db.commit()
    write_audit(db, principal.subject, tenant_id, site_id, "telemetry.ingest", "telemetry_batch",
                "success" if result["rejected_count"] == 0 else "partial",
                {"received": result["received"], "accepted": result["accepted_count"], "rejected": result["rejected_count"]})
    return {"status": result["status"], "accepted_count": result["accepted_count"],
            "rejected_count": result["rejected_count"], "note": "Accepted records stored; rejected records were not persisted."}

@router.get("/tenants/{tenant_id}/sites/{site_id}/telemetry")
def list_telemetry(tenant_id: str, site_id: str, limit: int = 500,
                   principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "analyst", "operator_readonly", "auditor", "site_admin", "tenant_admin")),
                   db: Session = Depends(get_db)):
    require_scope(principal, tenant_id, site_id)
    rows = db.scalars(select(Telemetry).where(Telemetry.tenant_id == tenant_id, Telemetry.site_id == site_id)
                      .order_by(Telemetry.timestamp_utc.desc()).limit(max(1, min(limit, 5000)))).all()
    return {"count": len(rows), "records": [{"tag_id": r.tag_id, "timestamp_utc": r.timestamp_utc,
            "value": r.value, "unit": r.unit, "provenance": r.provenance, "source_id": r.source_id} for r in rows]}

@router.get("/tenants/{tenant_id}/audit")
def list_audit(tenant_id: str, limit: int = 200,
               principal: Principal = Depends(require_roles("auditor", "tenant_admin", "platform_admin")),
               db: Session = Depends(get_db)):
    require_scope(principal, tenant_id)
    rows = db.scalars(select(AuditEvent).where(AuditEvent.tenant_id == tenant_id)
                      .order_by(AuditEvent.id.desc()).limit(max(1, min(limit, 1000)))).all()
    return {"count": len(rows), "events": [{"id": r.id, "event_time_utc": r.event_time_utc.isoformat(),
            "actor_id": r.actor_id, "tenant_id": r.tenant_id, "site_id": r.site_id,
            "action": r.action, "resource": r.resource, "outcome": r.outcome,
            "details": json.loads(r.details_json)} for r in rows]}


@router.get("/tenants/{tenant_id}/sites/{site_id}/historian/simulator/sample")
def historian_simulator_sample(
    tenant_id: str,
    site_id: str,
    count: int = 10,
    tags: str = Query(default="DIST-TEMP-101,DIST-PRESS-101,DIST-FLOW-101"),
    principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "site_admin")),
    db: Session = Depends(get_db),
):
    """Return synthetic historian readings for read-only connector-contract testing."""
    require_scope(principal, tenant_id, site_id)
    site = db.get(Site, site_id)
    if not site or site.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Site not found in tenant")
    if not 1 <= count <= 1000:
        raise HTTPException(status_code=422, detail="count must be between 1 and 1000")
    tag_ids = [tag.strip() for tag in tags.split(",") if tag.strip()]
    if not tag_ids or len(tag_ids) > 50:
        raise HTTPException(status_code=422, detail="Provide between 1 and 50 tag IDs")
    records = SyntheticHistorianSimulator().read_snapshot(tag_ids, count=count)
    write_audit(db, principal.subject, tenant_id, site_id, "historian.simulator.read",
                "synthetic_historian", "success", {"record_count": len(records), "tags": tag_ids})
    return {
        "mode": "synthetic_simulator",
        "read_only": True,
        "provenance": "synthetic",
        "records": records,
        "note": "Synthetic connector test data only; this endpoint is not connected to a live Historian or OT network.",
    }
