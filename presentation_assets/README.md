# Marine Microplastics presentation assets

Run python presentation_assets/generate_visualizations.py from the repository root. Saved inputs remain read-only. Only calculations required to verify displayed statistics are reproduced.

Install pip install -r presentation_assets/requirements.txt. Chrome is required for real browser screenshots. Cached references and photos support offline reruns.

Scientific figures use PNG 300 DPI and SVG with text preserved. Photo and screenshot SVGs contain raster evidence. All originals remain unchanged.

The collection provides alternatives for a presentation capped at 15 slides. It does not require a separate slide for every asset. No presentation was created.

## Figures

- **01_global_sampling_coverage**. Coverage spans four settings. All source records shown. Natural Earth 110m land. Accessions are study proxies. Source data/original_data.csv; data/ocean_microplastics_cleaned.csv; presentation_assets/reference/ne_110m_land.zip.

- **02_setting_distribution**. Water and Nurdle dominate. Original population includes all 893 scientific Beach records. Source data/original_data.csv.

- **03_ocean_sampling_imbalance**. Southern Ocean has only 27 records. Accessions may contribute to more than one ocean. Source data/analytical_ocean_water.csv; data/eda_extension/ocean_profiles.csv.

- **04_original_missingness**. Missingness has field-specific meanings. Missingness includes structurally inapplicable fields. Source data/original_data.csv; documentation/missing_value_decisions.csv.

- **05_cleaning_before_after**. Verified changes preserve measurement meaning. Examples: duration 0259486-0002825; class 0308031-0000061; ocean 0259486-0005185. Source data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/category_changes.csv; audit/invalid_value_corrections.csv; audit/classification_corrections.csv; audit/geographic_fill_log.csv.

- **06_structural_missingness**. Structural gaps differ from unknowns. Unreported volunteers and durations outside Nurdle Patrol remain unknown, not automatically structural. Source data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb.

- **07_outlier_detection**. An outlier is not necessarily an error. Fence uses log1p Q3 + 1.5 IQR. Groups require n≥20 and positive IQR. Source data/ocean_microplastics_cleaned.csv; data/analytical_ocean_water.csv; audit/outlier_group_report.csv.

- **08_reduction_workflow**. Sample-level and aggregated outputs coexist. Aggregation never replaces the analytical sample-level master. Source documentation/reduction_column_decisions.csv; data/ocean_microplastics_analytical.csv; data/analytical_study_monthly_summary.csv; Ocean_Microplastics_Reduction_Transformation.ipynb.

- **09_raw_vs_log_distribution**. Log1p reduces extreme skew. Both panels include the full range; no zeros or extreme values are truncated. Source data/analytical_ocean_water.csv.

- **10_pca_variance**. Three components compress eight standardized inputs. PCA describes archive structure; it is not a validated pollution score. Source documentation/ocean_water_pca_variance.csv.

- **11_mesh_size_illustration**. Smaller openings retain more small particles. Schematic only. It assigns no fixed mesh size to Manta or Neuston nets. Source Conceptual diagram based on sampling_method and mesh_size_mm, data/ocean_microplastics_cleaned.csv.

- **12_ocean_ranking_reversal**. Basin ordering reverses within comparable support. Controls include method, mesh, period, depth, latitude and coast. k = accessions. Source data/eda_extension/cross_ocean_common_support.csv; data/analytical_ocean_water.csv; data/eda_extension/coast_distance_features.csv.

- **12b_net_comparison**. Pooled and overlapping comparisons differ. Median year within 1; broad five-degree cells leave residual confounding. Source data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 50.

- **13a_apparent_historical_trend**. The pooled archive series rises sharply. Date-review rows excluded. Periods need n≥50; zeros retained. k = accessions. Source data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cells 57-59.

- **13b_sampling_method_change**. Neuston gives way to Manta and other methods. 2020–2024: 3.9% Neuston, 78.5% Manta, 17.6% other. Source data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 62.

- **13c_method_specific_trends**. Instrument-restricted curves differ from the pooled rise. At least 50 observations per method/period. Missing support creates gaps. Source data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 65.

- **14a_nurdle_extreme_contribution**. A few records dominate the standardized sum. The 0.58% segment is drawn to scale. Source data/analytical_nurdle_patrol.csv.

