# Marine Microplastics Data Cleaning Technical Report

Prepared 5 December 2026. Editable source generated from current saved evidence.

## Contents

- 1. Project overview
- 2. Initial data-quality assessment
  - 2.1 Confirmed errors, warnings and overlapping flags
- 3. Detailed before-and-after transformations
  - 3.1 Column-name standardization
  - 3.2 Whitespace, hidden characters and missing tokens
  - 3.3 Reviewed category aliases and unit-label standardization
  - 3.4 Identifier strings and numeric type conversion
  - 3.5 Numerical missingness and structural inapplicability
  - 3.6 Invalid zero-minute collection durations
  - 3.7 Supported geographic recovery and Unkown markers
  - 3.8 Evidence-backed damaged author-name repairs
  - 3.9 Source-backed classification corrections
  - 3.10 Original, reviewed and analysis classifications
  - 3.11 Ambiguous class boundaries and class exclusions
  - 3.12 Measurement-unit uncertainty and analysis eligibility
  - 3.13 Dates, convenience components and study-period review
  - 3.14 Duplicate investigation and possible-replicate retention
  - 3.15 Outlier screening and retention
  - 3.16 Archived redundant GIS/export attributes
  - 3.17 Visualization and support column selection
  - 3.18 Eligibility flags and unresolved source labels
- 4. Numerical imputation evaluation
  - 4.1 Why no numerical estimates were applied
- 5. Validation and reproducibility
  - 5.1 Typed CSV reload and export joins
- 6. Remaining limitations and readiness
- Appendix A. Compact grouped data dictionary
  - Scientific variables and sampling context
  - Identifiers
  - Source and temporal/geographic metadata
  - Statuses and quality-review flags
  - Analysis eligibility
- Appendix B. Affected columns and complete export selection
- Appendix C. Evidence index
- Appendix D. Sources and provenance


## 1. Project overview

This report documents implemented cleaning and the existing visualization-column selection. It uses the complete current raw CSV, typed cleaned exports, both saved executed notebooks, reviewed decisions and cached source evidence. Report preparation performs read-only verification only: it does not rerun the cleaning notebooks, insert estimates, revise decisions, or perform data reduction. The preparation date is 5 December 2026.

The records describe marine microplastic observations from NOAA NCEI accession datasets and their cited studies, including volunteer Nurdle Patrol observations. These are heterogeneous archive records, not a designed unbiased global pollution sample. The canonical input is data/original_data.csv; source accession links, references and DOI metadata remain in the master.

Table 1. Files and roles

| Output | Rows | Columns | Purpose |
| --- | --- | --- | --- |
| Original CSV | 29075 | 36 | Read-only source values and export metadata |
| Cleaned master | 29075 | 75 | Complete retained records, statuses, source and safe analysis fields |
| Visualization data | 29075 | 34 | Agreed selected columns, not an aggregated or sampled dataset |
| Visualization support | 29075 | 42 | Omitted fields joined one-to-one by sample_id |

Source: data/original_data.csv; data/ocean_microplastics_cleaned.csv; data/visualization_data.csv; data/visualization_support.csv

Table 2. Distinct measurement systems

| Setting | Rows | Export unit | Measurement field | Numeric eligible |
| --- | --- | --- | --- | --- |
| Beach | 893 | pieces/m3 | microplastics_measurement | 406 |
| Nurdle Patrol | 10615 | pieces/10 min | standardized_nurdle_amount | 10615 |
| Ocean sediment | 580 | pieces/kg dry weight | microplastics_measurement | 580 |
| Ocean water | 16987 | pieces/m3 | microplastics_measurement | 16987 |

Source: data/ocean_microplastics_cleaned.csv

Retaining a row preserves the observation and its provenance; it does not make every field suitable for every analysis. A record can retain a valid number while its classification is unresolved, or retain a source-reported number while its unit conversion remains unverified. Eligibility flags are specific to numeric, class, named-beach or effort summaries. Even eligible water and Beach values cannot be pooled merely because the export uses the same unit label.


## 2. Initial data-quality assessment

The original file has 29,075 rows, 36 columns and 303,344 empty cells (28.98% of source cells). Every column is populated somewhere; none is constant. Empty source cells are initially literal empty strings. Structural meaning is assigned later using the actual setting/method rules, not inferred from missingness alone.

Table 3. Selected field missingness; blank and unknown-marker counts are distinct

| Field | Raw blanks | Raw % | Master blanks | Structural blanks | Unkown cells |
| --- | --- | --- | --- | --- | --- |
| ocean | 1389 | 4.78 | 0 | 0 | 1387 |
| region | 15766 | 54.23 | 0 | 0 | 15766 |
| subregion | 27232 | 93.66 | 0 | 0 | 27232 |
| country | 17391 | 59.81 | 0 | 0 | 17391 |
| state | 18813 | 64.71 | 0 | 0 | 18800 |
| beach_location | 18111 | 62.29 | 0 | 0 | 18111 |
| ocean_bottom_depth_m | 28743 | 98.86 | 28743 | 11508 | - |
| water_sample_depth_m | 12141 | 41.76 | 12141 | 12088 | - |
| sediment_sample_depth_m | 28395 | 97.66 | 28395 | 27620 | - |
| mesh_size_mm | 10662 | 36.67 | 10662 | 10633 | - |
| transect_number | 28777 | 98.98 | 28777 | 0 | - |
| sampling_point_on_beach | 28515 | 98.07 | 28515 | 0 | - |
| volunteers_number | 18460 | 63.49 | 18460 | 0 | - |
| collecting_time_min | 18460 | 63.49 | 18466 | 0 | - |
| standardized_nurdle_amount | 18460 | 63.49 | 18460 | 18460 | - |
| microplastics_measurement | 10615 | 36.51 | 10615 | 10615 | - |

Source: data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/missing_value_decisions.csv

The complementary pollution fields are intentionally sparse: Nurdle Patrol uses standardized_nurdle_amount; other settings use microplastics_measurement. Their blanks are not zero pollution. Collection duration outside Nurdle Patrol is retained as unknown when unreported; the implemented status rules do not universally declare it structurally inapplicable.


### 2.1 Confirmed errors, warnings and overlapping flags

Table 4. Current issue flags count rows independently; do not sum this table

| Flag | Rows | Interpretation |
| --- | --- | --- |
| invalid_value_flag | 6 | Documented correction |
| classification_corrected_flag | 8 | Documented correction |
| classification_boundary_ambiguous_flag | 712 | Review only; retained values |
| measurement_unit_review_flag | 487 | Review only; retained values |
| classification_review_flag | 1199 | Review only; retained values |
| source_text_review_flag | 23 | Review only; retained values |
| date_review_flag | 154 | Review only; retained values |
| possible_replicate_flag | 1421 | Review only; retained values |
| outlier_review_flag | 1717 | Review only; retained values |
| numerical_source_review_flag | 2840 | Review only; retained values |
| depth_review_flag | 0 | Review only; retained values |

Source: data/ocean_microplastics_cleaned.csv

The class boundary and unit-review sets overlap in 0 rows, so their union is 1,199. Other flags overlap: the union of all columns ending _review_flag plus possible_replicate_flag is 6,239 distinct records. This union excludes broad geography_unknown_flag and correction flags. Issue counts are not a count of independent erroneous observations.

Confirmed numeric corrections are restricted to 6 zero durations. The 1,717 statistical outliers are retained, not confirmed errors. The 154 date warnings do not establish incorrect dates. The 23 source-text warnings include numeric-only beach labels and ambiguous country scope; verified author repairs are no longer counted as unresolved damaged text. Source and current sample IDs are complete and unique; 29,075 source sample IDs start with zero.

The numerical_source_review_flag combines conservative protocol-review screens: mesh below 0.01 mm, duration at least 240 minutes, at least 50 volunteers, suspicious water/bottom-depth relationships, and the unit-review set. Tiny meshes can represent filtration pores; long durations and large teams are not automatically invalid. The current depth relationship screen flags zero records. These thresholds identify review candidates, not correction rules.


## 3. Detailed before-and-after transformations

The following 18 operations separate actual corrections, formatting, inference, retained review cases and purpose-specific exclusions. All tables compare current saved raw/master or documented output representations; examples of no numerical change are explicitly labelled retained. Notebook cell positions refer to the current simple notebook, not an old conversation or historical cell numbering.


### 3.1 Column-name standardization

34 of 36 source headings are renamed to snake_case. x and y keep their existing short names before archival. This changes the schema, not scientific observations.

Table 5. Before and after: column-name standardization

| Before: raw heading | After: standardized field |
| --- | --- |
| Unique ID | sample_id |
| Latitude (degree) | latitude |
| Standardized Nurdle  Amount | standardized_nurdle_amount |
| GlobalID | global_id (then archived) |

Source: documentation/header_mapping.csv; data/original_data.csv

![Figure 1. Rendered code/output excerpt: Column-name standardization. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_01_operation_01.png)

Figure 1. Rendered code/output excerpt: Column-name standardization. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The regular expression replaces punctuation/spacing with underscores. An explicit override gives Unique ID the meaningful name sample_id and handles degree headings and GIS IDs.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 1-4

```python
column_names = {name: re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_') for name in raw}
special_names = {'unique_id': 'sample_id', 'latitude_degree': 'latitude',
                 'longitude_degree': 'longitude', 'objectid': 'object_id', 'globalid': 'global_id'}
column_names = {old: special_names.get(new, new) for old, new in column_names.items()}
```

Decision and alternatives. Readable stable names avoid fragile code using punctuation. A generic conversion alone would produce unique_id rather than the reviewed record-key name.

Count calculation. Count original != standardized name for all 36 source headings; examples are original headings, not invented sample-level edits.

Remaining limitations. Name standardization does not validate a field's scientific meaning. Four export fields are archived later, and new derived/status fields are documented separately.

Evidence reference: documentation/header_mapping.csv; data/original_data.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 1-4, saved execution 4.


### 3.2 Whitespace, hidden characters and missing tokens

The hidden-character evidence records two beach labels with nonbreaking spaces, both removed by existing normalization. Source beach labels also contain 12 line-feed records and 1 tab records. Nonblank explicit missing tokens found in the source: 0.

Table 6. Before and after: whitespace, hidden characters and missing tokens

| sample_id | Before: raw repr | After: master repr |
| --- | --- | --- |
| 0259486-0009367 | 'Seaford pier south\xa0' | 'Seaford pier south' |
| 0259486-0009370 | 'Sandringham Beach\xa0' | 'Sandringham Beach' |

Source: data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/hidden_text_review.csv; audit/cell_change_audit.csv

![Figure 2. Rendered code/output excerpt: Whitespace, hidden characters and missing tokens. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_02_operation_02.png)

Figure 2. Rendered code/output excerpt: Whitespace, hidden characters and missing tokens. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Identifier columns are skipped. Other text gets consistent line endings and trimmed edges; category whitespace collapses and recognized tokens become missing. The displayed \xa0 is Python's representation of a source nonbreaking space.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 7-19

```python
missing_tokens = ['', 'na', 'n/a', 'null', 'nan', 'none', 'unknown', 'not recorded', 'unkown']
identifier_columns = ['sample_id', 'ncei_accession_number', 'object_id', 'global_id']
for column in clean:
    if column in identifier_columns:
        continue
    clean[column] = clean[column].str.replace('\r\n', '\n', regex=False).str.replace('\r', '\n', regex=False)
    clean[column] = clean[column].str.strip()
    clean[column] = clean[column].mask(clean[column].str.lower().isin(missing_tokens))
geography = ['ocean', 'region', 'subregion', 'country', 'state', 'beach_location']
categories = geography + ['marine_setting', 'sampling_method', 'unit', 'concentration_class', 'organization']
for column in categories:
    clean[column] = clean[column].str.replace(r'\s+', ' ', regex=True)
    clean[column] = clean[column].mask(clean[column].str.casefold().isin(missing_tokens))
```

Decision and alternatives. Field-specific normalization avoids rewriting valid Unicode, IDs or scientific prose. Not Applicable is not in the missing-token dictionary and remains distinct. No unknown damaged character is guessed.

Count calculation. Use literal character membership on every raw beach label; token count excludes original blanks. Compare same IDs in master.

Remaining limitations. This is formatting, not recovery. The token-handling branch is implemented even where current data contain no nonblank matching tokens. Remaining hidden-character counts are checked against saved evidence.

Evidence reference: data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/hidden_text_review.csv; audit/cell_change_audit.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 7-19, saved execution 4.


### 3.3 Reviewed category aliases and unit-label standardization

The explicit reviewed dictionaries affect 11,465 category/unit cells. These counts exclude missing-marker assignment and unrelated whitespace edits. The table shows selected observed aliases from the complete mappings. All 39 sampling-method labels remain distinct; the method-correction dictionary is empty.

Table 7. Before and after: reviewed category aliases and unit-label standardization

