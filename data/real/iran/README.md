# Iran public data sources

## Acquired dataset

The repository now contains `worldbank_indicators.csv` and `worldbank_manifest.json`:
- 162 observed national indicator rows downloaded on 2026-12-06.
- Country: Iran (IRN).
- Indicators: annual freshwater withdrawals (billion m³), level of water stress (%), and industry value added (% GDP).
- Water indicator source: FAO AQUASTAT via World Bank WDI; the World Bank indicator pages identify CC BY 4.0 for these water series.
- API: https://api.worldbank.org/v2/country/IRN/indicator/
- API documentation: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api

**Important quality caveat:** in the downloaded API response, both water series repeat exactly the same value for every year from 2004 through 2022 (19 rows each). This is not 19 independent annual measurements. The row counts, distinct values and repetition spans are recorded in `quality_report.json`. Do not train annual time-series models on these water series without verifying the upstream methodology. Industry value added has a different source/methodology and must retain its indicator-specific metadata.

These are real national statistical observations, **not** process historian tags or plant-level measurements. They are appropriate for macro-context and PetroDecision/PetroMarket context; water indicators can contextualize PetroWater but cannot calibrate plant-level water balance or treatment models.

## Re-acquisition

Run `python data/scripts/download_worldbank_iran.py`, or trigger the GitHub Actions workflow **Acquire Iran public indicators**. The workflow refreshes the CSV and manifest and commits changes to `main`.

## Additional Iran-specific sources (manual/API access and licensing review required)

| Source | Relevant information | Integration status |
|---|---|---|
| Iran Data Portal (Syracuse) | Downloadable government-source spreadsheets; includes energy and environment | Catalogued; per-file provenance and reuse terms must be checked |
| Iran Open Data | Energy, markets, trade, environment and sector datasets | Catalogued; bulk access/download may require subscription |
| IEA World Energy Balances | Iran energy balances, historical series; documentation notes direct Ministry of Energy communication for 1999–2023 | Catalogued; licensed database; not mirrored |
| Iran Ministry of Energy / Tavanir | Electricity generation, consumption and sector statistics | Requires official source/API/file and permission verification |
| Iran Water Resources Management Company | Basin, reservoir, groundwater and water-resource statistics | Requires official source/API/file and permission verification |
| Iran Meteorological Organization | Weather observations useful for energy/water normalization | Requires official data access and license verification |

## Industrial data still required from participating sites

For PetroWater, PetroQuality, PetroTwin, PetroOptimize and PetroMonitor, a pilot requires site-authorized, de-identified historian tags, laboratory results, equipment condition data, production context and maintenance/work-order history. Do not scrape, infer or fabricate these values. Use an approved OT/DMZ export and keep confidential data outside public Git.
