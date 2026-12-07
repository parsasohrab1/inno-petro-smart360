from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.platform.dvr_advanced import validate_records
from app.platform.historian_public import ETTh1PublicReader


def test_etth1_reader_emits_public_real_provenance():
    rows = ETTh1PublicReader().read_snapshot(["ETTH1-OT", "ETTH1-HUFL"], count=8)
    assert len(rows) == 8
    assert all(row["provenance"] == "public_real" for row in rows)
    assert all(row["source_id"] == "zhou-etdataset-etth1" for row in rows)
    assert all(row["unit"] == "dataset_native" for row in rows)
    assert all(row["timestamp_utc"].endswith("Z") for row in rows)


def test_advanced_dvr_applies_units_ranges_and_rate_rules():
    now = datetime.now(timezone.utc)
    records = [
        {"tag_id":"T-101","timestamp_utc":now.isoformat(),"value":20,"unit":"degC",
         "provenance":"customer_real","source_id":"customer-historian"},
        {"tag_id":"T-101","timestamp_utc":(now+timedelta(seconds=1)).isoformat(),"value":80,"unit":"degC",
         "provenance":"customer_real","source_id":"customer-historian"},
        {"tag_id":"T-102","timestamp_utc":now.isoformat(),"value":10,"unit":"bar",
         "provenance":"public_real","source_id":"public-benchmark"},
    ]
    result = validate_records(records, tenant_id="tenant-a", site_id="site-a", tag_rules={
        "T-101":{"unit":"degC","min_valid":0,"max_valid":100,"max_rate_per_second":5},
        "T-102":{"unit":"kPa","min_valid":0,"max_valid":200},
    })
    assert result["received"] == 3
    assert result["accepted_count"] == 1
    assert result["rejected_count"] == 2
    rules = {issue["rule"] for item in result["rejected"] for issue in item["issues"]}
    assert "rate_of_change" in rules
    assert "unit_mismatch" in rules


def test_advanced_dvr_keeps_synthetic_and_real_provenance_separate():
    now = datetime.now(timezone.utc).isoformat()
    records = [
        {"tag_id":"S-1","timestamp_utc":now,"value":1,"unit":"bar","provenance":"synthetic","source_id":"sim"},
        {"tag_id":"R-1","timestamp_utc":now,"value":1,"unit":"bar","provenance":"public_real","source_id":"benchmark"},
    ]
    result = validate_records(records, tenant_id="t", site_id="s")
    assert result["accepted_count"] == 2
    assert {row["provenance"] for row in result["accepted"]} == {"synthetic", "public_real"}