| Example ID | Field | Before | After | Rows |
| --- | --- | --- | --- | --- |
| 0308031-0000004 | country | USA | United States | 29 |
| 0304891-0000001 | country | Columbia | Colombia | 14 |
| 0308031-0000094 | country | Guatamala | Guatemala | 1 |
| 0308031-0000168 | country | Saudia Arabia | Saudi Arabia | 4 |
| 0308031-0000002 | country | Cayman Island | Cayman Islands | 1 |
| 0277996-0000022 | region | Eastern China Sea | East China Sea | 84 |
| 0277532-0000002 | region | Barentsz Sea | Barents Sea | 15 |
| 0277496-0000001 | unit | pieces kg-1 d.w. | pieces/kg dry weight | 580 |
| 0259486-0000105 | unit | pieces/10 mins | pieces/10 min | 10615 |

Source: audit/category_changes.csv; audit/sampling_method_review.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv

![Figure 3. Rendered code/output excerpt: Reviewed category aliases and unit-label standardization. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_03_operation_03.png)

Figure 3. Rendered code/output excerpt: Reviewed category aliases and unit-label standardization. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Explicit dictionaries standardize only reviewed country, region and unit variants. Sampling labels are passed through an explicit empty mapping. No numeric factor is applied by a label replacement.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 20-37

```python
aliases = {
    'country': {'USA': 'United States', 'Columbia': 'Colombia', 'Guatamala': 'Guatemala',
                'Saudia Arabia': 'Saudi Arabia', 'Cayman Island': 'Cayman Islands',
                'USA Virgin Islands': 'US Virgin Islands'},
    'region': {'Eastern China Sea': 'East China Sea', 'Barentsz Sea': 'Barents Sea',
               'The Coastal Waters of Southeast Alaska and British Columbia':
               'Coastal Waters of Southeast Alaska and British Columbia'},
    'unit': {'pieces kg-1 d.w.': 'pieces/kg dry weight', 'pieces/10 mins': 'pieces/10 min'}
}
alias_changes = 0
for column, replacements in aliases.items():
    alias_changes += clean[column].isin(replacements).sum()
    clean[column] = clean[column].replace(replacements)
print('Reviewed alias/unit corrections:', alias_changes)

# no sampling methods are proven aliases of one another
sampling_method_corrections = {}
clean['sampling_method'] = clean.sampling_method.replace(sampling_method_corrections)
```

Decision and alternatives. Known spelling variants and existing vocabulary counterparts are consolidated. Different nets, grabs, pumps, metal tools and mesh protocols are not merged merely because they sound similar. Physical unit conversions are a separate unresolved issue.

Count calculation. Select each original label after edge trimming, count matching source rows, and inspect its corresponding saved master label. Full raw strings remain in the cell audit.

Remaining limitations. Trinidad, Ascension and Svalbard and Jan Mayen Islands are retained for scope review. A standardized unit string is not proof that the underlying study conversion is verified.

Evidence reference: audit/category_changes.csv; audit/sampling_method_review.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 20-37, saved execution 4.


### 3.4 Identifier strings and numeric type conversion

The loader declares {'string': 41, 'datetime64[ns]': 1, 'Float64': 9, 'Int64': 6, 'boolean': 18} across the current master. The implementation converts 12 coordinate/measurement/count fields to nullable numeric values, later making three count fields Int64. Identifiers remain strings, with no artificial zero-padding. All 29,075 sample IDs match source strings.

Table 8. Before and after: identifier strings and numeric type conversion

| sample_id | Field | Before: string | After: saved value |
| --- | --- | --- | --- |
| 0211007-0000201 | sample_id | 0211007-0000201 | 0211007-0000201 |
| 0211007-0000201 | ncei_accession_number | 211007 | 211007 |
| 0211007-0000201 | latitude | 35.88 | 35.88 |

Source: data/original_data.csv; documentation/csv_schema.json; scripts/cleaned_data.py

![Figure 4. Rendered code/output excerpt: Identifier strings and numeric type conversion. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_04_operation_04.png)

Figure 4. Rendered code/output excerpt: Identifier strings and numeric type conversion. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. String-first CSV import preserves identifiers. pd.to_numeric(errors="raise") converts actual numeric fields and Float64 keeps missingness; integer counts are checked for whole-valued validity before Int64 conversion. CSV reload uses the explicit schema.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 11, lines 1-5

```python
numeric_columns = ['latitude', 'longitude', 'ocean_bottom_depth_m', 'water_sample_depth_m',
    'sediment_sample_depth_m', 'mesh_size_mm', 'transect_number', 'sampling_point_on_beach',
    'volunteers_number', 'collecting_time_min', 'standardized_nurdle_amount', 'microplastics_measurement']
for column in numeric_columns:
    clean[column] = pd.to_numeric(clean[column], errors='raise').astype('Float64')
```

Decision and alternatives. Automatic ID inference could drop leading zeros. Type conversion is separated from invalid-value correction; numeric serialization such as 0 versus 0.0 is not a changed measurement.

Count calculation. Count schema dtypes; compare each ID/accession string by sample_id; independently compare parsed scientific numbers with exact equality, allowing only logged invalid-duration exceptions.

Remaining limitations. CSV alone does not encode nullable types. Opening a file with an arbitrary spreadsheet importer may infer different types unless IDs are explicitly imported as text.

Evidence reference: data/original_data.csv; documentation/csv_schema.json; scripts/cleaned_data.py; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 11, lines 1-5, saved execution 6.


### 3.5 Numerical missingness and structural inapplicability

90,924 missing cells across eight status-tracked fields are marked structural_not_applicable. No numerical estimates are inserted. Meaningful zeros remain measured values, not missingness tokens.

Table 9. Before and after: numerical missingness and structural inapplicability

| sample_id | Field | Before | After |
| --- | --- | --- | --- |
| 0259486-0000105 | microplastics_measurement | '' | blank; structural_not_applicable |
| 0211007-0000201 | standardized_nurdle_amount | '' | blank; structural_not_applicable |
| 0259486-0000105 | collecting_time_min | 10 | 10.0; observed |

Source: documentation/missing_value_decisions.csv; documentation/imputation_target_coverage.csv; audit/imputation_log.csv; data/ocean_microplastics_cleaned.csv

![Figure 5. Rendered code/output excerpt: Numerical missingness and structural inapplicability. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_05_operation_05.png)

Figure 5. Rendered code/output excerpt: Numerical missingness and structural inapplicability. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Setting and method define structural masks. Status fields distinguish observed, unknown, structural_not_applicable and later invalid_cleared values. A structural status is applied only where the value is actually missing.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 13, lines 4-14

```python
structural = {field: pd.Series(False, index=clean.index) for field in status_fields}
structural['mesh_size_mm'] = clean.sampling_method.eq('Hand picking')
structural['water_sample_depth_m'] = clean.marine_setting.ne('Ocean water')
structural['sediment_sample_depth_m'] = clean.marine_setting.isin(['Ocean water', 'Nurdle Patrol']) | clean.sampling_method.eq('Hand picking')
structural['ocean_bottom_depth_m'] = clean.marine_setting.isin(['Beach', 'Nurdle Patrol'])
structural['microplastics_measurement'] = clean.marine_setting.eq('Nurdle Patrol')
structural['standardized_nurdle_amount'] = clean.marine_setting.ne('Nurdle Patrol')
for field in status_fields:
    clean[field + '_status'] = pd.Series('observed', index=clean.index, dtype='string')
    clean.loc[clean[field].isna(), field + '_status'] = 'unknown'
    clean.loc[clean[field].isna() & structural[field], field + '_status'] = 'structural_not_applicable'
```

Decision and alternatives. A hand-picked sample has no mesh; the Nurdle field is not a substitute for concentration. Filling missing concentrations with zero would invent clean observations, while broad means or medians would mix incompatible protocols.

Count calculation. Sum structural_not_applicable independently over the eight *_status columns; inspect paired raw blanks/master blanks. Zero numeric_imputed_flag records and an empty imputation log confirm no insertion.

Remaining limitations. Structural rules are the project's documented interpretation, not proof that all unreported effort metadata are inapplicable. Sparse but scientifically relevant columns are retained.

Evidence reference: documentation/missing_value_decisions.csv; documentation/imputation_target_coverage.csv; audit/imputation_log.csv; data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 13, lines 4-14, saved execution 7.


### 3.6 Invalid zero-minute collection durations

6 source durations equal zero minutes and are cleared, exactly matching the saved invalid-value audit. These six source values are preserved in the raw CSV and invalid_value_corrections.csv. No later duration imputation is applied.

Table 10. Before and after: invalid zero-minute collection durations

| sample_id | Before: minutes | After: duration/status | Nurdle amount retained |
| --- | --- | --- | --- |
| 0259486-0002825 | 0 | blank; invalid_cleared | 0.0 |
| 0259486-0002946 | 0 | blank; invalid_cleared | 0.0 |
| 0259486-0002947 | 0 | blank; invalid_cleared | 0.0 |
| 0259486-0003613 | 0 | blank; invalid_cleared | 1.0 |
| 0259486-0004200 | 0 | blank; invalid_cleared | 0.0 |
| 0259486-0004657 | 0 | blank; invalid_cleared | 0.0 |

Source: audit/invalid_value_corrections.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486

![Figure 6. Rendered code/output excerpt: Invalid zero-minute collection durations. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_06_operation_06.png)

Figure 6. Rendered code/output excerpt: Invalid zero-minute collection durations. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The validity loop checks finite values, positivity where required, nonnegative measurements/depths and integer counts. Invalid cells become missing with an invalid flag/status. The resulting set must equal the recorded invalid-cell log.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 15, lines 5-16

```python
for field in numeric_columns:
    values = clean[field]
    bad = values.notna() & ~np.isfinite(values.fillna(0).astype(float))
    if field not in ['latitude', 'longitude']:
        bad |= (values.le(0) if field in positive_fields else values.lt(0)).fillna(False)
    if field in integer_fields:
        bad |= values.mod(1).ne(0).fillna(False)
    invalid_changes.update((sid, field) for sid in clean.index[bad])
    clean.loc[bad, field] = pd.NA
    clean.loc[bad, 'invalid_value_flag'] = True
    if field in status_fields:
        clean.loc[bad, field + '_status'] = 'invalid_cleared'
```

Decision and alternatives. A zero duration is not a valid elapsed time for an effort-normalized survey. A recommended ten-minute protocol does not prove actual duration, so ten minutes is not inserted. Reported standardized nurdle amounts remain unchanged because their calculation is not verified.

Count calculation. Compare all source and master durations by ID: the only meaning-changing numeric cells are these six observed zeros becoming blank. Count flags and invalid_cleared statuses separately.

Remaining limitations. The source reason for the zero is unknown. Effort eligibility is false; retention of a reported amount does not reconstruct its calculation.

Evidence reference: audit/invalid_value_corrections.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 15, lines 5-16, saved execution 8.


### 3.7 Supported geographic recovery and Unkown markers

15 cells on 15 records are recovered by exact coordinates: {'state': 13, 'ocean': 2}, supported by 51 donor links. There are 98,687 remaining Unkown cells across six fields, affecting 29,040 rows. No external boundary or proximity candidate is applied as a fill.

Table 11. Before and after: supported geographic recovery and unkown markers

| sample_id | Field | Before | After | Donors |
| --- | --- | --- | --- | --- |
| 0259486-0005185 | ocean | '' | Atlantic Ocean | 1 |
| 0259486-0010147 | state | '' | Texas | 4 |
| 0211007-0000201 | country | '' | Unkown (still unresolved) | 0 |

Source: audit/geographic_fill_log.csv; audit/geographic_donors.csv; audit/geographic_conflicts.csv; audit/geographic_candidates.csv; documentation/geographic_holdout_summary.csv; reference_data/reference_sources.md

![Figure 7. Rendered code/output excerpt: Supported geographic recovery and Unkown markers. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_07_operation_07.png)

Figure 7. Rendered code/output excerpt: Supported geographic recovery and Unkown markers. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Original recorded geography is snapshotted before fills. Decimal coordinate-pair equality preserves supplied precision; each field requires agreeing original donors, identical marine setting and compatible known parent fields. Inferred labels are never donors. Remaining blanks become the exact project marker Unkown.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 19, lines 16-28

```python
for row in fills.itertuples():
    sid, field = row.sample_id, row.field
    donors = donor_links.loc[donor_links.sample_id.eq(sid) & donor_links.field.eq(field), 'donor_sample_id']
    assert pd.isna(recorded_geography.at[sid, field]) and len(donors) == int(row.donor_support_count)
    for donor in donors:
        assert (Decimal(source.at[sid, 'latitude']), Decimal(source.at[sid, 'longitude'])) == (Decimal(source.at[donor, 'latitude']), Decimal(source.at[donor, 'longitude']))
        assert recorded_geography.at[donor, field] == row.filled_value
        assert clean.at[sid, 'marine_setting'] == clean.at[donor, 'marine_setting']
        for parent in parents[field]:
            if pd.notna(recorded_geography.at[sid, parent]):
                assert recorded_geography.at[donor, parent] == recorded_geography.at[sid, parent]
    clean.at[sid, field] = row.filled_value
    clean.at[sid, field + '_status'] = 'exact_coordinate_fill'
```

