# Member 2: Data Reduction & Transformation Report

**Scope:** `data/ocean_microplastics_cleaned.csv` (`29,075 × 75`) → Analytical Dataset(s)  
**Pipeline Module:** `scripts/reduction_transformation.py`  
**Reproducible Notebook:** `Ocean_Microplastics_Reduction_Transformation.ipynb`  
**Validation Verdict:** **PASS** (20 / 20 deterministic checks passed)

---

## 1. Stage-by-Stage Summary

### Stage 1: Typed Loading & Baseline Profiling
* Loaded `data/ocean_microplastics_cleaned.csv` via `scripts/cleaned_data.py` (`load_cleaned_csv` + `documentation/csv_schema.json`) to preserve string identifiers (`sample_id`, `ncei_accession_number`), nullable numeric/boolean dtypes, and naive `datetime64[ns]` timestamps.
* Baseline shape: `29,075` rows × `75` columns across `4` incompatible measurement settings:
  * `Ocean water` (`pieces/m3`): `16,987`
  * `Nurdle Patrol` (`pieces/10 min`): `10,615`
  * `Beach` (`pieces/m3`): `893`
  * `Ocean sediment` (`pieces/kg dry weight`): `580`

### Stage 2: Attribute / Feature Reduction (Schema Pruning)
* Classified all `75` cleaned columns in `documentation/reduction_column_decisions.csv`.
* Dropped `44` provenance, bibliographic, unmasked/unsafe classification, and cleaning-audit status columns from the master analytical schema (retaining `31` core columns before engineering).
* Applied setting-specific pruning so each setting table drops structurally all-NA fields from other systems (`Ocean water`: `23` retained, `Nurdle Patrol`: `27` retained, `Ocean sediment`: `24` retained, `Beach`: `26` retained).

### Stage 3: Row Reduction & Coherent Subsetting
* Enforced `numeric_summary_eligible == True`: excluded `487` `Beach` rows with unverified source-to-portal unit conversions (`29,075 → 28,588` retained; documented in `documentation/reduction_row_reconciliation.csv`).
* Separated the `4` measurement systems into dedicated analytical CSVs (`Ocean water` `16,987`, `Nurdle Patrol` `10,615`, `Ocean sediment` `580`, `Beach` `406`; sum = `28,588`).
* Built `data/analytical_study_monthly_summary.csv` (`1,039` rows) aggregating by `(marine_setting, unit, ncei_accession_number, short_reference, sampling_method, sample_year, sample_month)` to mitigate study-clustering bias.

### Stage 4: Data Transformation & Feature Engineering
* **Log transformations (`log1p`):** Applied to skewed non-negative measurements and protocol fields (`microplastics_measurement`, `standardized_nurdle_amount`, `mesh_size_mm`, `water_sample_depth_m`, `sediment_sample_depth_m`), preserving meaningful zeros:
  * `Ocean water` skew: `91.7762 → 4.7911`
  * `Nurdle Patrol` skew: `52.2634 → 0.3508`
  * `Ocean sediment` skew: `19.2938 → -0.0514`
  * `Beach` skew: `14.6809 → -0.2274`
* **Ordinal & domain encodings:** `class_ordinal` (`1=Very Low` .. `5=Very High`, `<NA>` where `class_summary_eligible == False`), `depth_zone` (`surface`, `epipelagic`, `mesopelagic_or_deeper`), `is_zero_measurement`, `ocean_known`, and `country_known` (never treating `Unkown` as resolved).
* **Temporal & effort engineering:** `sample_month_sin`, `sample_month_cos`, `sample_decade`, and `nurdles_per_volunteer_min` / `log1p_nurdles_per_volunteer_min` (strictly masked to `<NA>` for the `6` `effort_summary_eligible == False` Nurdle Patrol records).
* **Within-setting scaling:** Fitted `StandardScaler` (`z_log1p_*`) and `RobustScaler` (`robust_log1p_*`) independently within each setting (`documentation/transformation_scaling_summary.csv`).

### Stage 5: Coherent Dimensionality Reduction (Subset PCA)
* Fitted PCA strictly on the coherent `Ocean water` complete-case subset (`n = 16,934` / `16,987`, excluding `53` rows missing `water_sample_depth_m` via `pca_included`), using `8` standardized, non-constant features (`latitude`, `longitude`, `log1p_mesh_size_mm`, `log1p_water_sample_depth_m`, `sample_year`, `sample_month_sin`, `sample_month_cos`, `log1p_microplastics_measurement`).
* `PC1`–`PC3` (eigenvalues `2.176`, `1.266`, `1.081` > 1.0) explain `56.53%` of total variance (`27.20%`, `15.82%`, `13.52%`), recorded in `documentation/ocean_water_pca_variance.csv` and `documentation/ocean_water_pca_loadings.csv`.

---

## 2. Deliverables Produced

| Artifact | Purpose | Dimensions / Notes |
| --- | --- | --- |
| `data/ocean_microplastics_analytical.csv` | Reduced & transformed master analytical dataset | `28,588 × 46` |
| `data/analytical_ocean_water.csv` | Ocean water analytical subset (with `PC1`–`PC3`) | `16,987 × 40` |
| `data/analytical_nurdle_patrol.csv` | Nurdle Patrol analytical subset (with effort rates) | `10,615 × 39` |
| `data/analytical_ocean_sediment.csv` | Ocean sediment analytical subset | `580 × 36` |
| `data/analytical_beach.csv` | Beach analytical subset (unit-review rows excluded) | `406 × 38` |
| `data/analytical_study_monthly_summary.csv` | Cluster-mitigated study/method/month summary | `1,039 × 16` |
| `documentation/analytical_data_dictionary.csv` | Complete analytical column dictionary | `55` columns |
| `documentation/reduction_validation_results.csv` | Automated post-export validation checks | `20 / 20 PASS` |
| `evidence/figures/ocean_water_pca_scree_loadings.png` | Ocean water PCA scree plot & loadings | `16,934` complete cases |
| `evidence/figures/reduction_skewness_before_after.png` | Raw vs. `log1p` skewness across settings | `4` settings |
