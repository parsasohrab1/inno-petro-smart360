#!/usr/bin/env python3
"""Download selected observed World Bank indicators for Iran with provenance."""
from __future__ import annotations
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "real" / "iran" / "worldbank_indicators.csv"
META = ROOT / "data" / "real" / "iran" / "worldbank_manifest.json"
INDICATORS = {
    "ER.H2O.FWTL.K3": {
        "name": "Annual freshwater withdrawals, total",
        "unit": "billion cubic meters",
        "upstream_source": "FAO AQUASTAT",
        "license": "CC BY 4.0",
    },
    "ER.H2O.FWST.ZS": {
        "name": "Level of water stress",
        "unit": "percent of available freshwater resources",
        "upstream_source": "FAO AQUASTAT",
        "license": "CC BY 4.0",
    },
    "NV.IND.TOTL.ZS": {
        "name": "Industry value added",
        "unit": "percent of GDP",
        "upstream_source": "World Bank national accounts data",
        "license": "World Bank Open Data; verify current indicator metadata",
    },
}
BASE = "https://api.worldbank.org/v2/country/IRN/indicator/{code}?format=json&per_page=20000"

def main() -> None:
    rows, errors = [], []
    for code, meta in INDICATORS.items():
        url = BASE.format(code=code)
        req = Request(url, headers={"User-Agent": "PetroMind360-data-acquisition/1.0"})
        try:
            with urlopen(req, timeout=45) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, list) or len(payload) < 2:
                raise ValueError(f"Unexpected World Bank API response for {code}")
            for item in payload[1] or []:
                value = item.get("value")
                if value is not None:
                    rows.append({
                        "country": "IRN", "country_name": "Iran, Islamic Rep.",
                        "indicator_code": code, "indicator_name": meta["name"],
                        "year": item.get("date"), "value": value, "unit": meta["unit"],
                        "upstream_source": meta["upstream_source"], "license": meta["license"],
                        "source": "World Bank Indicators API", "source_url": url,
                        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                        "data_class": "real_national_statistic_not_plant_telemetry",
                    })
        except Exception as exc:
            errors.append({"indicator": code, "error": str(exc)})
        time.sleep(0.15)
    if not rows:
        raise RuntimeError(f"No Iran observations downloaded. Errors: {errors}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys())
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    META.write_text(json.dumps({
        "dataset": "World Bank Iran public indicators", "country": "IRN",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows), "indicators": INDICATORS, "errors": errors,
        "classification": "real national statistics; not site/plant operational telemetry",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} observations to {OUT}")
    if errors:
        print("Some indicators failed:", errors)

if __name__ == "__main__":
    main()
