from __future__ import annotations

import json
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.platform.auth import Principal, get_principal, require_roles, require_scope
from app.platform.db import get_db
from app.platform.dvr_advanced import validate_records
from app.platform.historian_public import ETTh1PublicReader, SyntheticSeedReader
from app.platform.models import AuditEvent, Site, Telemetry

router = APIRouter(prefix="/api/v1", tags=["historian-dvr-integration"])


class AdvancedDVRRequest(BaseModel):
    records: list[dict[str, Any]] = Field(min_length=1, max_length=10000)
    tag_rules: dict[str, dict[str, Any]] = Field(default_factory=dict, max_length=500)


def _audit(db: Session, principal: Principal, tenant_id: str, site_id: str,
           action: str, details: dict[str, Any]) -> None:
    db.add(AuditEvent(
        actor_id=principal.subject, tenant_id=tenant_id, site_id=site_id,
        action=action, resource="telemetry_batch", outcome="success",
        details_json=json.dumps(details, ensure_ascii=False, sort_keys=True),
    ))
    db.commit()


def _site_or_404(db: Session, tenant_id: str, site_id: str) -> None:
    site = db.get(Site, site_id)
    if not site or site.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Site not found in tenant")


@router.get("/tenants/{tenant_id}/sites/{site_id}/historian/public/ett/sample")
def public_ett_historian_sample(
    tenant_id: str,
    site_id: str,
    count: int = Query(default=100, ge=1, le=1000),
    tags: str = Query(default="ETTH1-OT,ETTH1-HUFL"),
    principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "site_admin")),
    db: Session = Depends(get_db),
):
    """Read an immutable public real-data benchmark; no writes to the source dataset."""
    require_scope(principal, tenant_id, site_id)
    _site_or_404(db, tenant_id, site_id)
    tag_ids = [item.strip().upper() for item in tags.split(",") if item.strip()]
    if not tag_ids or len(tag_ids) > 7:
        raise HTTPException(status_code=422, detail="Provide between 1 and 7 ETTh1 tag IDs")
    try:
        records = ETTh1PublicReader().read_snapshot(tag_ids, count=count)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _audit(db, principal, tenant_id, site_id, "historian.public_real.read", {
        "record_count": len(records), "tags": tag_ids, "source_id": "zhou-etdataset-etth1",
    })
    return {
        "mode": "public_real_benchmark",
        "read_only": True,
        "provenance": "public_real",
        "dataset": "ETTh1",
        "dataset_domain": "electricity_transformer_telemetry",
        "petrochemical_process_data": False,
        "records": records,
        "source_url": "https://github.com/zhouhaoyi/ETDataset",
        "license": "CC BY-ND 4.0; review upstream terms before downstream redistribution",
        "note": "Real measured transformer data for connector/DVR testing only; not a petrochemical plant Historian.",
    }


@router.get("/tenants/{tenant_id}/sites/{site_id}/historian/synthetic/seed")
def synthetic_seed_historian_sample(
    tenant_id: str,
    site_id: str,
    count: int = Query(default=72, ge=1, le=1000),
    tags: str = Query(default="DIST-TEMP-101,DIST-PRESS-101,DIST-FLOW-101"),
    principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "site_admin")),
    db: Session = Depends(get_db),
):
    """Read the prebuilt deterministic synthetic seed; source file is never modified."""
    require_scope(principal, tenant_id, site_id)
    _site_or_404(db, tenant_id, site_id)
    tag_ids = [item.strip() for item in tags.split(",") if item.strip()]
    try:
        records = SyntheticSeedReader().read_snapshot(tag_ids, count=count)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _audit(db, principal, tenant_id, site_id, "historian.synthetic_seed.read", {
        "record_count": len(records), "tags": tag_ids, "source_id": "petromind360-seeded-synthetic-v1",
    })
    return {
        "mode": "synthetic_seed",
        "read_only": True,
        "provenance": "synthetic",
        "dataset": "PetroMind360 synthetic seed v1",
        "records": records,
        "note": "Prepared synthetic data with a labelled injected deviation; not measured plant data.",
    }


@router.post("/tenants/{tenant_id}/sites/{site_id}/telemetry/dvr/validate")
def advanced_dvr_validate(
    tenant_id: str,
    site_id: str,
    payload: AdvancedDVRRequest,
    principal: Principal = Depends(require_roles("data_engineer", "process_engineer", "site_admin")),
    db: Session = Depends(get_db),
):
    require_scope(principal, tenant_id, site_id)
    _site_or_404(db, tenant_id, site_id)
    result = validate_records(payload.records, tenant_id=tenant_id, site_id=site_id,
                              tag_rules=payload.tag_rules)
    _audit(db, principal, tenant_id, site_id, "telemetry.dvr.advanced", {
        "received": result["received"], "accepted": result["accepted_count"],
        "rejected": result["rejected_count"], "rules_applied": result["rules_applied"],
    })
    return result


@router.post("/tenants/{tenant_id}/sites/{site_id}/telemetry/dvr/ingest", status_code=202)
def advanced_dvr_ingest(
    tenant_id: str,
    site_id: str,
    payload: AdvancedDVRRequest,
    principal: Principal = Depends(require_roles("data_engineer", "site_admin")),
    db: Session = Depends(get_db),
):
    require_scope(principal, tenant_id, site_id)
    _site_or_404(db, tenant_id, site_id)
    result = validate_records(payload.records, tenant_id=tenant_id, site_id=site_id,
                              tag_rules=payload.tag_rules)
    for row in result["accepted"]:
        db.add(Telemetry(
            tenant_id=tenant_id, site_id=site_id, tag_id=str(row["tag_id"]),
            timestamp_utc=str(row["timestamp_utc"]), value=float(row["value"]),
            unit=str(row["unit"]), quality_flag=row.get("quality_flag"),
            provenance=str(row["provenance"]), source_id=str(row["source_id"]),
            dataset_version=row.get("dataset_version"),
        ))
    db.commit()
    _audit(db, principal, tenant_id, site_id, "telemetry.dvr.ingest", {
        "received": result["received"], "accepted": result["accepted_count"],
        "rejected": result["rejected_count"], "rules_applied": result["rules_applied"],
    })
    return {
        "status": result["status"],
        "accepted_count": result["accepted_count"],
        "rejected_count": result["rejected_count"],
        "rejected": result["rejected"],
        "persisted_provenance_counts": {
            kind: sum(1 for row in result["accepted"] if row.get("provenance") == kind)
            for kind in ("synthetic", "public_real", "customer_real", "derived")
        },
        "note": "Only DVR-accepted rows were persisted; source datasets remain read-only.",
    }