Decision and alternatives. No rounded or nearest-point copying is used. Modern generalized land boundaries cannot resolve offshore origin or historical jurisdiction. Cached Natural Earth v5.1.1 polygon results remain review candidates; marine/administrative/gazetteer alternatives did not yield responsible verified fills.

Count calculation. Select exact_coordinate_fill log rows; count donor link rows and unknown marker cells. These agree with the independently checked master values and original donors. Saved holdout evaluations are not rerun for this report.

Remaining limitations. Unkown is the requested spelling for Unknown, not a recovered location or United Kingdom. A geography_unknown_flag row has at least one of six unresolved labels, not necessarily an unknown country or invalid coordinates. Explicit Not Applicable remains separate. Recorded conflicts are not overwritten; named-beach evidence needs coastal context.

Evidence reference: audit/geographic_fill_log.csv; audit/geographic_donors.csv; audit/geographic_conflicts.csv; audit/geographic_candidates.csv; documentation/geographic_holdout_summary.csv; reference_data/reference_sources.md; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 19, lines 16-28, saved execution 10.

Table 12. Saved geographic holdout evidence illustrating accepted and rejected fill contexts

| Field / setting | Predictions / hidden | Coverage (%) | Accuracy (%) | Auto-fill gate |
| --- | --- | --- | --- | --- |
| beach_location / Nurdle Patrol | 312 / 1965 | 15.88 | 75.96 | False |
| ocean / Ocean water | 1044 / 3458 | 30.19 | 100.00 | True |
| state / Nurdle Patrol | 308 / 1694 | 18.18 | 99.68 | True |

Source: documentation/geographic_holdout_summary.csv

The saved conflict log contains 300 identical-coordinate field groups and 20 recorded-versus-modern-land review disagreements; these are evidence-group rows, not necessarily distinct erroneous samples. Holdout labels are the evaluation baseline and may themselves be wrong. The saved high-accuracy ocean/state contexts support the reviewed fills; the Nurdle named-beach context fails the gate. These original holdout results were inspected, not newly fitted for the report.


### 3.8 Evidence-backed damaged author-name repairs

59 long-reference cells are changed by two reviewed full-label mappings. Publisher-deposited Crossref author metadata verifies three damaged surname hyphens. The original question marks and accented letters are shown exactly in the examples.

Table 13. Before and after: evidence-backed damaged author-name repairs

| Before: raw surnames | After: verified surnames | References |
| --- | --- | --- |
| Alfaro?Núñez; Cáceres?Farías | Alfaro-Núñez; Cáceres-Farías | 40 |
| Orlando?Bonaca | Orlando-Bonaca | 19 |

Source: audit/reviewed_text_corrections.csv; audit/cell_change_audit.csv; reference_data/source_verification/cleaning_review_sources.json; https://api.crossref.org/works/10.1038/s41598-021-85939-3; https://api.crossref.org/works/10.1007/s11270-021-05323-9

![Figure 8. Rendered code/output excerpt: Evidence-backed damaged author-name repairs. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_08_operation_08.png)

Figure 8. Rendered code/output excerpt: Evidence-backed damaged author-name repairs. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The explicit reviewed table supplies original and corrected reference strings. The code requires the expected affected count and source evidence before replacement, keeping all other reference wording intact.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 38-43

```python
text_corrections = pd.read_csv(project / 'audit/reviewed_text_corrections.csv', dtype='string', keep_default_na=False)
for row in text_corrections.itertuples():
    matched = clean[row.field].eq(row.original_value)
    assert matched.sum() == int(row.affected_records) and row.source_evidence
    clean.loc[matched, row.field] = row.corrected_value
display(text_corrections[['field', 'affected_records', 'source_evidence']])
```

Decision and alternatives. Verified author metadata supports these precise repairs. Global replacement of every question mark or Unicode normalization to ASCII would damage valid text and was not applied.

Count calculation. Sum affected_records across the two reviewed text mappings and independently match corrected surnames to the cached publisher-deposited family names. The mappings affect 40 and 19 reference rows.

Remaining limitations. These are bibliographic corrections, not measurement changes. Other ambiguous source labels remain flagged; a corrected surname does not verify every word of a citation.

Evidence reference: audit/reviewed_text_corrections.csv; audit/cell_change_audit.csv; reference_data/source_verification/cleaning_review_sources.json; https://api.crossref.org/works/10.1038/s41598-021-85939-3; https://api.crossref.org/works/10.1007/s11270-021-05323-9; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 7, lines 38-43, saved execution 4.


### 3.9 Source-backed classification corrections

8 records have supported class/range corrections, totaling 16 changed cells. Two genuine zero-concentration Beach records are retained as Very Low; six exact upper endpoints become High under the archived strict Very High thresholds. No concentration is changed.

Table 14. Before and after: source-backed classification corrections

| sample_id | Before: source class/range | After: reviewed class/range |
| --- | --- | --- |
| 0308031-0000061 | Very High / >40000 | Very Low / 0-100 |
| 0308031-0000062 | Very High / >40000 | Very Low / 0-100 |
| 0278059-0000008 | Very High / >40000 | High / 30000-40000 |
| 0259486-0002008 | Very High / >200 | High / 40-200 |
| 0259486-0003305 | Very High / >200 | High / 40-200 |
| 0259486-0004868 | Very High / >200 | High / 40-200 |
| 0285700-0000217 | Very High / >200 | High / 150-200 |
| 0259486-0009655 | Very High / >200 | High / 40-200 |

Source: audit/classification_corrections.csv; audit/source_verification_results.csv; audit/source_verification_matches.csv; reference_data/source_verification/bodc_original_dataset.zip; https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3; https://www.ncei.noaa.gov/products/microplastics/help

![Figure 9. Rendered code/output excerpt: Source-backed classification corrections. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_09_operation_09.png)

Figure 9. Rendered code/output excerpt: Source-backed classification corrections. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Each edit must match the original raw cell and carry evidence. The separate BODC verification has ten zero-count positive-volume subsamples per questioned zero record, matched on coordinates, date, country and normalized beach. The independent report checks re-open that cached original data.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 3-8

```python
corrections = pd.read_csv(project / 'audit/classification_corrections.csv', dtype='string', keep_default_na=False)
for row in corrections.itertuples():
    assert row.field in ['concentration_class', 'concentration_class_range']
    assert source.at[row.sample_id, row.field] == row.original_value and row.source_evidence
    clean.at[row.sample_id, row.field] = row.corrected_value
clean['classification_corrected_flag'] = clean.sample_id.isin(corrections.sample_id)
```

Decision and alternatives. A zero was not assumed to mean missing. The strict >40000 Beach and >200 sediment/Nurdle top classes exclude the reviewed equality endpoints, while the printed High intervals contain them. No blanket > to >= rewrite is made.

Count calculation. Count the 16 correction-log rows and eight distinct IDs; independently verify each original/corrected cell. Read the cached BODC subsamples and archived NOAA definition text; no new online source retrieval is claimed.

Remaining limitations. A supported portal class correction does not remove other independent warnings. One corrected Beach endpoint also belongs to a study with unverified source-to-volume conversion and is therefore still withheld from safe summaries.

Evidence reference: audit/classification_corrections.csv; audit/source_verification_results.csv; audit/source_verification_matches.csv; reference_data/source_verification/bodc_original_dataset.zip; https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3; https://www.ncei.noaa.gov/products/microplastics/help; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 3-8, saved execution 9.


### 3.10 Original, reviewed and analysis classifications

Two original-class columns preserve 58,150 source strings: source_concentration_class and source_concentration_class_range. Reviewed classification fields retain supported edits; analysis fields are separately masked for 1,199 ineligible records.

Table 15. Before and after: original, reviewed and analysis classifications

| sample_id | Representation | Before | After |
| --- | --- | --- | --- |
| 0308031-0000061 | Original source | Very High | Very High |
| 0308031-0000061 | Reviewed class | Very High | Very Low |
| 0211009-0000138 | Analysis class | Medium | blank; source label retained |

Source: data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/data_dictionary.csv

![Figure 10. Rendered code/output excerpt: Original, reviewed and analysis classifications. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_10_operation_10.png)

Figure 10. Rendered code/output excerpt: Original, reviewed and analysis classifications. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The raw source labels are copied before applying corrections. class_for_analysis and class_range_for_analysis contain values only where class_summary_eligible is true; unit-review restrictions are applied later in cell 25.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 1-2

```python
clean['source_concentration_class'] = source.loc[clean.index, 'concentration_class']
clean['source_concentration_class_range'] = source.loc[clean.index, 'concentration_class_range']
```

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 13-15

```python
clean['classification_review_flag'] = ~clean.class_summary_eligible
clean['class_for_analysis'] = clean.concentration_class.where(clean.class_summary_eligible)
clean['class_range_for_analysis'] = clean.concentration_class_range.where(clean.class_summary_eligible)
```

Decision and alternatives. Keeping all three roles prevents corrected labels from erasing what the source said, and prevents a raw label from being mistaken for an unambiguous analysis assignment.

Count calculation. Compare both source_* fields against the raw strings for all retained IDs; count analysis blanks using current eligibility. Masking code is copied below.

Remaining limitations. Source preservation is provenance, not validation of the source classification. classification_corrected_flag and classification_review_flag can both be true for different reasons.

Evidence reference: data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/data_dictionary.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 1-2, saved execution 9.


### 3.11 Ambiguous class boundaries and class exclusions

712 records match multiple printed class intervals and remain unresolved. Example 0211009-0000138: amount 0.005 pieces/m3; source class Medium. No records are dropped for ambiguity.

Table 16. Before and after: ambiguous class boundaries and class exclusions

| sample_id | Field | Before | After |
| --- | --- | --- | --- |
| 0211009-0000138 | concentration_class | Medium | Medium |
| 0211009-0000138 | class_for_analysis | not present in raw CSV | blank (missing) |
| 0211009-0000138 | class_summary_eligible | not present in raw CSV | False |

Source: documentation/classification_policy.csv; audit/classification_decisions.csv; reference_data/source_verification/probe_4.txt; data/ocean_microplastics_cleaned.csv

![Figure 11. Rendered code/output excerpt: Ambiguous class boundaries and class exclusions. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_11_operation_11.png)

Figure 11. Rendered code/output excerpt: Ambiguous class boundaries and class exclusions. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Each setting-specific policy row contributes a match according to the saved lower/upper inclusivity and measurement system. Multiple matches become boundary_ambiguous; a single matching class must also agree with the reviewed label to be eligible.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 17-26

```python
for rule in policy.itertuples(index=False, name=None):
    setting, label, lower, upper, lower_inclusive, upper_inclusive, reference = rule
    match = clean.marine_setting.eq(setting) & (amount.ge(lower) if lower_inclusive else amount.gt(lower))
    if pd.notna(upper):
        match &= amount.le(upper) if upper_inclusive else amount.lt(upper)
    match = match.fillna(False)
    match_count.loc[match] += 1
    matching_class.loc[match] = label
clean['classification_boundary_ambiguous_flag'] = match_count.gt(1)
clean['class_summary_eligible'] = match_count.eq(1) & matching_class.eq(clean.concentration_class).fillna(False)
```

Decision and alternatives. Printed adjacent ranges overlap at endpoints. Choosing a side by convenience, imposing one scale on all settings, or changing comparison operators without evidence would manufacture a convention.

Count calculation. Count classification_boundary_ambiguous_flag and independently rebuild literal membership from archived setting ranges; inspect safe class blanks and eligibility for every ID.

Remaining limitations. The policy is the archived definition interpretation for this export's four settings, not a claim that the live portal never changes. Final class exclusions also include unit review, bringing the total withheld to the union reported in section 2.1.

Evidence reference: documentation/classification_policy.csv; audit/classification_decisions.csv; reference_data/source_verification/probe_4.txt; data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 17, lines 17-26, saved execution 9.


### 3.12 Measurement-unit uncertainty and analysis eligibility

487 Beach records in 8 studies have source area/dry-mass units versus a portal pieces/m3 label, without a verified conversion. Both numeric and class summary eligibility are false, but values and labels remain retained.

Table 17. Before and after: measurement-unit uncertainty and analysis eligibility

| sample_id | Field | Before | After |
| --- | --- | --- | --- |
| 0278059-0000034 | microplastics_measurement | 352000 | 352000.0 (retained) |
| 0278059-0000034 | unit | pieces/m3 | pieces/m3 (retained; conversion unverified) |
| 0278059-0000034 | numeric / class eligible | not present in raw CSV | False / False |

