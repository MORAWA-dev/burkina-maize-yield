# Rainfed maize yield hindcasts in Burkina Faso

Can satellite vegetation information improve province-level maize yield estimates beyond climate and historical baselines? This retrospective experiment uses 2015–2023 rainfed main-season HarvestStat Africa records, with spatial, temporal and joint holdouts.

![Held-out 2022 maps](figures/05_yield_maps.png)

## Results

Of 404 province-year records, 387 have valid labels. The six June–November months yield 2,430 province-month feature records across 45 provinces. November eligibility retains 169 training, 34 validation, 50 spatial, 91 temporal and 23 joint observations.

| November model | Validation RMSE | Spatial RMSE | Temporal RMSE | Joint RMSE |
|---|---:|---:|---:|---:|
| Global mean | 0.406 | 0.708 | 0.463 | 0.624 |
| Province mean | 0.336 | 0.708 | 0.413 | 0.624 |
| Climate-only RF | 0.265 | 0.457 | 0.421 | 0.304 |
| Vegetation-only RF | 0.360 | 0.525 | 0.430 | 0.353 |
| Fusion RF | 0.270 | 0.461 | 0.415 | 0.311 |

RMSE in tonnes/ha. The original November fusion RF beats the global baseline but does not reliably resolve spatial variation: spatial and joint R² are −0.079 and −0.203. A post-hoc same-support ablation finds climate alone competitive; vegetation adds only 2.8% temporal MSE skill and worsens the other partitions. The province mean slightly beats fusion on temporal RMSE. These results do not establish operational forecasting skill or causal effects.

## Reproduce

1. Copy the repository into Google Drive as `MyDrive/Burkina_Maize_Yield` and open notebooks in Colab. Run 01, then use the included `results/monthly_features.csv` or rerun 02 after entering your Earth Engine project. Run 03–06 in order. All preprocessing and model fitting use training data only; validation selects models at each cutoff. The ablation is post-hoc, not a second independent test.
2. `python verify.py` runs synthetic integration checks and compiles notebooks; dependencies: numpy, pandas, scikit-learn, geopandas, matplotlib, shap, joblib, earthengine-api. This does not independently reproduce Earth Engine acquisition.
3. Open `qgis/Burkina_Maize_Yield.qgz` in QGIS with its adjacent GeoPackage. `build_layout.py` regenerates the print layout with PyQGIS.

The published rainfall extraction explicitly names the single-band reducer output; the original run produced null rainfall and was repaired before modeling. The pre-repair audit is retained separately; the final audit was recomputed from the actual repaired CSV. Missing optical values remain missing until the training-only imputation step.

## Data and attribution

- [HarvestStat Africa v1.2](https://github.com/HarvestStat/HarvestStat-Africa/tree/v1.2/public) ([paper](https://doi.org/10.1038/s41597-025-05001-z)): reference records and matched historical FNID boundaries. `prepare_reference.py` documents how the included subsets were extracted from upstream CSV and GeoPackage.
- [MOD13A3](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13A3), [MCD12Q1](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD12Q1): monthly vegetation indices with quality flags and static 2010 crop proxy, not a maize-specific mask.
- [CHIRPS](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY), [ERA5-Land](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR): monthly rainfall, temperature and evaporation at native scales.

The original data retain their respective upstream terms. The project is an independent learning and research portfolio exercise by Ibrahim Kabore, November 2026.

Read the [research blog draft](BLOG_DRAFT.md) for methods, findings and limitations.
