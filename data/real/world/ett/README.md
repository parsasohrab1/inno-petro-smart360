# ETT real-world transformer dataset

- **Dataset:** ETTh1 (ETT-small)
- **Status:** Downloaded and stored unchanged in this repository at `ETTh1.csv`.
- **Source:** https://github.com/zhouhaoyi/ETDataset
- **Raw file:** https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/ETTh1.csv
- **License:** Creative Commons Attribution-NoDerivatives 4.0 International (CC BY-ND 4.0); the CSV is redistributed byte-for-byte unchanged. Review the upstream license before any downstream redistribution or commercial use.
- **Coverage:** Hourly observations from 2016-07 through 2018-07; two electricity transformer stations; six load-related variables and oil temperature (OT).
- **Use in PetroMind 360:** Transfer-learning/benchmark evidence for PetroMonitor time-series forecasting and PetroOptimize energy forecasting methods. This is **not** petrochemical-plant data and must not be used to claim a model is site-calibrated.
- **Data quality:** Preserve the original timestamp and columns. Do not mix with synthetic samples. Use chronological splits only.
- **Attribution:** Zhou et al., “Informer: Beyond Efficient Time Series Forecasting,” AAAI 2021. https://arxiv.org/abs/2012.07436