Source: audit/measurement_unit_review.csv; reference_data/source_verification/cleaning_review_sources.json; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0278059; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519

![Figure 12. Rendered code/output excerpt: Measurement-unit uncertainty and analysis eligibility. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_12_operation_12.png)

Figure 12. Rendered code/output excerpt: Measurement-unit uncertainty and analysis eligibility. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. A reviewed accession list identifies the affected studies. The code adds a unit-review flag and withholds both summary purposes, then recalculates the analysis-class masks. Source labels and pollution numbers are untouched.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 8-15

```python
unit_review_accessions = ['278059', '278060', '278269', '278270', '280519', '285699', '290791', '304891']
clean['measurement_unit_review_flag'] = clean.ncei_accession_number.isin(unit_review_accessions)
clean.loc[clean.measurement_unit_review_flag, 'numeric_summary_eligible'] = False
clean.loc[clean.measurement_unit_review_flag, 'class_summary_eligible'] = False
clean.loc[clean.measurement_unit_review_flag, 'classification_status'] = 'unverified_source_to_portal_unit_conversion'
clean['classification_review_flag'] = ~clean.class_summary_eligible
clean['class_for_analysis'] = clean.concentration_class.where(clean.class_summary_eligible)
clean['class_range_for_analysis'] = clean.concentration_class_range.where(clean.class_summary_eligible)
```

Decision and alternatives. A mass-to-volume or area-to-volume conversion requires appropriate density, depth or source calculations, not a matching text label. The uncertainty is not proof that every number is wrong; no guessed numerical conversion is introduced.

Count calculation. Count the actual reviewed accession membership, cross-check source description units, and assert both eligibility fields false for the exact saved ID set. Boundary/unit overlap is calculated independently, not assumed.

Remaining limitations. The unresolved conversion must be verified before these 487 observations enter the affected summaries. Classification correction alone cannot overcome a unit uncertainty. Source studies and protocols remain necessary partitions for all settings.

Evidence reference: audit/measurement_unit_review.csv; reference_data/source_verification/cleaning_review_sources.json; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0278059; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 8-15, saved execution 13.


### 3.13 Dates, convenience components and study-period review

All 29,075 source timestamps parse at whole-second precision using the observed month/day/year 12-hour clock. 154 review records comprise 147 outside documented periods and 7 with unavailable metadata. Timestamps remain timezone-naive.

Table 18. Before and after: dates, convenience components and study-period review

| sample_id | Before: source timestamp | After: full timestamp | sample_time | Review status |
| --- | --- | --- | --- | --- |
| 0211007-0000201 | 10/18/1991 5:00:00 AM | 1991-10-18 05:00:00 | 05:00:00 | within source period |
| 0170967-0000089 | 7/7/2018 5:00:00 AM | 2018-07-07 05:00:00 | 05:00:00 | outside_metadata_period |

Source: documentation/source_study_periods.csv; documentation/clock_time_frequencies.csv; audit/date_parse_failures.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv

![Figure 13. Rendered code/output excerpt: Dates, convenience components and study-period review. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_13_operation_13.png)

Figure 13. Rendered code/output excerpt: Dates, convenience components and study-period review. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. An explicit source format parses the full timestamp. Nullable year/month/day and HH:MM:SS time are derived, then recombined and asserted equal. Calendar-day comparison with accession periods adds review status without changing timestamps.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 23, lines 1-11

```python
clean['sample_date'] = pd.to_datetime(clean.sample_date, format='%m/%d/%Y %I:%M:%S %p', errors='raise')
clean['sample_year'] = clean.sample_date.dt.year.astype('Int64')
clean['sample_month'] = clean.sample_date.dt.month.astype('Int64')
clean['sample_day'] = clean.sample_date.dt.day.astype('Int64')
clean['sample_time'] = clean.sample_date.dt.strftime('%H:%M:%S').astype('string')

def reconstruct_datetime(data):
    calendar = pd.to_datetime(dict(year=data.sample_year, month=data.sample_month, day=data.sample_day), errors='raise')
    return calendar + pd.to_timedelta(data.sample_time)

assert reconstruct_datetime(clean).equals(clean.sample_date)
```

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 23, lines 16-23

```python
period_start = pd.to_datetime(clean.ncei_accession_number.map(periods.start))
period_end = pd.to_datetime(clean.ncei_accession_number.map(periods.end))
day = clean.sample_date.dt.normalize()
outside_period = day.lt(period_start) | day.gt(period_end)
clean['date_validation_status'] = pd.Series('within_metadata_period', index=clean.index, dtype='string')
clean.loc[period_start.isna() | period_end.isna(), 'date_validation_status'] = 'source_period_unavailable'
clean.loc[outside_period, 'date_validation_status'] = 'outside_metadata_period'
clean['date_review_flag'] = clean.date_validation_status.ne('within_metadata_period')
```

Decision and alternatives. Clock time is not collecting_time_min. Strong 05:00/06:00 concentrations may be an export/source convention, but do not justify inventing a timezone or collection hour. A stale metadata period can cause a warning, so discrepancies are not automatically redated.

Count calculation. Parse every raw timestamp, reconstruct all four parts, compare day against source period bounds, and count each date_validation_status. Source-period logic is copied below.

Remaining limitations. The extraction date is not documented and no cutoff can be invented. Period metadata were unavailable for one accession. Neither case establishes an invalid measurement date; date-sensitive work needs separate review. Clock times are 05:00:00 in 18626 records and 06:00:00 in 10449; this concentration alone does not establish collection-clock semantics.

Evidence reference: documentation/source_study_periods.csv; documentation/clock_time_frequencies.csv; audit/date_parse_failures.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 23, lines 1-11, saved execution 12.


### 3.14 Duplicate investigation and possible-replicate retention

Source exact duplicate rows: 0; repeated sample-ID rows: 0; excluded records: 0. 1,421 records share the reviewed scientific attributes and are retained as possible replicates, not asserted duplicates or independently proven samples.

Table 19. Before and after: duplicate investigation and possible-replicate retention

| sample_id | Before: pieces/m3 | After: pieces/m3 | Review flag |
| --- | --- | --- | --- |
| 0211007-0000218 | 0.0108 | 0.0108 | True |
| 0211007-0000219 | 0.0108 | 0.0108 | True |

Source: audit/repeated_measurement_review.csv; audit/duplicate_records.csv; audit/excluded_records.csv; data/original_data.csv

![Figure 14. Rendered code/output excerpt: Duplicate investigation and possible-replicate retention. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_14_operation_14.png)

Figure 14. Rendered code/output excerpt: Duplicate investigation and possible-replicate retention. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The pipeline removes only fully identical raw rows or explicitly reviewed exclusions and asserts key completeness. A distinct repeated_fields comparison adds a possible-replicate flag; equal date/location/method/measurement alone never triggers deletion.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 9, lines 1-13

```python
duplicate_mask = raw.duplicated(keep='first').to_numpy()
clean = clean.loc[~duplicate_mask].copy()
exclusions = pd.read_csv(project / 'audit/excluded_records.csv', dtype='string', keep_default_na=False)
excluded_ids = set(exclusions.sample_id)
clean = clean.loc[~clean.sample_id.isin(excluded_ids)].copy()
assert clean.sample_id.notna().all() and clean.sample_id.is_unique
assert len(raw) == len(clean) + duplicate_mask.sum() + len(exclusions)
print('Identical rows removed:', duplicate_mask.sum(), '| Approved exclusions:', len(exclusions))

repeated_fields = ['sample_date', 'latitude', 'longitude', 'marine_setting', 'sampling_method',
                   'unit', 'microplastics_measurement', 'standardized_nurdle_amount']
clean['possible_replicate_flag'] = clean.duplicated(repeated_fields, keep=False)
print('Possible replicates retained:', clean.possible_replicate_flag.sum())
```

Decision and alternatives. The example IDs share 1991-10-23 05:00:00, coordinates 24.07/-58.13, Neuston net and 0.0108 pieces/m3. These may represent replicates. Removing one without source proof could discard scientific observations.

Count calculation. Recalculate raw.duplicated, ID duplication, raw/master ID set differences and the exact repeated_fields rule; check every retained replicate ID against the review table.

Remaining limitations. Distinct identifiers do not establish independence either. Later study/site-aware designs need to consider clustering. There is no genuine removal example to fabricate: both duplicate and exclusion logs are empty.

Evidence reference: audit/repeated_measurement_review.csv; audit/duplicate_records.csv; audit/excluded_records.csv; data/original_data.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 9, lines 1-13, saved execution 5.


### 3.15 Outlier screening and retention

1,717 upper extreme records are flagged within 116 setting/unit/method/accession groups. 76 groups are assessed and 40 are small or zero-IQR and left unassessed. No outlier is deleted, capped or winsorized.

Table 20. Before and after: outlier screening and retention

| sample_id | Measurement field | Before | After: retained | Review flag |
| --- | --- | --- | --- | --- |
| 0211007-0000201 | microplastics_measurement | 0.073436 | 0.073436 | True |

Source: audit/outlier_group_report.csv; audit/review_queue.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv

![Figure 15. Rendered code/output excerpt: Outlier screening and retention. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_15_operation_15.png)

Figure 15. Rendered code/output excerpt: Outlier screening and retention. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. For at least 20 original observed values and positive IQR, log1p concentration is screened above Q3 + 1.5 IQR. The two measurement fields are selected by setting. Zero is valid under log1p; imputed values are absent.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 21, lines 5-15

```python
for group_key, group in clean.groupby(group_columns, dropna=False):
    field = 'standardized_nurdle_amount' if group_key[0] == 'Nurdle Patrol' else 'microplastics_measurement'
    values = group[field].dropna().astype(float)
    logged_values = np.log1p(values)
    lower_quartile, upper_quartile = logged_values.quantile([0.25, 0.75])
    spread = upper_quartile - lower_quartile
    threshold = np.nan
    if len(values) >= 20 and spread > 0:
        threshold = upper_quartile + 1.5 * spread
        clean.loc[group.index, 'outlier_assessment'] = 'log1p upper IQR'
        clean.loc[logged_values.index[logged_values.gt(threshold)], 'outlier_review_flag'] = True
```

Decision and alternatives. Within-study/protocol-aware groups avoid mixing incompatible units and skewed populations. Only an upper-tail review rule is used; small or constant groups are not forced to produce outliers. No statistical fence alone is evidence of a wrong concentration.

Count calculation. Independently recalculate each original-observation group, log quartiles, thresholds and flagged ID sets; compare stored fences and verify every extreme retains its numeric value.

Remaining limitations. The grouping includes method and accession but does not explicitly partition every mesh/depth protocol within a study. Method/study confounding and unassessed groups remain limitations; thresholds are diagnostic, not universal physical limits.

Evidence reference: audit/outlier_group_report.csv; audit/review_queue.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 21, lines 5-15, saved execution 11.


### 3.16 Archived redundant GIS/export attributes

ObjectId, GlobalID, x and y are removed from the master and preserved in 29,075 sample-keyed archive rows. 29,068 x/y pairs are available; seven source pairs are missing. Maximum recorded reconstruction error is 7.45058059692e-08 metres against a 0.001 m tolerance.

Table 21. Before and after: archived redundant gis/export attributes

| sample_id | Field | Before: source | After: archive value | Master |
| --- | --- | --- | --- | --- |
| 0211007-0000201 | object_id | 1 | 1 | absent from master |
| 0211007-0000201 | global_id | 5c4cba29-b308-4396-a6df-59dfcb680f31 | 5c4cba29-b308-4396-a6df-59dfcb680f31 | absent from master |
| 0211007-0000201 | x | -6565623.566987274 | -6565623.566987274 | absent from master |
| 0211007-0000201 | y | 4284122.095067954 | 4284122.095067954 | absent from master |

Source: audit/removed_columns_provenance.csv; audit/projection_verification.csv; documentation/column_decisions.csv

![Figure 16. Rendered code/output excerpt: Archived redundant GIS/export attributes. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_16_operation_16.png)

Figure 16. Rendered code/output excerpt: Archived redundant GIS/export attributes. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. The projection check reconstructs spherical Web Mercator coordinates with radius 6,378,137 m: x = R radians(longitude), y = R log(tan(pi/4 + radians(latitude)/2)). Original removed strings and missing polar projected values are archived.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 11, lines 16-23

```python
radius = 6378137.0
for field, reconstructed in {
    'x': radius * np.radians(clean.longitude.astype(float)),
    'y': radius * np.log(np.tan(np.pi / 4 + np.radians(clean.latitude.astype(float)) / 2))
}.items():
    reported = pd.to_numeric(archived.loc[clean.index, field].replace('', pd.NA)).astype('Float64')
    error = (reported - reconstructed).abs().dropna()
    assert error.le(0.001).all(), (field, error.max())
```

