# Iran public data sources

This directory is reserved for **observed Iranian public statistics**, separate from industrial telemetry and synthetic demo data.

## Implemented acquisition route

- World Bank Open Data API, country code `IRN`: public national indicators such as electricity production, electricity access, industry value added, CO2 emissions and freshwater withdrawals.
- Run: `python data/scripts/download_worldbank_iran.py`
- Output: `data/real/iran/worldbank_indicators.csv`
- API documentation: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation
- Country page: https://data.worldbank.org/country/iran-islamic-rep

These are real national statistical observations, **not** process historian tags or plant-level measurements. They are appropriate for macro-context, benchmarking and PetroDecision/PetroMarket context only.

## Additional Iran-specific sources (manual/API access and licensing review required)

| Source | Relevant information | Integration status |
|---|---|---|
| Iran Data Portal (Syracuse) | Downloadable government-source spreadsheets; includes energy and environment | Catalogued; per-file provenance and reuse terms must be checked |
| Iran Open Data | Energy, markets, trade, environment and sector datasets | Catalogued; bulk access/download may require subscription |
| IEA World Energy Balances | Iran energy balances, historical series; documentation notes direct Ministry of Energy communication for 1999–2023 | Catalogued; database licensing/access restrictions apply |
| Iran Ministry of Energy / Tavanir | Electricity generation, consumption and sector statistics | Requires official source/API/file and permission verification |
| Iran Water Resources Management Company | Basin, reservoir, groundwater and water-resource statistics | Requires official source/API/file and permission verification |
| Iran Meteorological Organization | Weather observations useful for energy/water normalization | Requires official data access and license verification |

## Industrial data still required from participating sites

For PetroWater, PetroQuality, PetroTwin, PetroOptimize and PetroMonitor, a pilot requires site-authorized, de-identified historian tags, laboratory results, equipment condition data, production context and maintenance/work-order history. Do not scrape, infer or fabricate these values. Use an approved OT/DMZ export and keep confidential data outside public Git.
