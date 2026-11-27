# Does satellite vegetation information improve maize yield hindcasts in Burkina Faso?

Ibrahim Kabore | November 2026

Satellite imagery is often used to estimate crop yields. I wanted to test a narrower question: does adding vegetation indices to climate variables produce useful predictions in different years and unfamiliar provinces? The answer from this experiment is mixed.

## Reference data and an honest evaluation design

I restricted HarvestStat Africa v1.2 to rainfed main-season maize in 2015–2023 because the reporting category changes in 2015. Of 404 records in 45 provinces, 387 passed label checks. I used the matching historical boundaries and did not include target-year production or harvested area as predictors. Nine western provinces were withheld across the study period; 2015–2019 nonwestern observations trained models, 2020 nonwestern observations selected models, and 2021–2023 nonwestern and western observations tested temporal and combined geographic-temporal transfer respectively. Western 2015–2020 records tested geographic transfer.

![Reference yield and spatial holdout](figures/01_reference_and_split.png)

## Satellite and climate inputs

I aggregated monthly MODIS NDVI and EVI over a fixed 2010 cropland proxy, retaining quality-screened observations. CHIRPS rainfall and ERA5-Land temperature and evaporation represent province-level climate, not maize-specific conditions. The June–November extraction produced 2,430 rows; all rainfall, temperature and evaporation values were available after correcting a single-band Earth Engine reducer naming issue. Optical gaps were substantial during the rainy season. A minimum 50% optical support per month and at least half of the available months were required for eligibility. Imputation and scaling were fitted only on training data.

![Optical support](figures/02_feature_support.png)

## What the models learned

I compared historical means, Ridge, random forest and histogram gradient boosting at July, September and November cutoffs. Validation selected RF, HGB and RF respectively. Among common observations scored at all cutoffs, joint RMSE improved from 0.359 in July to 0.311 t/ha in November. Later features are not automatically operational forecasts: actual data availability and harvest timing were not separately verified.

![Held-out RMSE](figures/03_heldout_rmse.png)

November RF achieved 0.461 spatial, 0.415 temporal and 0.311 joint RMSE on its eligible samples. Spatial and joint R² were negative despite beating global means: predictions clustered around 1.7 t/ha in western provinces. The model weakly resolves differences among unfamiliar provinces. The 2022 map includes 43 provinces with paired observations, not predictions for every farm.

![Held-out scatter](figures/04_selected_scatter.png)

![2022 held-out maps](figures/05_yield_maps.png)

September, August and July temperatures dominated mean absolute SHAP values. This identifies model reliance, not a causal temperature effect. A validation-derived absolute residual radius of 0.432 t/ha achieved empirical coverage of 88.2% in validation, 68.0% spatial, 84.6% temporal and 87.0% joint. The interval is descriptive, with no guarantee under distribution shift.

![SHAP feature importance](figures/04_shap.png)

## Does vegetation add value?

A post-hoc fixed-model ablation compared temperature-only, climate-only, vegetation-only and fusion on the same November support. Climate-only achieved 0.457 spatial and 0.304 joint RMSE, slightly better than fusion. Fusion offered only 2.8% temporal squared-error improvement over climate and slightly worse performance elsewhere. Within-year spatial R² was negative for both fusion and climate on geographically unseen provinces. Centering by the observed year mean is a diagnostic, not an achievable prediction baseline at deployment.

![Feature ablation](figures/06_ablation.png)

![Within-year spatial skill](figures/06_within_year_skill.png)

The results suggest that broad climate gradients account for much of the apparent predictive signal, but that interpretation needs independent confirmation. Missing optical support and province-level mixed crops may limit vegetation utility. A stronger follow-up would use independent years and regions, crop-specific masks, phenological features and explicitly available observation dates. With only five training years and a single western holdout, the present results do not support deployment or causal attribution. A negative result about geographic transfer is useful evidence when deciding what a model can actually be trusted to estimate.