Decision and alternatives. The complete unique sample key makes extra GIS IDs unnecessary for the master, while retaining provenance. x/y are removed only after their relationship is verified. Concentration classes/ranges, scientific references, DOI, accession and intentional date components remain.

Count calculation. Verify all four archived strings against raw values; independently reconstruct x/y for valid pairs. No empty or constant source columns are removed because none exist.

Remaining limitations. A modern projection does not establish country or historical jurisdiction. Seven absent x/y values are not invented, and class fields are not called fully derivable because endpoints and source-unit issues remain unresolved.

Evidence reference: audit/removed_columns_provenance.csv; audit/projection_verification.csv; documentation/column_decisions.csv; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 11, lines 16-23, saved execution 6.


### 3.17 Visualization and support column selection

The agreed visualization copy has 34 columns and support has 42. They share only sample_id; 34 + 42 - 1 = 75 master columns. All 29,075 IDs are retained in each; no sampling or aggregation occurs.

Table 22. Before and after: visualization and support column selection

| Field | Before / master | After: visualization | After: support |
| --- | --- | --- | --- |
| subregion | source/master field | omitted | retained |
| sample_date | full timestamp | omitted | retained |
| sample_year/month/day/time | derived from timestamp | retained | not duplicated |
| sample_id | unique original key | retained | retained join key |

Source: data/visualization_data.csv; data/visualization_support.csv; documentation/csv_schema.json

![Figure 17. Rendered code/output excerpt: Visualization and support column selection. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_17_operation_17.png)

Figure 17. Rendered code/output excerpt: Visualization and support column selection. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Visualization columns are explicitly listed in the implementation. Support contains sample_id plus every omitted master field. Assertions ensure full timestamps/subregion stay available and the visualization date parts reconstruct the retained timestamp.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 40-46

```python
support_columns = ['sample_id'] + [column for column in clean if column not in visualization_columns]
visualization = clean[visualization_columns].reset_index(drop=True)
support = clean[support_columns].reset_index(drop=True)
assert 'subregion' not in visualization and 'subregion' in support
assert 'sample_date' not in visualization and reconstruct_datetime(visualization).equals(support.sample_date)
print('Reconstructed full cleaned data:', clean.shape)
print('Visualization:', visualization.shape, '| Support:', support.shape)
```

Decision and alternatives. This is column selection for a compact export, not feature reduction or a scientific analysis. Keeping the source timestamp in support prevents losing time information while respecting the agreed visualization selection.

Count calculation. Compare exact column sets, verify the sole overlap sample_id, and perform a typed one-to-one join matching every master value. These read-only checks were rerun for the report.

Remaining limitations. Review details such as date_review_flag and measurement_unit_review_flag require a support join. The compact file alone is not the full provenance record. Full selected-column lists appear in the appendix.

Evidence reference: data/visualization_data.csv; data/visualization_support.csv; documentation/csv_schema.json; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 40-46, saved execution 13.


### 3.18 Eligibility flags and unresolved source labels

Current eligibility counts are numeric 28,588, class 27,876, named beach 10,962 and effort 10,609. 23 text/scope review rows retain their source values, including two numeric-only beach labels.

Table 23. Before and after: eligibility flags and unresolved source labels

| sample_id | Field | Before | After | Analysis status |
| --- | --- | --- | --- | --- |
| 0259486-0008357 | beach_location | -79.513102 | -79.513102 | named_beach_summary_eligible=False |
| 0259486-0002825 | collecting_time_min | 0 | blank | effort_summary_eligible=False |

Source: audit/geographic_label_review.csv; audit/review_queue.csv; documentation/analysis_eligibility_counts.csv; scripts/cleaned_data.py

![Figure 18. Rendered code/output excerpt: Eligibility flags and unresolved source labels. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.](assets\figure_18_operation_18.png)

Figure 18. Rendered code/output excerpt: Eligibility flags and unresolved source labels. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.

Implementation. Each purpose has its own filter. Numeric uses the setting-specific amount with unit-review exclusions; class additionally needs a single valid assignment. Named beaches exclude Unkown/Not Applicable and the two numeric-only source labels; effort needs Nurdle Patrol with positive duration and volunteers.

Selectable implementation code - Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 1-3

```python
clean['numeric_summary_eligible'] = amount.notna() & amount.ge(0).fillna(False)
clean['named_beach_summary_eligible'] = ~clean.beach_location.isin(['Unkown', 'Not Applicable']) & ~clean.sample_id.isin(numeric_beach_ids)
clean['effort_summary_eligible'] = clean.marine_setting.eq('Nurdle Patrol') & clean.collecting_time_min.gt(0).fillna(False) & clean.volunteers_number.gt(0).fillna(False)
```

Decision and alternatives. A review flag is not a correction or deletion. The country labels Trinidad, Ascension and Svalbard and Jan Mayen Islands are preserved for scope review; no nearby land/country inference replaces them. Named-beach eligibility is not gazetteer certification of every name.

Count calculation. Count True for each purpose separately; explicitly inspect the numeric-only beach IDs and invalid-duration IDs. Do not sum purpose counts or interpret ineligibility as row removal.

Remaining limitations. Eligibility does not guarantee global comparability, unbiased sampling or reliable source text. Date and country-scope reviews must also be considered for relevant analyses. The later unit restrictions are shown in section 3.12.

Evidence reference: audit/geographic_label_review.csv; audit/review_queue.csv; documentation/analysis_eligibility_counts.csv; scripts/cleaned_data.py; Ocean_Microplastics_Cleaning_Simple.ipynb, cell 25, lines 1-3, saved execution 13.


## 4. Numerical imputation evaluation

The project evaluated numerical prediction methods earlier and retained their full diagnostics. The current streamlined notebooks deliberately reuse the reviewed rejection and apply no estimates. This report reads the saved evaluation artifacts and the historical executable implementation; it does not repeat holdout selection, refit group statistics, or insert predictions.

Table 24. Evaluated methods and original-donor requirements

| Method | Group | Statistic | Minimum donors |
| --- | --- | --- | --- |
| setting_method_median | marine setting + sampling method | median baseline | 20 |
| study_protocol_median | setting + method + accession + short reference | median | 5 |
| study_protocol_mean | same study/protocol group | mean | 5 |
| exact_location_median | same study/protocol + exact coordinate key | median | 5 |

Source: documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18

Observed finite donors were separated from structural gaps. Non-depth donors had to be positive; depth could be zero; volunteer counts had to be integers. The fixed random generator used 2026 + field index. Random-value holdouts selected up to 500 values (about 20% where smaller); whole-location holdouts selected about 20% of unique exact locations. Holdouts were removed before group statistics. The saved split audit records donor/holdout separation, and the historical code asserts no location overlap for location holdouts. These are cleaning evaluations, not a new sampling stage performed for this report.

Selectable implementation code - documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb, cell 20, lines 23-26

```python
matched['eligible'] = (matched.donor_count.ge(minimum) & matched.group_spread.le(tolerances[field])
            & matched.worst_mae.le(tolerances[field]) & matched.evaluated_predictions.ge(20))
        # source-reported invalid values are corrected in stage 8, not guessed here
        matched['eligible'] &= matched[field].isna()
```

Application gates required at least five original donors, group range and worst evaluated MAE within a conservative field-specific tolerance, at least 20 evaluated predictions, and an actually missing source value. Exact-location median was considered before study/protocol median. Broad setting/method baselines and means were evaluation comparators, not fallback estimates automatically inserted into the master. No depth bands or UK/Unkown geographic grouping were introduced.

Table 25. Saved collection-duration holdout errors; predictions are candidates only

| Split | Method | Predicted / heldout | Coverage (%) | MAE (min) | Median AE (min) |
| --- | --- | --- | --- | --- | --- |
| heldout locations | exact location median | 0 / 2180 | 0.0 | not estimable | not estimable |
| heldout locations | setting method median | 2180 / 2180 | 100.0 | 9.216 | 0.000 |
| heldout locations | study protocol mean | 2180 / 2180 | 100.0 | 13.456 | 11.308 |
| heldout locations | study protocol median | 2180 / 2180 | 100.0 | 9.216 | 0.000 |
| random values | exact location median | 43 / 500 | 8.6 | 4.535 | 0.000 |
| random values | setting method median | 500 / 500 | 100.0 | 7.248 | 0.000 |
| random values | study protocol mean | 500 / 500 | 100.0 | 11.087 | 8.726 |
| random values | study protocol median | 500 / 500 | 100.0 | 7.248 | 0.000 |

Source: documentation/imputation_evaluation.csv

Table 26. Collection-duration donor support and range

| Split | Method | Median donors | Median range (min) |
| --- | --- | --- | --- |
| heldout locations | exact location median | not estimable | not estimable |
| heldout locations | setting method median | 8429 | 839.0 |
| heldout locations | study protocol mean | 4934 | 839.0 |
| heldout locations | study protocol median | 4934 | 839.0 |
| random values | exact location median | 3 | 0.0 |
| random values | setting method median | 10109 | 839.0 |
| random values | study protocol mean | 5984 | 839.0 |
| random values | study protocol median | 5984 | 839.0 |

Source: documentation/imputation_evaluation.csv

The zero median absolute errors coexist with substantial MAE because many observed durations share common values while long-duration errors matter. Whole-location exact-location coverage is zero by design once those locations are withheld, revealing that apparent local success cannot generalize to new locations. Group ranges of 839 minutes are incompatible with the one-minute application tolerance. Even the 100% coverage study median has about 9.216-minute MAE for held-out locations and is rejected.


### 4.1 Why no numerical estimates were applied

Table 27. Actual missing-target support and applied estimates

| Field | Observed valid | Unknown/invalid targets | Targets with study donors | Structural gaps | Applied |
| --- | --- | --- | --- | --- | --- |
| collecting_time_min | 10609 | 18466 | 6 | 0 | 0 |
| mesh_size_mm | 18413 | 29 | 0 | 10633 | 0 |
| water_sample_depth_m | 16934 | 53 | 0 | 12088 | 0 |
| sediment_sample_depth_m | 680 | 775 | 0 | 27620 | 0 |
| ocean_bottom_depth_m | 332 | 17235 | 0 | 11508 | 0 |
| volunteers_number | 10615 | 18460 | 0 | 0 | 0 |

Source: documentation/imputation_target_coverage.csv

Table 28. Recorded design-parameter error/spread tolerances

| Field | Tolerance | Units |
| --- | --- | --- |
| collecting_time_min | 1.0 | minutes |
| mesh_size_mm | 1e-06 | mm |
| water_sample_depth_m | 0.01 | m |
| sediment_sample_depth_m | 0.001 | m |
| ocean_bottom_depth_m | 1.0 | m |
| volunteers_number | 0.0 | people |

Source: documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18

Table 29. Beach mesh, held-out locations: observed prediction performance is not target support

| Method | Predictions | Coverage (%) | MAE (mm) | Median AE (mm) |
| --- | --- | --- | --- | --- |
| setting method median | 162 | 100.00 | 0.077778 | 0.000000 |
| study protocol median | 161 | 99.38 | 0.000000 | 0.000000 |

Source: documentation/imputation_evaluation.csv

Some mesh/depth groups predict observed values accurately because the protocol is fixed. That does not justify estimates for the actual missing target groups: the saved target-support table shows no study donors for missing mesh, depth or volunteer targets. The six invalid duration targets have broad study donors but no acceptable source-supported duration. The collection-duration target count also includes 18,460 unreported effort values outside the volunteer setting; the status rules retain these as unknown rather than declaring all of them known structural gaps.

Saved diagnostics contain 55,076 validation attempt rows and 55,018 candidate-review rows; these are repeated field/method/split attempts, not that many observations filled. audit/imputation_log.csv contains 0 applied rows and numeric_imputed_flag is true for 0 retained records. The report verified that saved imputation artifacts still match their independently checked historical counterparts. It did not independently retrain those original evaluations.

Pollution concentration gaps were never filled with zero, and microplastics_measurement and standardized_nurdle_amount were never used as interchangeable predictors of each other. Their units, collection designs and physical meanings differ. Missing references and sparse sampling metadata remain missing where source recovery is unsupported. Candidate values remain review evidence, not measurements.

Evidence reference: Evidence: documentation/imputation_evaluation.csv; imputation_baseline_comparison.csv; imputation_target_coverage.csv; audit/imputation_validation.csv; imputation_candidates.csv; imputation_split_audit.csv; imputation_log.csv; historical notebook cells 18 and 20. Original study-level thresholds are project design-parameter tolerances, not universal scientific accuracy standards.


## 5. Validation and reproducibility

