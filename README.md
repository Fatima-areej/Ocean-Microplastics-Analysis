# Ocean microplastics: Section 2 cleaning

The main deliverable is `Ocean_Microplastics_Cleaning.ipynb`. It performs only data preparation and cleaning. Both notebooks contain the same readable cleaning code, start from raw data and save current tables plus one master CSV. No new figures or reduction outputs are generated.

## Install and run

Tested with Python 3.14.6. From this project directory:

```powershell
python -m pip install -r requirements.txt
python -m notebook Ocean_Microplastics_Cleaning_Simple.ipynb
```

The first notebook cell executes `%pip install -q --disable-pip-version-check -r requirements.txt` in the active kernel's Python environment. Choose **Restart Kernel and Run All Cells**, then save. If installation upgrades an already imported package, restart and Run All again. Run from the project root. Output folders are created automatically. Versions are recorded in documentation/environment_versions.json.

## Input and outputs

The folder originally contained `data/original_dataset.csv`. A byte-identical copy named `data/original_data.csv` provides the requested input path. Both files are preserved. The notebook reads `data/original_data.csv` and asserts its SHA256 remains unchanged.

- `data/ocean_microplastics_cleaned.csv`: the single master cleaned dataset, exported without an index.
- `documentation/cleaning_report.md`: actual executed counts, decisions, code snippets, and limitations.
- `documentation/`: per-column missingness decisions, column decisions, dictionary, validation results, environment versions, evaluation summaries, and reproducibility evidence.
- `audit/`: cell changes, original export attributes, duplicates, geographic donors/conflicts/fills/evaluation, invalid corrections, outlier groups, and a review queue. These are provenance/review tables, not alternative master datasets.
- `evidence/before_after_tables/`: compact executed tables as CSV/PNG.
- `evidence/figures/`: geographic unresolved counts, fills by method, numeric missingness, and outlier review distributions.
- `reference_data/`: reference sources, a public-domain Natural Earth v5.1.1 country archive, and the vocabulary/geometry review table. The cached archive permits offline notebook reruns; keep it with the project. No new download is needed by the notebook.

## Interpretation

**Unkown is the project marker for Unknown (using the requested spelling)**, not United Kingdom. Pre-existing Unkown labels were checked; none occurred. Recorded `United Kingdom` labels remain unchanged. Replacing a geographic blank with Unkown does not recover a location. Every summary counts Unkown as unresolved. Explicit `Not Applicable` remains separate.

Blank numeric/metadata cells mean missing. Numeric status columns distinguish `observed`, `unknown`, `structural_not_applicable`, `invalid_cleared`, and `imputed`. Physical inapplicability is assigned only for documented setting/method combinations. Geographic status columns distinguish recorded labels, exact fills, reference fills, candidates, ambiguous cases, Unknown and inapplicability. Candidate/ambiguous values remain Unkown in the master.

Read `sample_id` and `ncei_accession_number` with `dtype='string'` to preserve leading zeros. Water/beach concentrations, sediment dry-weight concentrations and standardized nurdle amounts stay separate. Unit labels are standardized without rescaling. Concentrations are never filled with zero or estimated pollution values.

Quality columns include `invalid_value_flag`, `depth_review_flag`, `outlier_review_flag`, `geography_inferred_flag`, `geography_unknown_flag`, `numeric_imputed_flag`, and `source_text_review_flag`. `outlier_assessment` records screening eligibility. Flags mean review, not deletion. Original invalid values are audited; zero-minute durations are cleared while reported nurdle amounts remain.

Geographic filling uses exact unrounded decimal coordinate pairs, original-label donors, setting and known-parent compatibility, and a fixed-seed held-out evaluation gate. Conflicting or insufficiently validated candidates remain unresolved. Modern land boundaries are independently evaluated as review evidence only; offshore country and historical jurisdiction cannot be established from them. No nearest-location copying or EEZ inference is performed.

The prior, independently checked numeric-imputation evaluation is retained unchanged because all observed numeric/protocol inputs are unchanged. It compared study/protocol median and mean, exact-location median and a setting/method median baseline. Fixed-seed value and whole-location holdouts are excluded before computing statistics. MAE, median absolute error, coverage, donor counts and spread are exported in documentation/imputation_evaluation.csv and supporting tables. Those candidate application rules required sufficient support, narrow spread and acceptable held-out error; the current notebooks apply no imputation. Unkown never defines a physical location group.

