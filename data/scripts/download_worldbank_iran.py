#!/usr/bin/env python3
"""Download observed World Bank indicators for Iran (IRN) as a provenance-tagged CSV."""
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
    "EG.ELC.PROD.KH": "Electricity production (kWh)",
    "EG.ELC.ACCS.ZS": "Access to electricity (% population)",
    "NV.IND.TOTL.ZS": "Industry value added (% GDP)",
    "EN.ATM.CO2E.PC": "CO2 emissions (metric tons per capita)",
    "ER.H2O.FWTL.ZS": "Annual freshwater withdrawals (% internal resources)",
}
BASE = "https://api.worldbank.org/v2/country/IRN/indicator/{code}?format=json&per_page=20000"

def main() -> None:
    rows = []
    errors = []
    for code, label in INDICATORS.items():
        url = BASE.format(code=code)
        req = Request(url, headers={"User-Agent": "PetroMind360-data-acquisition/1.0"})
        try:
            with urlopen(req, timeout=45) as response:
                payload = json.loads(response.read().decode("utf-8"))
            for item in payload[1] or []:
                value = item.get("value")
                if value is not None:
                    rows.append({
                        "country": "IRN", "country_name": "Iran, Islamic Rep.",
                        "indicator_code": code, "indicator_name": label,
                        "year": item.get("date"), "value": value,
                        "unit": "as defined by World Bank indicator metadata",
                        "source": "World Bank Open Data API", "source_url": url,
                        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                        "data_class": "real_national_statistic_not_plant_telemetry",
                    })
        except Exception as exc:
            errors.append({"indicator": code, "error": str(exc)})
        time.sleep(0.15)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = ["country", "country_name", "indicator_code", "indicator_name", "year",
              "value", "unit", "source", "source_url", "retrieved_utc", "data_class"]
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    META.write_text(json.dumps({
        "dataset": "World Bank Iran indicators", "country": "IRN",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows), "indicators": INDICATORS, "errors": errors,
        "license_and_terms": "Review World Bank terms for downstream redistribution and commercial use.",
        "classification": "real national statistics; not site/plant operational telemetry",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} observations to {OUT}")
    if errors:
        print("Some indicators failed:", errors)

if __name__ == "__main__":
    main()
