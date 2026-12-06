# Dataset acquisition scripts

- `python data/scripts/download_worldbank_iran.py`: fetches selected Iran indicators from the World Bank API and writes a CSV plus a provenance manifest.
- Network access is required at runtime.
- The script records partial failures rather than silently treating missing indicators as zero.
- Review World Bank terms before redistribution or commercial use.
- Other datasets with controlled access (SWaT/WADI, Paderborn registration) are not bypassed by these scripts.