- **14b_galveston_nurdle_case_study**. Separate named sites warrant repeat investigation. No facility or pollution-source attribution. Coastline: Natural Earth 10m. Source data/analytical_nurdle_patrol.csv; reference_data/eda_extension/ne_10m_coastline.zip; Ocean_Microplastics_EDA.ipynb physical cell 91.

- **14c_industrial_pellet_pathway**. Handling and transport can lead to accidental releases. Potential pathway only. No specific facility is established as a source. Source https://www.waterboards.ca.gov/sanfranciscobay/water_issues/programs/stormwater/Industrial/Nurdle.html; https://www.itopf.org/knowledge-resources/documents-guides/plastic-pellets/.

- **15_hurricane_before_after**. All six windows have higher post-storm medians. Volunteers, sites and seasons differ. Beryl has n=9 per side. Causation unestablished. Source data/analytical_nurdle_patrol.csv; Ocean_Microplastics_EDA.ipynb physical cell 94.

- **11b_neuston_net_photo**. Neuston tow net Photo: Allen Shimada, NOAA/NMFS/OST / NOAA Photo Library. CC BY 2.0. Source preview; full credits in photo_attribution.csv. Source https://commons.wikimedia.org/wiki/File:Fis00999_(27889417360).jpg.

- **16a_global_explorer**. Filters show coverage and estimates. SVG embeds a real screenshot raster, not editable dashboard data. Source figures\explanatory_final\s10_global_ocean_explorer.html.

- **16b_temporal_explorer**. Filters show coverage and estimates. SVG embeds a real screenshot raster, not editable dashboard data. Source figures\explanatory_final\s13_ocean_time_explorer.html.

- **17_accessibility_comparison**. Labels, values and hatching supplement colour. Simulation cannot replace audience or assistive-technology testing. Source presentation_assets/12_ocean_ranking_reversal.png; Ocean_Microplastics_Ethics.ipynb.

## Discrepancies and scope

13A: the saved 93-fold baseline is the median of five pre-2010 period medians, 0.0027. It is not one designated baseline period. The 1990–1994 median also equals 0.0027.

15: the original EDA pools Texas AND Louisiana for every storm. These figures preserve its exact timestamp comparisons, including the strict after-landfall window.

11a_manta_net_photo: licensed photograph identified, but download unavailable (OSError). Source and license: https://commons.wikimedia.org/wiki/File:Mise_en_%C5%93uvre_d%27un_filet_Manta_(Ifremer_00721-83313_-_36583).jpg, https://creativecommons.org/licenses/by/4.0/.

11b_neuston_net_photo: licensed source preview available at 1024 x 768; full-resolution original download blocked. PNG/SVG exports cannot add photograph detail.

## Reference data

Natural Earth land https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/ . Download https://naciscdn.org/naturalearth/110m/physical/ne_110m_land.zip . Public domain https://www.naturalearthdata.com/about/terms-of-use/ . WGS84 coordinates transformed to Robinson for the global map. Local coastline uses the project's cached Natural Earth 10m archive.

Pellet pathway sources https://www.waterboards.ca.gov/sanfranciscobay/water_issues/programs/stormwater/Industrial/Nurdle.html and https://www.itopf.org/knowledge-resources/documents-guides/plastic-pellets/ . These establish potential pathways, not the source of specific project observations.

Photograph author, source URL, download URL, license and modifications appear in photo_attribution.csv. Retain credits when reusing. Unmodified retrieved JPEG bytes are in photos/. The Neuston image is a 1024 x 768 source preview, not the blocked full-resolution original. reference/photo_source_catalog.csv also records the licensed Manta candidate that could not be downloaded.

## Interpretation

06 uses actual *_status rules. Unknown volunteers and durations outside Nurdle Patrol are not automatically structural.

07 is a within-study/method/unit/setting rule, not a single global threshold.

09 includes all zero and extreme measurements. The heavy raw concentration mass near zero is intentional.

10 dashed line at 12.5% is equivalent to eigenvalue one for eight standardized features.

12B uses positive-only log medians, explicitly excluding zero for this estimator.

13A baseline is the median of supported pre-2010 period medians. 13C uses a zero-preserving symmetric log axis. Unsupported periods remain gaps.

14A concerns standardized reported sums. 14B keeps named/two-decimal-coordinate groups separate.

15 preserves exact original timestamp-window selection across both states.

17 simulations are illustrative. Formal accessibility and human usability are unverified.