**No numeric estimate passes the application rules in this dataset.** Missing mesh/depth protocols have no within-study donors. Zero-duration records have no valid exact-location effort donors and study-level duration estimates have excessive spread/error. The recommended 10-minute Nurdle Patrol protocol does not prove actual elapsed time. audit/imputation_log.csv therefore has headers and zero applied-estimate rows. Candidate estimates remain review evidence, numeric_imputed_flag stays false and unsupported gaps stay missing. This is an evaluated rejection.

The detailed report retains the original 1-11 workflow narrative, with current results amended. The streamlined notebooks use descriptive headings and reuse verified decision/evaluation tables. Remaining limits include incomplete geography, uncertain clock semantics, sparse effort, unverified nurdle calculations, uncertain source text and small/constant outlier groups. Scientific references and classification fields remain. No PCA, project predictive modeling, presentations or downstream explanatory visualization is performed.

## Verified classification fixes and current analysis safeguards

Original BODC data for Botterell et al. 2025 verify the zero concentrations at Jekyll Island and Joao Barrosa: exact site/date/country matches each contain ten zero-count subsamples with positive sand volumes. The two records remain retained; their erroneous classes/ranges become **Very Low / 0-100**. NOAA's strict top thresholds support **High** for the six questioned exact upper-bound records. Numeric values remain unchanged. See audit/source_verification_results.csv, source_verification_matches.csv and classification_corrections.csv. The cached authoritative data and definitions are documented in reference_data/source_verification/verification_sources.md.

Other shared interior endpoints remain unresolved. `classification_review_flag` and `classification_status` identify them; `class_summary_eligible` is false, and `class_for_analysis` / `class_range_for_analysis` are missing. Use the safe analysis columns and eligibility filter for class summaries. A review flag does not resolve ambiguity. `classification_corrected_flag` separately identifies supported corrections.

`numeric_summary_eligible`, `named_beach_summary_eligible` and `effort_summary_eligible` have separate meanings. The two numeric-only beach labels are never eligible for named-beach summaries. The six invalid collection durations remain missing and ineligible for effort summaries. Keep water, beach, sediment and Nurdle Patrol systems separate even when unit strings match. Within each setting require study, method and mesh/depth protocol context. diagnostic subset/eligibility counts are in documentation/analysis_subset_counts.csv and analysis_eligibility_counts.csv; no reduced datasets are produced.

## Typed CSV loading

CSV does not store nullable types or timestamps. Use the explicit schema loader:

```python
from pathlib import Path
from scripts.cleaned_data import load_cleaned_csv, analysis_rows

data = load_cleaned_csv(
    Path('data/ocean_microplastics_cleaned.csv'),
    Path('documentation/csv_schema.json'),
)
```

The loader preserves string identifiers, parses the full timestamp without a timezone, restores nullable Int64/Float64 and boolean types, and rejects invalid boolean tokens, unexpected columns, incomplete keys and setting/unit mismatches. The notebook validates all values after this reload.

`analysis_rows` is a guarded filter, not an aggregation or sampling method. It requires one setting, its unit, method, accession, reference, a purpose (`numeric`, `class`, `named_beach`, or `effort`), and explicit `protocol` values for mesh_size_mm, water_sample_depth_m and sediment_sample_depth_m (None selects unreported/inapplicable values). Missing protocol data still limit comparability; filtering does not create evidence. Pooled global PCA is unjustified. Later PCA needs a coherent subset, meaningful nonconstant features, a missing-data plan, transformations and scaling.

## Historical versus current evidence

Folders named historical_pre_verification contain immutable pre-fix provenance, reports, notebook outputs and figures. Their older readiness failures/counts are historical. Affected root CSV decisions, review tables and the master/visualization/support exports are regenerated. Existing PNGs are legacy evidence from the earlier workflow and are not current eligibility summaries. Unchanged geographic and rejected-imputation evaluations retain their valid original provenance. audit/excluded_records.csv records any authorized exclusions; it is empty when authoritative evidence supports retention. The current independent readiness verdict is in documentation/cleaning_readiness_audit.md.

To reproduce both clean-kernel executions and then the independent audit, run these from the project root:

```powershell
python -m scripts.execute_cleaning
python -m scripts.audit_readiness
```