The saved notebooks contain 18 executed code cells apiece and no saved error output. documentation/validation_results.csv records 15 passing summary checks. documentation/reproducibility.json records two prior fresh-kernel cleaning executions with identical CSV artifacts and a preserved source hash. This report checks the current saved hashes; it does not claim that the cleaning notebooks were executed again during report preparation.

For this report, 28 read-only verification checks were actually rerun against current saved inputs, using the independent auditor calculations before its writing stage plus a full main/simple cell-source comparison. Results: 23 PASS, 5 WARNING and 0 FAIL. The original auditor script was not invoked in its report-writing mode, so existing project reports and approved files were not modified.

Table 30. Saved evidence versus checks performed for this report

| Evidence | Status | What was actually established |
| --- | --- | --- |
| Notebook execution | saved only | Execution counts and error outputs inspected; no cleaning rerun |
| Two-run reproducibility | saved + hash verification | 76 saved CSV artifact hashes checked against current files |
| Numeric preservation, class rules, dates, donors, outliers | rerun read-only | Recomputed from raw and master, with original-reference evidence |
| Imputation evaluation | saved + continuity check | Original numeric inputs and historical artifact continuity; no new holdout/model fitting |
| Source documentation | cached evidence inspected | Original BODC data, archived NOAA text and deposited author metadata; no new source downloads |

Source: reports/assets/read_only_checks.json; documentation/reproducibility.json; documentation/validation_results.csv

Table 31. Read-only verification results (part 1)

| check | status | evidence |
| --- | --- | --- |
| Row reconciliation | PASS | 29,075 original = 29,075 retained + 0 excluded; original exact duplicates 0. |
| Keys and identifier strings | PASS | 29,075 unique complete keys; leading-zero sample IDs 29,075; original accession strings preserved. |
| Observed changes and complete cell audit | PASS | 184,130 differences (85,428 originally observed); 0 missing/mismatched audit entries. |
| Original BODC row verification | PASS | Independent exact coordinate + calendar date + country + normalized beach-name matches verify ten positive-volume zero-count observations at each site; both genuine zeros retained. |
| Eight evidence-supported class/range corrections | PASS | 16 supported class/range cell edits, six endpoint records retained as High; no > operator silently rewritten as >=. |
| No remaining substantive contradictions | PASS | Independently found 0 retained class/concentration contradictions. |
| Unresolved classifications safely withheld | WARNING | 712 shared-endpoint cases remain unresolved, flagged and absent from safe class columns; 0 eligibility/masking discrepancies. Flags do not resolve ambiguity. |
| Numeric values, physical rules and invalid durations | PASS | All pollution amounts, meaningful zeros and valid observed numerics preserved. Only the six original zero-minute durations become missing, with original-value audits. |
| Dates reconstruct without timezone invention | PASS | All full timestamps and components match source at second precision. |
| Source study periods and extraction cutoff | WARNING | {'within_metadata_period': 28921, 'outside_metadata_period': 147, 'source_period_unavailable': 7}; timestamps retained; metadata periods may be stale. Extraction date is undocumented, so an extraction-cutoff check cannot be established. |

Source: reports/assets/read_only_checks.json

Table 32. Read-only verification results (part 2)

| check | status | evidence |
| --- | --- | --- |
| Publisher-verified damaged reference text | PASS | 59 references corrected only at publisher-verified author hyphens; original text preserved in cell audit. |
| Unresolved source-text review flags | WARNING | 23 unresolved source-text/country cases retained, including both numeric-only beach labels. |
| Sampling method distinctions and hidden characters | PASS | 39 distinct methods preserved; no unverified alias merge; hidden/problem characters remaining: []. Valid Unicode preserved. |
| Possible replicates retained with source IDs | WARNING | 1421 repeated-attribute records retained; different sample IDs alone do not prove independent observations or duplicates. |
| Unverified source-to-portal unit conversions withheld | WARNING | 487 Beach records in 8 studies have source area/mass units versus portal volume units; conversion unresolved, numeric/class eligibility false, values retained. |
| Original and analysis classifications remain distinct | PASS | Both source fields match the original strings; corrected source-derived labels remain separate from masked analysis labels. |
| Geography, original donors and provenance | PASS | 15 inferred cells with original donor support, 0 discrepancies; Unkown remains unresolved (98,687 cells), explicit Not Applicable remains distinct. Historical conflicts and review cases remain present. |
| Named-beach and effort safeguards | PASS | Both numeric-only beach labels excluded from named-beach eligibility; all six invalid-duration records excluded from effort eligibility, with source values preserved. |
| No rejected imputation or concentration filling | PASS | Zero numeric imputations applied; no unmeasured concentration became zero. Existing numeric holdout artifacts remain identical to independently verified pre-fix artifacts because no donor data/grouping changed. |
| Imputation donor/evaluation continuity | PASS | 55,076 prediction attempts, 12 donor separation hashes, original counts/spread and rejected estimates exactly match the prior independently rebuilt artifacts; source numeric data and protocol fields are unchanged. |

Source: reports/assets/read_only_checks.json

Table 33. Read-only verification results (part 3)

| check | status | evidence |
| --- | --- | --- |
| Independent outliers and units | PASS | All 1,717 plausible extremes retained; 116 original-group fences independently reproduced. Four settings remain separate despite matching unit strings. |
| Archived attributes | PASS | Original removed values preserved; independent projection error 7.45058059692e-09 m <= 0.001 m. |
| Explicit schema roundtrip | PASS | 75 columns; all values/types/booleans/IDs/missing markers match after explicit reload. Invalid boolean tokens are rejected, identifiers remain strings. |
| Visualization/support schema and exact one-to-one join | PASS | Master (29075, 75), visualization (29075, 34), support (29075, 42); all values and nullable types reconstruct exactly. |
| Guarded analysis selection | PASS | Incorrect setting/unit combinations and absent explicit protocol criteria are rejected; helper filters eligibility only and performs no aggregation/sampling/PCA. |
| Current missingness decisions | PASS | Every source-column before/after count reconciles; safe analysis class fields are intentionally missing for unresolved assignments, not imputed categories. |
| Execution and current reproducibility | PASS | 18 executed code cells, two fresh kernels, 76 identical CSV artifacts. Independent checks, not execution alone, determine this verdict. |
| Main/simple implementation equality | PASS | Every saved cell source is identical; saved code execution counts and errors checked separately. |

Source: reports/assets/read_only_checks.json

The numeric comparison independently parses original strings and permits only the logged six zero-duration-to-missing changes. It also checks the full source-to-master cell audit, so representation-only numeric/date differences are not mistaken for scientific corrections. Archived removed strings and the coordinate projection are checked separately. Classification membership is recalculated independently of the notebook policy loader, and original BODC subsamples verify the genuine zeros.


### 5.1 Typed CSV reload and export joins

Selectable implementation code - scripts/cleaned_data.py, cell loader, lines 24-31

```python
def load_cleaned_csv(path, schema_path, *, allow_subset=False):
    schema = json.loads(Path(schema_path).read_text(encoding='utf-8'))
    frame = pd.read_csv(path, dtype='string', keep_default_na=False)
    expected = [item['name'] for item in schema['columns']]
    valid_columns = (frame.columns.tolist() == expected if not allow_subset else
                     'sample_id' in frame and set(frame.columns).issubset(expected))
    if not valid_columns or any(c.startswith('Unnamed:') for c in frame):
        raise ValueError('CSV columns do not match the declared schema')
```

The loader first reads literal strings. It rejects unexpected columns, restores schema-declared nullable integers/floats/booleans, parses the explicit full timestamp without a timezone, checks complete unique keys and valid export setting/unit combinations, and blocks inappropriate analysis eligibility for unit-review records. Boolean tokens must be exactly True or False; a missing or arbitrary boolean token is not silently accepted. allow_subset=True supports both existing selected exports.

The report loaded master, visualization and support with that schema and joined the latter two with validate="one_to_one". Every reconstructed value, type and retained ID matches the full master. The only common column is sample_id; the selection conserves all 75 master fields as 34 + 42 - 1. Source-class columns equal the raw strings, while analysis-class blanks agree with current eligibility. Full timestamps match raw parsing and exact reconstruction of year/month/day/time for all records.


## 6. Remaining limitations and readiness

Table 34. Unresolved counts and the distinction between warnings and confirmed errors

| Issue | Count | Unit of count | Treatment |
| --- | --- | --- | --- |
| Unkown geography | 98687 | cells across six fields | Unresolved marker, not a recovered location |
| Shared class endpoints | 712 | records | Source classes retained; class analysis withheld |
| Unverified unit conversions | 487 | records | Numeric and class summaries withheld |
| Outside source period | 147 | records | Timestamp retained; source metadata may be stale |
| Period unavailable | 7 | records | No invented period/extraction cutoff |
| Source text/country scope | 23 | records | Preserve labels, review scope; two beaches withheld |
| Possible replicates | 1421 | records | Retain; independence/duplication not established |
| Plausible upper extremes | 1717 | records | Retained; thresholds are screening only |

Source: data/ocean_microplastics_cleaned.csv; audit/review_queue.csv

READY WITH CONDITIONS applies to coherent eligible subsets, not to every possible analysis of every retained row. Numeric summaries must use numeric_summary_eligible and compatible setting/unit/study/method/mesh/depth protocols. Class summaries must use the safe analysis columns and class_summary_eligible, explicitly reporting withheld cases. Named-beach work must exclude numeric-only labels and must not equate a recorded source label with independent geographic verification. Effort summaries need positive reported effort; standardized nurdle calculations are not independently reconstructed.

Date-dependent analysis requires source-period review; country-specific interpretation needs review of ambiguous geographic scope. Unkown cannot define a shared physical site, and Not Applicable has a different meaning. Possible replicates and clustered study/site coverage prevent claiming an unbiased independent global sample. Statistical outliers must not be silently removed. Pooled global PCA is not justified; any future coherent subset would need scientifically meaningful nonconstant features, a missing-data plan, transformations and scaling. No new sampling, aggregation of scientific measurements, dimensionality reduction or modelling was performed for this report.

Evidence limits: authority checks rely on locally cached sources and the saved reviewed mappings. The report independently verified current values, constraints and source matches, but did not refresh all live accession sources, re-establish historical jurisdiction, rerun geographic holdout fitting or recreate numerical imputation experiments. One source period remains unavailable and the raw export extraction date remains undocumented. Those limits remain visible as warnings, not marked resolved.


## Appendix A. Compact grouped data dictionary

Types are the explicit reload types from documentation/csv_schema.json, not spreadsheet guesses. Blank denotes numeric/metadata missingness; geography additionally uses Unkown. Not Applicable is an explicit retained source label. Flags are nonmissing booleans. Source class strings, reviewed classes and safe analysis classes have distinct purposes.


### Scientific variables and sampling context

Table 35. Dictionary: scientific variables and sampling context

| Field | Reload type | Meaning |
| --- | --- | --- |
| latitude | Float64 | WGS84 latitude in degrees |
| longitude | Float64 | WGS84 longitude in degrees |
| ocean_bottom_depth_m | Float64 | reported depth of seafloor below water surface, metres |
| water_sample_depth_m | Float64 | reported water sampling depth, metres; zero denotes surface |
| sediment_sample_depth_m | Float64 | reported depth/thickness of sediment sampled, metres |
| mesh_size_mm | Float64 | reported sampling mesh size in millimetres; no guessed unit correction |
| transect_number | Int64 | positive integer source transect identifier; not an amount to average |
| sampling_point_on_beach | Int64 | positive integer source sampling position within beach study |
| volunteers_number | Int64 | reported positive integer volunteer count for Nurdle Patrol effort |
| collecting_time_min | Float64 | positive collection duration in minutes; reported zero cleared with audit |
| standardized_nurdle_amount | Float64 | reported standardized nurdle count per 10 minutes; retain without recalculation |
| microplastics_measurement | Float64 | reported concentration in unit; missing for Nurdle Patrol |
| marine_setting | string | source environment: Ocean water, Beach, Ocean sediment, or Nurdle Patrol |
| sampling_method | string | source collection instrument or method; method differences retained |
| unit | string | standardized label for the reported measurement system; no numerical conversion |

Source: documentation/data_dictionary.csv; documentation/csv_schema.json


### Identifiers

Table 36. Dictionary: identifiers

| Field | Reload type | Meaning |
| --- | --- | --- |
| sample_id | string | unique string record key; leading zeros preserved |
| ncei_accession_number | string | source accession string, as supplied; no numeric conversion or inferred padding |

Source: documentation/data_dictionary.csv; documentation/csv_schema.json


### Source and temporal/geographic metadata

Table 37. Dictionary: source and temporal/geographic metadata

