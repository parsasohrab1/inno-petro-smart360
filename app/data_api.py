from pathlib import Path
import json
from fastapi import APIRouter

router = APIRouter(tags=["data-and-ml"])
ROOT = Path(__file__).resolve().parents[1]

DATASETS = [
    {
        "id": "ett_h1",
        "name": "ETTh1 real transformer telemetry",
        "data_class": "real_observed_public",
        "geography": "China; two electricity transformer stations",
        "modules": ["PetroMonitor", "PetroOptimize"],
        "path": "data/real/world/ett/ETTh1.csv",
        "source": "https://github.com/zhouhaoyi/ETDataset",
        "license": "CC BY-ND 4.0; raw file unchanged",
        "status": "downloaded",
        "limitation": "Transfer benchmark only; not petrochemical site data",
    },
    {
        "id": "iran_worldbank",
        "name": "Iran national energy, water and environment indicators",
        "data_class": "real_national_statistic",
        "geography": "Iran",
        "modules": ["PetroDecision", "PetroMarket"],
        "path": "data/real/iran/worldbank_indicators.csv",
        "source": "https://api.worldbank.org/v2/country/IRN",
        "license": "Review World Bank terms before redistribution/commercial use",
        "status": "downloaded" if (ROOT / "data/real/iran/worldbank_indicators.csv").exists() else "acquisition_script_ready",
        "limitation": "National statistics; not plant telemetry. Water series carry the same value forward for 2004-2022 and are not suitable for naive annual time-series training",
    },
    {
        "id": "iran_petrochemical_effluent_2018",
        "name": "Iran petrochemical complex effluent published measurements (2018 summary)",
        "data_class": "real_observed_public_published_summary",
        "geography": "Iran; complex anonymized by authors",
        "modules": ["PetroWater AI", "PetroDecision"],
        "path": "data/real/iran/petrochemical_effluent_2018_summary.csv",
        "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6139488/",
        "license": "CC BY 4.0",
        "status": "downloaded_published_summary",
        "limitation": "Published channel-level summary only; underlying 150 sample-level rows are not present in this CSV; insufficient for ML fitting",
    },
    {
        "id": "swat_wadi",
        "name": "SWaT / WADI water ICS testbed",
        "data_class": "real_testbed",
        "geography": "Singapore research testbeds",
        "modules": ["PetroWater AI", "PetroSecure AI", "PetroMonitor"],
        "path": None,
        "source": "https://itrust.sutd.edu.sg/itrust-labs_datasets/",
        "license": "Formal access request and data agreement required",
        "status": "access_request_required",
        "limitation": "Do not redistribute without iTrust permission",
    },
]

@router.get("/api/data/catalog")
def data_catalog():
    return {"count": len(DATASETS), "datasets": DATASETS,
            "synthetic_data_separate": True,
            "note": "Dataset class and limitations must be retained in every model and dashboard output."}

@router.get("/api/ml/status")
def ml_status():
    metrics_path = ROOT / "models/real/ett/metrics.json"
    model_path = ROOT / "models/real/ett/ett_ot_forecast.joblib"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else None
    return {
        "benchmark": "ETTh1 next-hour transformer oil-temperature forecast",
        "data_class": "real_observed_public_transfer_benchmark",
        "training_script": "ml/train_ett_forecast.py",
        "model_available": model_path.exists(),
        "metrics_available": metrics_path.exists(),
        "model_artifact_available": True,
        "model_artifact_url": "https://github.com/parsasohrab1/inno-ppt-petromind360/actions/runs/47648489919/artifacts/15986747980",
        "model_artifact_name": "petromind360-ett-real-data-model",
        "model_approved": bool(metrics and metrics.get("promotion_status") == "approved_for_transfer_benchmark_only"),
        "metrics": metrics,
        "site_calibrated": False,
        "warning": "This benchmark is not a petrochemical-site model and must not drive plant control.",
    }
