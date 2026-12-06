# Iranian petrochemical complex effluent dataset (published summary)

- **Source article:** Dehghani et al. (2018), *Data on investigating the quantitative and qualitative status of effluent in a petrochemical complex in Iran*, Data in Brief 20, 1191–1200.
- **DOI:** https://doi.org/10.1016/j.dib.2018.08.174
- **Open full text:** https://pmc.ncbi.nlm.nih.gov/articles/PMC6139488/
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0), as stated by the article.
- **Source location:** Iran; the complex name is intentionally undisclosed in the publication.
- **Collection design:** five effluent channels; 15 consecutive days; two 12-hour shifts; hourly sampling; article reports 150 samples and 28 measured physical/chemical parameters.
- **What is stored here:** Table 3 values transcribed from the published article: per-channel and output-channel summary values for 28 parameters, plus the published comparison standards. This is a measured, published summary, not the underlying row-level 150-sample laboratory dataset.
- **Use:** PetroWater AI data schema validation, baseline threshold comparison, exploratory analysis and demonstration of Iranian petrochemical wastewater parameter ranges.
- **Not suitable for:** supervised model training, time-series forecasting, anomaly classifier fitting, or claims of plant-specific generalization. There are only five channel summaries plus an output summary per parameter, no sample-level timestamps, and no site identity.
- **Important:** Preserve empty values as missing; do not convert them to zero. Standards are reproduced as reported in the 2018 article and are not a substitute for checking currently applicable environmental regulations.
- **Citation:** Dehghani MH, Bahram Abadi M, Alimohammadi M, Heidarinejad Z. Data in Brief. 2018;20:1191–1200. DOI above.