| Field | Reload type | Meaning |
| --- | --- | --- |
| sample_date | datetime64[ns] | full source timestamp, parsed without timezone conversion |
| sample_year | Int64 | nullable integer year from full sample_date |
| sample_month | Int64 | nullable integer month from full sample_date |
| sample_day | Int64 | nullable integer day of month from full sample_date |
| sample_time | string | HH:MM:SS source timestamp component; distinct from duration |
| ocean | string | reported ocean basin, or validated exact-coordinate inference; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| region | string | reported marine region or sea; vocabulary includes coastal waters and sanctuaries; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| subregion | string | reported marine subregion; sparse and not inferred from names alone; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| country | string | reported country or territory associated with the site; not equivalent to EEZ jurisdiction; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| state | string | reported state/province; explicit Not Applicable retained; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| beach_location | string | reported site/beach label; coarse coordinates may represent multiple named sites; Unkown means Unknown/unresolved, not United Kingdom; Not Applicable remains explicit |
| short_reference | string | source abbreviated scientific citation; retained |
| long_reference | string | source full scientific citation; retained without guessed character repairs |
| doi | string | source DOI link; retained |
| organization | string | source reporting/collecting organization |
| keywords | string | source dataset/site/vessel keywords; retained as text |
| ncei_accession_link | string | source NCEI metadata landing-page URL |
| concentration_class | string | source class with explicitly evidence-backed corrections; original cells and sources are in classification_corrections.csv; not automatically safe for class summaries |
| concentration_class_range | string | source range with explicitly evidence-backed corrections; overlapping published endpoints remain unresolved and withheld in class_range_for_analysis |
| source_concentration_class | string | unchanged source class before evidence-backed corrections |
| source_concentration_class_range | string | unchanged source class range before evidence-backed corrections |
| class_for_analysis | string | safe class label; missing when class_summary_eligible is false; source/verified class remains in concentration_class |
| class_range_for_analysis | string | safe class range; missing for unresolved class assignments |

Source: documentation/data_dictionary.csv; documentation/csv_schema.json


### Statuses and quality-review flags

Table 38. Dictionary: statuses and quality-review flags

| Field | Reload type | Meaning |
| --- | --- | --- |
| classification_corrected_flag | boolean | source class/range corrected using verified BODC zero observations or NOAA strict upper-endpoint definitions; see classification_corrections.csv |
| classification_status | string | reported/corrected assignment, unresolved shared endpoint, or unverified source-to-portal unit conversion; corrected flag remains independent |
| classification_review_flag | boolean | class assignment withheld because boundary meaning or source-unit conversion remains unresolved |
| ocean_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| region_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| subregion_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| country_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| state_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| beach_location_status | string | originally_recorded / exact_coordinate_fill / verified_reference_fill / candidate_only / ambiguous / unknown / not_applicable; candidates/ambiguous values remain Unkown |
| geography_inferred_flag | boolean | one or more originally missing geography labels filled from validated exact-coordinate donors |
| geography_unknown_flag | boolean | true if any geographic field is Unkown, the project Unknown marker |
| collecting_time_min_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| mesh_size_mm_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| water_sample_depth_m_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| sediment_sample_depth_m_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| ocean_bottom_depth_m_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| volunteers_number_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| microplastics_measurement_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| standardized_nurdle_amount_status | string | observed / unknown / structural_not_applicable / invalid_cleared / imputed; inferred physical inapplicability only for documented settings/methods |
| numeric_imputed_flag | boolean | true if any numeric estimate was actually applied; candidate estimates do not set this flag |
| invalid_value_flag | boolean | at least one invalid numeric cell cleared; see invalid_value_corrections.csv |
| depth_review_flag | boolean | water sampling depth exceeds reported bottom depth; values retained |
| outlier_review_flag | boolean | upper log1p IQR candidate within setting/unit/method/study; value retained |
| outlier_assessment | string | outlier assessment eligibility and method |
| source_text_review_flag | boolean | ambiguous geographic text, numeric-only beach label, or possible damaged source text; retained for review |
| classification_boundary_ambiguous_flag | boolean | overlapping published ranges; not resolved; exclude class summaries |
| possible_replicate_flag | boolean | repeated scientific attributes, distinct IDs; retained without proof of duplication |
| date_validation_status | string | within/outside cached NCEI metadata period or period unavailable; extraction date undocumented |
| date_review_flag | boolean | date outside metadata period or source period unavailable; do not invent correction |
| measurement_unit_review_flag | boolean | source metadata unit differs from portal unit; conversion unverified; numeric and class eligibility false |
| numerical_source_review_flag | boolean | source/protocol review candidate; retained; no automatic correction or capping |

Source: documentation/data_dictionary.csv; documentation/csv_schema.json


### Analysis eligibility

Table 39. Dictionary: analysis eligibility

| Field | Reload type | Meaning |
| --- | --- | --- |
| class_summary_eligible | boolean | one matching published class and verified retained label, with no unresolved source-to-portal unit conversion |
| numeric_summary_eligible | boolean | observed nonnegative amount with no flagged unverified source-to-portal unit conversion; setting/study/protocol compatibility still required |
| named_beach_summary_eligible | boolean | recorded non-Unknown beach label excluding known numeric-only labels; not external certification of every beach name |
| effort_summary_eligible | boolean | Nurdle Patrol has positive known duration and volunteer count; no rejected duration estimate is applied |

Source: documentation/data_dictionary.csv; documentation/csv_schema.json


## Appendix B. Affected columns and complete export selection

Table 40. Transformation and affected-field summary

| Section | Operation | Implementation cell |
| --- | --- | --- |
| 3.1 | Column-name standardization | 7 |
| 3.2 | Whitespace, hidden characters and missing tokens | 7 |
| 3.3 | Reviewed category aliases and unit-label standardization | 7 |
| 3.4 | Identifier strings and numeric type conversion | 11 |
| 3.5 | Numerical missingness and structural inapplicability | 13 |
| 3.6 | Invalid zero-minute collection durations | 15 |
| 3.7 | Supported geographic recovery and Unkown markers | 19 |
| 3.8 | Evidence-backed damaged author-name repairs | 7 |
| 3.9 | Source-backed classification corrections | 17 |
| 3.10 | Original, reviewed and analysis classifications | 17 |
| 3.11 | Ambiguous class boundaries and class exclusions | 17 |
| 3.12 | Measurement-unit uncertainty and analysis eligibility | 25 |
| 3.13 | Dates, convenience components and study-period review | 23 |
| 3.14 | Duplicate investigation and possible-replicate retention | 9 |
| 3.15 | Outlier screening and retention | 21 |
| 3.16 | Archived redundant GIS/export attributes | 11 |
| 3.17 | Visualization and support column selection | 25 |
| 3.18 | Eligibility flags and unresolved source labels | 25 |

Source: Ocean_Microplastics_Cleaning_Simple.ipynb

Table 41. Complete visualization column selection in saved order

| Position | Visualization field | In support too? |
| --- | --- | --- |
| 1 | sample_id | join key only |
| 2 | sample_year | no |
| 3 | sample_month | no |
| 4 | sample_day | no |
| 5 | sample_time | no |
| 6 | latitude | no |
| 7 | longitude | no |
| 8 | ocean | no |
| 9 | region | no |
| 10 | country | no |
| 11 | state | no |
| 12 | beach_location | no |
| 13 | marine_setting | no |
| 14 | sampling_method | no |
| 15 | mesh_size_mm | no |
| 16 | ocean_bottom_depth_m | no |
| 17 | water_sample_depth_m | no |
| 18 | sediment_sample_depth_m | no |
| 19 | volunteers_number | no |
| 20 | collecting_time_min | no |
| 21 | standardized_nurdle_amount | no |
| 22 | microplastics_measurement | no |
| 23 | unit | no |
| 24 | class_for_analysis | no |
| 25 | class_range_for_analysis | no |
| 26 | ncei_accession_number | no |
| 27 | short_reference | no |
| 28 | numeric_summary_eligible | no |
| 29 | class_summary_eligible | no |
| 30 | named_beach_summary_eligible | no |
| 31 | effort_summary_eligible | no |
| 32 | outlier_review_flag | no |
| 33 | geography_inferred_flag | no |
| 34 | geography_unknown_flag | no |

Source: data/visualization_data.csv

Table 42. Complete support column selection in saved order

| Position | Support field |
| --- | --- |
| 1 | sample_id |
| 2 | sample_date |
| 3 | subregion |
| 4 | transect_number |
| 5 | sampling_point_on_beach |
| 6 | concentration_class_range |
| 7 | concentration_class |
| 8 | long_reference |
| 9 | doi |
| 10 | organization |
| 11 | keywords |
| 12 | ncei_accession_link |
| 13 | classification_corrected_flag |
| 14 | classification_status |
| 15 | classification_review_flag |
| 16 | ocean_status |
| 17 | region_status |
| 18 | subregion_status |
| 19 | country_status |
| 20 | state_status |
| 21 | beach_location_status |
| 22 | collecting_time_min_status |
| 23 | mesh_size_mm_status |
| 24 | water_sample_depth_m_status |
| 25 | sediment_sample_depth_m_status |
| 26 | ocean_bottom_depth_m_status |
| 27 | volunteers_number_status |
| 28 | microplastics_measurement_status |
| 29 | standardized_nurdle_amount_status |
| 30 | numeric_imputed_flag |
| 31 | invalid_value_flag |
| 32 | depth_review_flag |
| 33 | outlier_assessment |
| 34 | source_text_review_flag |
| 35 | source_concentration_class |
| 36 | source_concentration_class_range |
| 37 | classification_boundary_ambiguous_flag |
| 38 | possible_replicate_flag |
| 39 | date_validation_status |
| 40 | date_review_flag |
| 41 | measurement_unit_review_flag |
| 42 | numerical_source_review_flag |

Source: data/visualization_support.csv

Table 43. All source-column missing counts; no marker is counted as recovered information

| Source field after rename | Raw blanks | Raw % | Master blanks | Unkown |
| --- | --- | --- | --- | --- |
| sample_id | 0 | 0.00 | 0 | - |
| sample_date | 0 | 0.00 | 0 | - |
| latitude | 0 | 0.00 | 0 | - |
| longitude | 0 | 0.00 | 0 | - |
| ocean | 1389 | 4.78 | 0 | 1387 |
| region | 15766 | 54.23 | 0 | 15766 |
| subregion | 27232 | 93.66 | 0 | 27232 |
| country | 17391 | 59.81 | 0 | 17391 |
| state | 18813 | 64.71 | 0 | 18800 |
| beach_location | 18111 | 62.29 | 0 | 18111 |
| marine_setting | 0 | 0.00 | 0 | - |
| ocean_bottom_depth_m | 28743 | 98.86 | 28743 | - |
| water_sample_depth_m | 12141 | 41.76 | 12141 | - |
| sediment_sample_depth_m | 28395 | 97.66 | 28395 | - |
| sampling_method | 0 | 0.00 | 0 | - |
| mesh_size_mm | 10662 | 36.67 | 10662 | - |
| transect_number | 28777 | 98.98 | 28777 | - |
| sampling_point_on_beach | 28515 | 98.07 | 28515 | - |
| volunteers_number | 18460 | 63.49 | 18460 | - |
| collecting_time_min | 18460 | 63.49 | 18466 | - |
| standardized_nurdle_amount | 18460 | 63.49 | 18460 | - |
| microplastics_measurement | 10615 | 36.51 | 10615 | - |
| unit | 0 | 0.00 | 0 | - |
| concentration_class_range | 0 | 0.00 | 0 | - |
| concentration_class | 0 | 0.00 | 0 | - |
| short_reference | 0 | 0.00 | 0 | - |
| long_reference | 0 | 0.00 | 0 | - |
| doi | 0 | 0.00 | 0 | - |
| organization | 0 | 0.00 | 0 | - |
| keywords | 1400 | 4.82 | 1400 | - |
| ncei_accession_number | 0 | 0.00 | 0 | - |
| ncei_accession_link | 0 | 0.00 | 0 | - |
| object_id | 0 | 0.00 | archived | - |
| global_id | 0 | 0.00 | archived | - |
| x | 7 | 0.02 | archived | - |
| y | 7 | 0.02 | archived | - |

Source: data/original_data.csv; data/ocean_microplastics_cleaned.csv


## Appendix C. Evidence index

Each transformation image is a tightly rendered excerpt of actual implementation code plus a read-only comparison from saved source/output files. It is labelled Rendered code/output excerpt and is not a screenshot of a newly executed cleaning cell. Selectable code is printed alongside it. Physical notebook cell references use one-based positions in the current saved notebook; execution numbers are recorded separately. Display-only line wrapping does not change the stored code excerpt.

