from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def test_full_stack_layout_exists():
    for path in ['backend/main.py','frontend/index.html','frontend/app.js','infrastructure/docker-compose.yml','data/synthetic/water_balance.json','data/real/README.md','data/schemas/telemetry.schema.json','docs/BRS.md','docs/SRS.md','catalog/PETROMIND360_CATALOG.md']:
        assert (ROOT / path).is_file(), path