The execution runner saves all notebook outputs and compares CSV hashes across two fresh kernels. The audit reads original/current/reference files, independently checks source matches, class membership, eligibility, cell changes, numeric preservation, donors, schema and outlier fences, and updates only the readiness report. It also verifies continuity of the unchanged imputation evidence against the historical independently audited artifacts. No reduction is run by either command.


## Current source review

The master has 29,075 rows and 75 columns; visualization_data.csv retains its agreed 34 columns and visualization_support.csv has 42 columns. The support file keeps sample_date, subregion, the original source class/range, and detailed review flags. Both exports join one-to-one on sample_id. Four date/time fields exactly reconstruct sample_date.

Publisher-deposited Crossref author records verify damaged hyphens in 59 long references (audit/reviewed_text_corrections.csv). Original strings are retained in the cell audit. All 39 sampling methods remain distinct; no unverified alias was merged. Numeric-only beaches and 21 ambiguous country labels remain unchanged: 23 source-text cases in total.

The 712 shared-endpoint assignments remain unresolved. Additionally, 487 Beach records across eight studies have area/dry-mass source units versus a portal volume label, without a verified conversion. Source values are retained; measurement_unit_review_flag is true and numeric_summary_eligible/class_summary_eligible are false. This is unresolved conversion evidence, not a finding that the numbers are incorrect. Use the 28,588 numeric-eligible or 27,876 class-eligible records only within coherent setting/study/protocol subsets. Never pool water and Beach because their unit strings match.

NCEI metadata supplies periods for 95 of 96 accessions. There are 147 outside-period timestamps and seven records with unavailable period metadata: date_review_flag is true for 154 records. All timestamps remain unchanged; metadata may be stale. The input extraction date is undocumented, so no extraction cutoff was invented. Join support and review these cases before date-dependent analysis. possible_replicate_flag identifies 1,421 retained rows with repeated scientific attributes, not proven duplicate observations. numerical_source_review_flag identifies protocol/value candidates; a flag is not proof of invalidity.

Use load_cleaned_csv(path, schema_path, allow_subset=True) for either visualization export; the full master uses the default strict schema. The loader validates nullable types and flags and blocks summary eligibility for unverified unit conversions. Normal reruns use cached source evidence offline. scripts/review_cleaning_sources.py optionally refreshes NCEI/Crossref evidence over the network; refreshes need review before adopting changed source periods. No numerical imputation, new record removal, winsorization or reduction was performed.


## Exploratory analysis

The [EDA notebook](Ocean_Microplastics_EDA.ipynb) preserves the original six sections and adds Sections 7?19. Install the supplemental [EDA requirements](requirements-eda.txt) and start the kernel from the project root. The [extension report](documentation/eda_extension_report.md) documents inputs, methods and checks. The [findings](documentation/global_pollution_findings.md) link to reproducible tables and charts.

- [Global coverage and measurements explorer](figures/eda_extension/s10_global_ocean_explorer.html)
- [Basin time series explorer](figures/eda_extension/s13_ocean_time_explorer.html)

## Final analysis, report and presentation

Run the existing cleaning and reduction notebooks only when reproducing their approved pipelines. The final communication stage reads their saved outputs. The recommended sequence is cleaning, reduction/transformation, EDA, final explanatory analysis, then ethics review.

Install requirements.txt, requirements-eda.txt and requirements-final.txt in the active Python environment. The PDF builder uses the installed Google Chrome executable. Run from the repository root.

~~~powershell
python -m scripts.build_final_deliverables
python -m scripts.validate_final_project
~~~

The final explanatory notebook is Ocean_Microplastics_Explanatory.ipynb. The original explanatory draft remains historical evidence. The current ethics supplement is documentation/final_ethics_and_design.md, with an executed current-review section appended to Ocean_Microplastics_Ethics.ipynb. Historical ethics cells retain their original results.

Open reports/final/Microplastics_Integrated_Report.pdf or its editable HTML source. The local presentation is presentations/Microplastics_Final_Presentation.html, with a PDF fallback and separate speaker notes, timing and viva preparation. Arrow keys navigate after selecting Slide mode. Planned team roles require actual team agreement.

Final figures and offline explorers live in figures/explanatory_final/. Supporting sensitivity estimates are in data/post_reduction/. The unified findings register, recommendation matrix, visualization design table, accessibility audit, validation results and rubric matrix are in documentation/.