| Item | Evidence and source |
| --- | --- |
| Table 1 | Files and roles; data/original_data.csv; data/ocean_microplastics_cleaned.csv; data/visualization_data.csv; data/visualization_support.csv |
| Table 2 | Distinct measurement systems; data/ocean_microplastics_cleaned.csv |
| Table 3 | Selected field missingness; blank and unknown-marker counts are distinct; data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/missing_value_decisions.csv |
| Table 4 | Current issue flags count rows independently; do not sum this table; data/ocean_microplastics_cleaned.csv |
| Table 5 | Before and after: column-name standardization; documentation/header_mapping.csv; data/original_data.csv |
| Figure 1 | Column-name standardization - rendered code/output excerpt; documentation/header_mapping.csv; data/original_data.csv; Simple notebook cell 7; assets\figure_01_operation_01.png |
| Table 6 | Before and after: whitespace, hidden characters and missing tokens; data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/hidden_text_review.csv; audit/cell_change_audit.csv |
| Figure 2 | Whitespace, hidden characters and missing tokens - rendered code/output excerpt; data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/hidden_text_review.csv; audit/cell_change_audit.csv; Simple notebook cell 7; assets\figure_02_operation_02.png |
| Table 7 | Before and after: reviewed category aliases and unit-label standardization; audit/category_changes.csv; audit/sampling_method_review.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv |
| Figure 3 | Reviewed category aliases and unit-label standardization - rendered code/output excerpt; audit/category_changes.csv; audit/sampling_method_review.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Simple notebook cell 7; assets\figure_03_operation_03.png |
| Table 8 | Before and after: identifier strings and numeric type conversion; data/original_data.csv; documentation/csv_schema.json; scripts/cleaned_data.py |
| Figure 4 | Identifier strings and numeric type conversion - rendered code/output excerpt; data/original_data.csv; documentation/csv_schema.json; scripts/cleaned_data.py; Simple notebook cell 11; assets\figure_04_operation_04.png |
| Table 9 | Before and after: numerical missingness and structural inapplicability; documentation/missing_value_decisions.csv; documentation/imputation_target_coverage.csv; audit/imputation_log.csv; data/ocean_microplastics_cleaned.csv |
| Figure 5 | Numerical missingness and structural inapplicability - rendered code/output excerpt; documentation/missing_value_decisions.csv; documentation/imputation_target_coverage.csv; audit/imputation_log.csv; data/ocean_microplastics_cleaned.csv; Simple notebook cell 13; assets\figure_05_operation_05.png |
| Table 10 | Before and after: invalid zero-minute collection durations; audit/invalid_value_corrections.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486 |
| Figure 6 | Invalid zero-minute collection durations - rendered code/output excerpt; audit/invalid_value_corrections.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486; Simple notebook cell 15; assets\figure_06_operation_06.png |
| Table 11 | Before and after: supported geographic recovery and unkown markers; audit/geographic_fill_log.csv; audit/geographic_donors.csv; audit/geographic_conflicts.csv; audit/geographic_candidates.csv; documentation/geographic_holdout_summary.csv; reference_data/reference_sources.md |
| Figure 7 | Supported geographic recovery and Unkown markers - rendered code/output excerpt; audit/geographic_fill_log.csv; audit/geographic_donors.csv; audit/geographic_conflicts.csv; audit/geographic_candidates.csv; documentation/geographic_holdout_summary.csv; reference_data/reference_sources.md; Simple notebook cell 19; assets\figure_07_operation_07.png |
| Table 12 | Saved geographic holdout evidence illustrating accepted and rejected fill contexts; documentation/geographic_holdout_summary.csv |
| Table 13 | Before and after: evidence-backed damaged author-name repairs; audit/reviewed_text_corrections.csv; audit/cell_change_audit.csv; reference_data/source_verification/cleaning_review_sources.json; https://api.crossref.org/works/10.1038/s41598-021-85939-3; https://api.crossref.org/works/10.1007/s11270-021-05323-9 |
| Figure 8 | Evidence-backed damaged author-name repairs - rendered code/output excerpt; audit/reviewed_text_corrections.csv; audit/cell_change_audit.csv; reference_data/source_verification/cleaning_review_sources.json; https://api.crossref.org/works/10.1038/s41598-021-85939-3; https://api.crossref.org/works/10.1007/s11270-021-05323-9; Simple notebook cell 7; assets\figure_08_operation_08.png |
| Table 14 | Before and after: source-backed classification corrections; audit/classification_corrections.csv; audit/source_verification_results.csv; audit/source_verification_matches.csv; reference_data/source_verification/bodc_original_dataset.zip; https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3; https://www.ncei.noaa.gov/products/microplastics/help |
| Figure 9 | Source-backed classification corrections - rendered code/output excerpt; audit/classification_corrections.csv; audit/source_verification_results.csv; audit/source_verification_matches.csv; reference_data/source_verification/bodc_original_dataset.zip; https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3; https://www.ncei.noaa.gov/products/microplastics/help; Simple notebook cell 17; assets\figure_09_operation_09.png |
| Table 15 | Before and after: original, reviewed and analysis classifications; data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/data_dictionary.csv |
| Figure 10 | Original, reviewed and analysis classifications - rendered code/output excerpt; data/original_data.csv; data/ocean_microplastics_cleaned.csv; documentation/data_dictionary.csv; Simple notebook cell 17; assets\figure_10_operation_10.png |
| Table 16 | Before and after: ambiguous class boundaries and class exclusions; documentation/classification_policy.csv; audit/classification_decisions.csv; reference_data/source_verification/probe_4.txt; data/ocean_microplastics_cleaned.csv |
| Figure 11 | Ambiguous class boundaries and class exclusions - rendered code/output excerpt; documentation/classification_policy.csv; audit/classification_decisions.csv; reference_data/source_verification/probe_4.txt; data/ocean_microplastics_cleaned.csv; Simple notebook cell 17; assets\figure_11_operation_11.png |
| Table 17 | Before and after: measurement-unit uncertainty and analysis eligibility; audit/measurement_unit_review.csv; reference_data/source_verification/cleaning_review_sources.json; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0278059; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519 |
| Figure 12 | Measurement-unit uncertainty and analysis eligibility - rendered code/output excerpt; audit/measurement_unit_review.csv; reference_data/source_verification/cleaning_review_sources.json; data/ocean_microplastics_cleaned.csv; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0278059; https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519; Simple notebook cell 25; assets\figure_12_operation_12.png |
| Table 18 | Before and after: dates, convenience components and study-period review; documentation/source_study_periods.csv; documentation/clock_time_frequencies.csv; audit/date_parse_failures.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv |
| Figure 13 | Dates, convenience components and study-period review - rendered code/output excerpt; documentation/source_study_periods.csv; documentation/clock_time_frequencies.csv; audit/date_parse_failures.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Simple notebook cell 23; assets\figure_13_operation_13.png |
| Table 19 | Before and after: duplicate investigation and possible-replicate retention; audit/repeated_measurement_review.csv; audit/duplicate_records.csv; audit/excluded_records.csv; data/original_data.csv |
| Figure 14 | Duplicate investigation and possible-replicate retention - rendered code/output excerpt; audit/repeated_measurement_review.csv; audit/duplicate_records.csv; audit/excluded_records.csv; data/original_data.csv; Simple notebook cell 9; assets\figure_14_operation_14.png |
| Table 20 | Before and after: outlier screening and retention; audit/outlier_group_report.csv; audit/review_queue.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv |
| Figure 15 | Outlier screening and retention - rendered code/output excerpt; audit/outlier_group_report.csv; audit/review_queue.csv; data/original_data.csv; data/ocean_microplastics_cleaned.csv; Simple notebook cell 21; assets\figure_15_operation_15.png |
| Table 21 | Before and after: archived redundant gis/export attributes; audit/removed_columns_provenance.csv; audit/projection_verification.csv; documentation/column_decisions.csv |
| Figure 16 | Archived redundant GIS/export attributes - rendered code/output excerpt; audit/removed_columns_provenance.csv; audit/projection_verification.csv; documentation/column_decisions.csv; Simple notebook cell 11; assets\figure_16_operation_16.png |
| Table 22 | Before and after: visualization and support column selection; data/visualization_data.csv; data/visualization_support.csv; documentation/csv_schema.json |
| Figure 17 | Visualization and support column selection - rendered code/output excerpt; data/visualization_data.csv; data/visualization_support.csv; documentation/csv_schema.json; Simple notebook cell 25; assets\figure_17_operation_17.png |
| Table 23 | Before and after: eligibility flags and unresolved source labels; audit/geographic_label_review.csv; audit/review_queue.csv; documentation/analysis_eligibility_counts.csv; scripts/cleaned_data.py |
| Figure 18 | Eligibility flags and unresolved source labels - rendered code/output excerpt; audit/geographic_label_review.csv; audit/review_queue.csv; documentation/analysis_eligibility_counts.csv; scripts/cleaned_data.py; Simple notebook cell 25; assets\figure_18_operation_18.png |
| Table 24 | Evaluated methods and original-donor requirements; documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18 |
| Table 25 | Saved collection-duration holdout errors; predictions are candidates only; documentation/imputation_evaluation.csv |
| Table 26 | Collection-duration donor support and range; documentation/imputation_evaluation.csv |
| Table 27 | Actual missing-target support and applied estimates; documentation/imputation_target_coverage.csv |
| Table 28 | Recorded design-parameter error/spread tolerances; documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18 |
| Table 29 | Beach mesh, held-out locations: observed prediction performance is not target support; documentation/imputation_evaluation.csv |
| Table 30 | Saved evidence versus checks performed for this report; reports/assets/read_only_checks.json; documentation/reproducibility.json; documentation/validation_results.csv |
| Table 31 | Read-only verification results (part 1); reports/assets/read_only_checks.json |
| Table 32 | Read-only verification results (part 2); reports/assets/read_only_checks.json |
| Table 33 | Read-only verification results (part 3); reports/assets/read_only_checks.json |
| Table 34 | Unresolved counts and the distinction between warnings and confirmed errors; data/ocean_microplastics_cleaned.csv; audit/review_queue.csv |
| Table 35 | Dictionary: scientific variables and sampling context; documentation/data_dictionary.csv; documentation/csv_schema.json |
| Table 36 | Dictionary: identifiers; documentation/data_dictionary.csv; documentation/csv_schema.json |
| Table 37 | Dictionary: source and temporal/geographic metadata; documentation/data_dictionary.csv; documentation/csv_schema.json |
| Table 38 | Dictionary: statuses and quality-review flags; documentation/data_dictionary.csv; documentation/csv_schema.json |
| Table 39 | Dictionary: analysis eligibility; documentation/data_dictionary.csv; documentation/csv_schema.json |
| Table 40 | Transformation and affected-field summary; Ocean_Microplastics_Cleaning_Simple.ipynb |
| Table 41 | Complete visualization column selection in saved order; data/visualization_data.csv |
| Table 42 | Complete support column selection in saved order; data/visualization_support.csv |
| Table 43 | All source-column missing counts; no marker is counted as recovered information; data/original_data.csv; data/ocean_microplastics_cleaned.csv |


## Appendix D. Sources and provenance

Repository evidence is primary for the implemented decisions and current counts. Authoritative source links below identify the cached documentation behind those decisions. They are not a claim that every linked live page was freshly downloaded for this report.

NOAA NCEI Marine Microplastics collection. Dataset context; accession-specific citations remain in master metadata.

Evidence reference: https://www.ncei.noaa.gov/products/microplastics

NOAA setting-dependent classification help. Archived definition text in reference_data/source_verification/probe_4.txt; modern interface vocabulary may differ.

Evidence reference: https://www.ncei.noaa.gov/products/microplastics/help

Botterell original beach dataset, BODC version 1. Cached original subsample ZIP and metadata; UK Open Government Licence v3 recorded in the source manifest.

Evidence reference: https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3

Alfaro-Núñez et al. publisher-deposited authors. Cached author-family metadata verifies two damaged surname hyphens.

Evidence reference: https://api.crossref.org/works/10.1038/s41598-021-85939-3

Mistri et al. publisher-deposited authors. Cached metadata verifies Orlando-Bonaca.

Evidence reference: https://api.crossref.org/works/10.1007/s11270-021-05323-9

Nurdle Patrol accession 0259486. Recommended protocol is not a measurement of actual elapsed duration.

Evidence reference: https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486

NCEI accession-period and study-unit metadata. All accession URLs and retrieved periods are in source_study_periods.csv; relevant source descriptions are cached in cleaning_review_sources.json.

Evidence reference: https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519

Natural Earth admin-0 countries. v5.1.1 reference is public-domain review evidence only. No boundary fill is applied.

Evidence reference: https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/

Original geographic reference inventory. Documents coastline generalization, boundary/dispute/antimeridian limitations and unused marine/administrative/gazetteer options.

Evidence reference: reference_data/reference_sources.md

Raw-file SHA256: 25b0132849b9a3823699cfc018b2abd5b6a29b19ad21bd53c326f2176f1b36d4. A report-only input hash manifest is stored in assets/input_sha256.json. All pre-existing protected data, notebooks, decisions, caches, evidence and scripts are checked for byte identity after report generation. New report assets and generation code are confined to reports/.

