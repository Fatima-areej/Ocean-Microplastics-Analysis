# Section 2: Data Preparation & Cleaning

This report preserves the original detailed workflow sequence. The current streamlined notebooks use descriptive headings and reuse unchanged, previously verified geographic/imputation evidence; old numbered cell references and PNGs describe the earlier execution. It covers preparation/cleaning only; no downstream project analysis is performed.
Original input: data/original_data.csv. SHA256: `25b0132849b9a3823699cfc018b2abd5b6a29b19ad21bd53c326f2176f1b36d4`. All 29,075 source rows and 36 columns were read before selecting cleaning rules.
The earlier workspace input original_dataset.csv remains unchanged; original_data.csv is its byte-identical copy. The notebook now reads the requested original_data.csv path directly.
Dependencies were installed with `%pip install -q --disable-pip-version-check -r requirements.txt` in the active notebook kernel, then their versions were recorded.
Python: 3.14.6. Package versions: documentation/environment_versions.json; requirements.txt pins the tested versions.
The single master output is data/ocean_microplastics_cleaned.csv. Audit, candidate and evidence tables are not alternative master datasets.


## 1. Load and understand the complete dataset

### Inspection and actual findings

Inspected all source headings, their meanings, deliberate string input types, every value frequency, blank counts/percentages, numeric ranges/distributions, settings, methods, units, record IDs, duplicates and empty/constant columns. CSV has no intrinsic typed schema; numeric conversion is deferred until inspection is complete.

Actual shape: 29,075 rows x 36 columns. Header style: original human-readable names. Empty columns: 0; constant columns: 0. Fully identical source rows: 0; repeated sample-ID rows: 0. No imported index column exists. Settings: {'Ocean water': 16987, 'Nurdle Patrol': 10615, 'Beach': 893, 'Ocean sediment': 580}.

### Rule and justification

Read the entire file as strings without automatic NA interpretation. Preserve sample IDs, accession strings and all export identifiers; no inferred padding is added.

String-first loading protects leading zeros and distinguishes explicit tokens from true blanks. Complete evidence is exported rather than dumped into the notebook.

### Executed changes and before/after evidence

No source cells changed during inspection. initial_schema.csv records every column and missing percentage; numeric_summary_before.csv and source_value_frequencies.csv cover every numeric field and source label. sampling_systems_before.csv records actual setting/method/unit combinations. data_dictionary.csv documents field meanings and final types.

```csv
original_column,input_dtype,missing_before,missing_pct_before
Unique ID,string,0,0.0
Sample Date,string,0,0.0
Latitude (degree),string,0,0.0
Longitude (degree),string,0,0.0
Ocean,string,1389,4.777300085984523
Region,string,15766,54.22527944969905
Subregion,string,27232,93.66122098022356
Country,string,17391,59.814273430782464
```

### Unresolved issues and code reference

Missing entries do not, by themselves, establish structural inapplicability. Source definitions and the field/method context are considered later.

Notebook heading 1; documentation/initial_schema.csv; audit/source_value_frequencies.csv.

```python
raw = pd.read_csv(input_path, dtype='string', keep_default_na=False)
```


## 2. Standardize headers, text, categories and units

### Inspection and actual findings

Inspected category variants, whitespace, explicit unknown tokens, unit labels, and context for each proposed alias. Coordinates and marine-region context were checked for country misspellings.

34 of 36 headings needed renaming. Executed text normalization changed 13,972 source cells, including trimming, internal category whitespace and reviewed aliases. category_changes.csv contains 356 actual original/replacement mappings affecting 13,314 category cells. Existing Unkown labels before marker assignment: 0. No unsupported capitalization recoding was needed.

### Rule and justification

Apply the visible country/region/unit dictionaries; trim all text and collapse category whitespace. Explicit unknown tokens become missing. Preserve Not Applicable. Standardize unit labels only; never rescale the numeric measurements.

USA has an existing United States counterpart; Columbia coordinates are on the Colombian Caribbean coast; Guatamala is on the Guatemalan Pacific coast; Saudia Arabia is on the Saudi Red Sea coast; Cayman Island is in the Cayman group. Eastern China Sea and Barentsz Sea have clear existing vocabulary counterparts. Chagos trailing whitespace is trimmed. Ambiguous country scope and uncertain text spellings are retained for review.

### Executed changes and before/after evidence

Header mapping is exported to documentation/header_mapping.csv. Every reviewed label correction and whitespace variant has an affected count. No pre-existing Unkown marker required replacement; the existing United Kingdom country labels remain unchanged. All geographic blanks are still missing at this stage.

```csv
mapping,original_label,replacement_label,affected_record_count
region,Barentsz Sea,Barents Sea,15
region,Eastern China Sea,East China Sea,84
region,The Coastal Waters of Southeast Alaska and British Columbia,Coastal Waters of Southeast Alaska and British Columbia,121
country,Cayman Island,Cayman Islands,1
country,Chagos Archipelago ,Chagos Archipelago,1
country,Columbia,Colombia,14
country,Guatamala,Guatemala,1
country,Saudia Arabia,Saudi Arabia,4
```

### Unresolved issues and code reference

Names such as Trinidad and Ascension are not expanded to a different political scope. Embedded question marks or text damage are review issues, not guessed corrections.

Notebook heading 2; audit/category_changes.csv; audit/existing_unknown_marker_check.csv; header_changes.png.

```python
reviewed_corrections['country'] = {'USA': 'United States', 'Columbia': 'Colombia', 'Guatamala': 'Guatemala', 'Saudia Arabia': 'Saudi Arabia', 'Cayman Island': 'Cayman Islands', 'USA Virgin Islands': 'US Virgin Islands'}
```


## 3. Correct types and decompose sample_date

### Inspection and actual findings

Inspected every observed timestamp pattern and numeric field. Identifiers are excluded from numeric parsing. Source timestamp precision is whole seconds.

All dates follow month/day/year plus a 12-hour clock. Failed date parses: 0; failed numeric parses: 0. Date range: 1972-04-25 05:00:00 to 2026-04-28 05:00:00. Clock-time counts: [{'sample_time': '05:00:00', 'records': 18626}, {'sample_time': '06:00:00', 'records': 10449}].

### Rule and justification

Parse the actual source format explicitly. Retain full naive sample_date and derive nullable integer year/month/day plus HH:MM:SS sample_time. Convert numeric fields by meaning; integer counts are checked before their final nullable-integer conversion.

Date parts are intentional conveniences, not redundant attributes to discard. sample_time is the supplied clock time, whereas collecting_time_min is duration. Concentration at 05:00 and 06:00 suggests a possible source/export date convention; there is no evidence to invent timezone or actual collection-clock semantics.

### Executed changes and before/after evidence

29,075 timestamps parsed and 116,300 convenience-field cells created. No numeric measurements were changed by type conversion; representation differences are traceable in cell_change_audit.csv.

```csv
sample_id,original_date,sample_date,sample_year,sample_month,sample_day,sample_time
0211007-0000201,10/18/1991 5:00:00 AM,1991-10-18 05:00:00,1991,10,18,05:00:00
0211007-0000202,10/18/1991 5:00:00 AM,1991-10-18 05:00:00,1991,10,18,05:00:00
0211007-0000203,10/18/1991 5:00:00 AM,1991-10-18 05:00:00,1991,10,18,05:00:00
0211007-0000204,10/19/1991 5:00:00 AM,1991-10-19 05:00:00,1991,10,19,05:00:00
0211007-0000205,10/19/1991 5:00:00 AM,1991-10-19 05:00:00,1991,10,19,05:00:00
```

### Unresolved issues and code reference

Timezone and clock-time meaning remain unverified. No UTC conversion is made. Full component reconstruction is asserted in stage 10.

Notebook heading 3; date_formats.csv; clock_time_frequencies.csv; audit/date_parse_failures.csv and numeric_parse_failures.csv.

```python
parsed_dates = pd.to_datetime(clean.sample_date, format='%m/%d/%Y %I:%M:%S %p', errors='coerce')
clean['sample_year'] = parsed_dates.dt.year.astype('Int64')
clean['sample_time'] = parsed_dates.dt.strftime('%H:%M:%S').astype('string')
```


## 4. Check duplicate records and repeated measurements

### Inspection and actual findings

Compared all source columns for fully identical rows, checked sample-ID conflicts, and inspected repetitions of date, coordinate, setting, method, unit and reported measurement fields.

Fully identical duplicate rows removed: 0. Repeated sample-ID rows: 0. 1,421 rows share the inspected scientific attributes with another record but have independent source IDs.

### Rule and justification

Only fully identical source rows are eligible for removal; conflicting IDs would require source investigation. Retain legitimate independent observations sharing scientific attributes.

Multiple particles, replicates or repeated site visits can produce equal values. GIS/export IDs and sample IDs must not be ignored to manufacture a duplicate-removal count.

### Executed changes and before/after evidence

29,075 input rows - 0 removed = 29,075 retained. duplicate_records.csv is a correctly empty, headered audit because no accidental duplicates were found. repeated_measurement_review.csv labels the repeated scientific records as retained.

```csv
source_rows,removed_identical_rows,conflicting_ID_rows,retained_repeated_measurement_rows,retained_rows
29075,0,0,1421,29075
```

### Unresolved issues and code reference

There is no genuine duplicate-removal before/after record to display; the executed count table shows the no-removal result.

Notebook heading 4; audit/duplicate_records.csv; audit/repeated_measurement_review.csv.

```python
duplicate_mask = raw.duplicated(keep='first')
clean = clean.loc[~duplicate_mask].copy()
```


## 4b. Authoritative source verification and record disposition

The historical pre-verification audits/reports/evidence are archived under historical_pre_verification/ and describe the prior pipeline. Affected retained CSV outputs are regenerated; prior PNGs and unchanged evaluations retain their earlier provenance.

The original BODC dataset (DOI 10.5285/2d63df35-b445-7964-e063-55d1a68be8a3, version 1, UK Open Government Licence v3) was obtained through its public download flow. Cached ZIP and metadata hashes are pinned in reference_data/source_verification/verified_cache_manifest.json. Normal reruns use this cache offline.

Exact coordinates, the same calendar date, country and reviewed shoreline names match the two questioned source records to Jekyll Island and Joao Barrosa. Each has ten subsamples, all with zero plastic counts and positive sand volumes; their reported beach totals and averages are also zero. Zero is therefore verified, not assumed missing. NOAA's published Beach definition places zero in Very Low (0–100), so both records are retained and only their erroneous class/range labels are corrected. No concentration is changed.

NOAA's strict Very High bounds for Beach, sediment and Nurdle Patrol exclude equality. The six questioned upper-bound records therefore belong to the published High ranges: 30000–40000, 150–200 or 40–200 respectively. Their numeric values remain unchanged. No > sign is silently rewritten as >=. Every original/corrected class/range cell, source URL and reason is in classification_corrections.csv.

Other published interior endpoints overlap. These unresolved shared endpoints are flagged, their reported labels remain preserved, and class_for_analysis/class_range_for_analysis are missing. Flagging does not resolve those cases; class_summary_eligible excludes them from affected summaries. Numeric analysis can still use valid measurements.


```csv
sample_id,matched_subsamples,total_plastic_count,verification_outcome,record_decision
0308031-0000061,10,0,zero_verified,retain and correct classification
0308031-0000062,10,0,zero_verified,retain and correct classification
```

```csv
sample_id,field,original_value,corrected_value
0308031-0000061,concentration_class,Very High,Very Low
0308031-0000061,concentration_class_range,>40000,0-100
0308031-0000062,concentration_class,Very High,Very Low
0308031-0000062,concentration_class_range,>40000,0-100
0278059-0000008,concentration_class,Very High,High
0278059-0000008,concentration_class_range,>40000,30000-40000
0259486-0002008,concentration_class,Very High,High
0259486-0002008,concentration_class_range,>200,40-200
0259486-0003305,concentration_class,Very High,High
0259486-0003305,concentration_class_range,>200,40-200
0259486-0004868,concentration_class,Very High,High
0259486-0004868,concentration_class_range,>200,40-200
0285700-0000217,concentration_class,Very High,High
0285700-0000217,concentration_class_range,>200,150-200
0259486-0009655,concentration_class,Very High,High
0259486-0009655,concentration_class_range,>200,40-200
```

Original 29,075 = retained 29,075 + excluded 0 + identical duplicates removed 0. Evidence resolved both contradictions; no exclusion was necessary. Unresolved shared-endpoint records: 712.

## 5. Validate coordinates and recover geography

### Inspection and actual findings

Inspected numeric bounds, both coordinate components and supplied precision, all six geographic fields, hierarchy/context, identical-location conflicts and distinct-location boundary agreement. Region/subregion contain marine seas/basins/bays/sanctuaries, so administrative classifications are not substituted.

Valid coordinate pairs: 29,075/29,075. Identical-coordinate field conflicts: 300; recorded-versus-modern-land disagreements: 20. Numeric-only beach labels: 2; one repeats its longitude and one is a possible site code. Both are retained and flagged for review, not guessed or treated as recovered beach identities. The full coordinate-precision distribution is exported. Existing Unkown markers: 0.

### Rule and justification

Exact decimal coordinate equality preserves supplied precision without rounding. Original recorded labels alone donate; same setting and compatible known parent geography are required. Named beaches additionally require country and state/region context. No inferred label donates. Fixed seed 42 hides 20% of known labels per field before constructing eligible donor pools. Require >=20 holdout predictions and >=98% observed accuracy per field/setting. No proximity method is used.

Agreement at an identical coordinate is conservative evidence, but source coordinates can still be coarse. Donor label disagreement stays ambiguous. Holdout results measure recovery at repeatedly sampled places, not unseen-location geographic truth; recorded labels themselves may be wrong.

### Executed changes and before/after evidence

15 exact-coordinate label fills; 0 verified-reference fills. 98,687 remaining geographic cells receive Unkown = Unknown. Replacing blanks with Unkown is explicitly not recovery. Explicit Not Applicable cells retained: 1104. Every geographic cell (174,450) has status/provenance; all candidates are separate from the master.

```csv
field,originally_recorded,original_unresolved,exact_coordinate_fills,reference_based_fills,ambiguous_cases,candidate_only_cases,remaining_unknown_count,explicitly_inapplicable
ocean,27686,1389,2,0,0,0,1387,0
region,13309,15766,0,0,0,0,15766,0
subregion,1843,27232,0,0,0,0,27232,0
country,11684,17391,0,0,0,673,17391,0
state,9158,18813,13,0,0,0,18800,1104
beach_location,10964,18111,0,0,17,77,18111,0
```

```csv
sample_id,field,original_value,filled_value,status
0259486-0005185,ocean,,Atlantic Ocean,exact_coordinate_fill
0259486-0009211,ocean,,Atlantic Ocean,exact_coordinate_fill
0259486-0010147,state,,Texas,exact_coordinate_fill
0259486-0001049,ocean,,Unkown,unknown
0259486-0001051,ocean,,Unkown,unknown
0259486-0000756,ocean,,Unkown,unknown
0259486-0006241,state,Not Applicable,Not Applicable,not_applicable
```

### Unresolved issues and code reference

Nurdle Patrol beach recovery fails the accuracy gate; insufficiently supported field/setting groups are also blocked. Natural Earth 1:10m admin-0 v5.1.1 is cached under public-domain terms, WGS84 longitude x/latitude y, and evaluated at distinct coordinate/setting locations. Strict interior, unique polygon, valid geometry, mapped vocabulary and antimeridian/dispute screens are required even for a review candidate. Generalized shorelines, modern de facto borders and incomplete dispute screening preclude automatic offshore/historical attribution. No EEZ inference occurs. Admin-1, IHO marine areas and GeoNames were investigated, with sources/licenses/limitations in reference_inventory.csv; no unsupported state/sea/beach reference filling is claimed. Country disagreements preserve the recorded labels.

Notebook headings 5a–5c; geographic_fill_log.csv, geographic_candidates.csv, geographic_conflicts.csv, geographic_validation.csv; reference_sources.md; boundary_vocabulary_mapping.csv. Statuses: originally_recorded, exact_coordinate_fill, verified_reference_fill (none applied), candidate_only, ambiguous, unknown, not_applicable.

```python
coordinate_keys.at[index] = (Decimal(standardized_text.at[index, 'latitude']), Decimal(standardized_text.at[index, 'longitude']))
donors = eligible_donors(index, field, holdout)
# unresolved values remain unknown after marker assignment
clean.loc[clean[field].isna(), field] = 'Unkown'
```


### Geographic holdout and boundary results

```csv
field,marine_setting,holdout_records,predictions,coverage,accuracy,conflicts,auto_fill_allowed
beach_location,Beach,183,127,0.6939890710382514,0.9921259842519685,8,True
beach_location,Nurdle Patrol,1965,312,0.15877862595419848,0.7596153846153846,114,False
beach_location,Ocean sediment,42,27,0.6428571428571429,0.9629629629629629,0,False
beach_location,Ocean water,2,0,0.0,,0,False
country,Beach,158,113,0.7151898734177216,1.0,0,True
country,Nurdle Patrol,2139,515,0.24076671341748482,1.0,0,True
country,Ocean sediment,39,32,0.8205128205128205,1.0,0,True
ocean,Beach,156,112,0.717948717948718,1.0,0,True
ocean,Nurdle Patrol,1808,394,0.2179203539823009,1.0,0,True
ocean,Ocean sediment,115,83,0.7217391304347827,1.0,0,True
ocean,Ocean water,3458,1044,0.3019086176980914,1.0,0,True
region,Beach,106,79,0.7452830188679245,1.0,0,True
region,Nurdle Patrol,1297,308,0.23747108712413262,1.0,0,True
region,Ocean sediment,53,34,0.6415094339622641,1.0,0,True
region,Ocean water,1205,273,0.22655601659751037,1.0,0,True
state,Beach,114,99,0.868421052631579,1.0,0,True
state,Nurdle Patrol,1694,308,0.18181818181818182,0.9967532467532467,14,True
state,Ocean sediment,22,17,0.7727272727272727,1.0,0,False
state,Ocean water,1,0,0.0,,0,False
subregion,Beach,11,2,0.18181818181818182,1.0,0,False
subregion,Nurdle Patrol,2,0,0.0,,0,False
subregion,Ocean sediment,31,15,0.4838709677419355,1.0,0,False
subregion,Ocean water,324,126,0.3888888888888889,1.0,0,True
```

```csv
marine_setting,locations,covered,correct,coverage,accuracy
Beach,324,144,142,0.4444444444444444,0.9861111111111112
Nurdle Patrol,8726,5625,5608,0.6446252578501032,0.9969777777777777
Ocean sediment,64,31,31,0.484375,1.0
Ocean water,4,1,1,0.25,1.0
```

## 6. Handle missing values and evaluate numeric imputation

### Inspection and actual findings

Inspected missingness in every source field, original donor availability and within-group spread for duration, mesh, water/sediment/bottom depth and volunteer count. Checked categorical unit/method completeness, source protocol, group-median/mean accuracy and transfer to held-out locations.

Applied numeric estimates: 0. Actual missing mesh/depth entries occupy whole source-study/method groups with no within-protocol observed donors. Six zero-minute duration records have no valid exact-location effort donors. The same-study duration candidates have a wide observed range. Unit and sampling_method have no missing categorical cases; references and identifiers cannot be responsibly filled by mode.

### Rule and justification

Compare a setting/method median baseline (>=20 original donors), study/protocol median and mean (>=5), and exact-location median (>=5). Protocol groups are setting + method + accession + short reference; exact-location groups add the unrounded coordinate key, never Unkown. Evaluate fixed-seed random-value and whole-location holdouts, excluding all test observations before computing statistics. Export coverage, MAE and median absolute error in original units, donor counts/spread, per-setting results and common-case baseline comparisons.

Median is less sensitive to skew/extremes than mean, but a median is still an estimate. Full donor range is inspected because zero IQR can hide a long effort tail. Application hierarchy: exact-location median, then same-study/protocol median, then leave missing. It never falls back across studies for application. Require >=5 original donors, >=20 evaluated predictions, full donor range and held-out MAE within conservative design tolerances: duration 1 minute, mesh 0.000001 mm, water depth 0.01 m, sediment depth 0.001 m, bottom depth 1 m, volunteers 0 people. These are conservative cleaning safeguards, not claimed universal scientific precision. No depth/mesh bands are invented because missing protocols lack donors; adding bands cannot create missing study information. Source-reported invalid effort additionally requires correction, not a guessed replacement.

### Executed changes and before/after evidence

55,076 held-out method predictions/attempts were evaluated; 12 field/split separation checks passed. 0 values actually imputed, so imputation_log.csv is a headered empty table and numeric_imputed_flag is false throughout. Candidate estimates are retained in imputation_candidates.csv. Numeric statuses distinguish unknown, known structural inapplicability, invalid-cleared, observed and any imputed values. Concentration gaps remain missing, never zero-filled; reported nurdle amounts remain unchanged.

```csv
field,original_valid_observations,unknown_or_invalid_targets,targets_with_study_donors,structural_missing,estimates_applied
collecting_time_min,10609,18466,6,0,0
mesh_size_mm,18413,29,0,10633,0
water_sample_depth_m,16934,53,0,12088,0
sediment_sample_depth_m,680,775,0,27620,0
ocean_bottom_depth_m,332,17235,0,11508,0
volunteers_number,10615,18460,0,0,0
```

```csv
method,coverage,mae,median_absolute_error,unit
exact_location_median,0.086,4.534883720930233,0.0,minutes
setting_method_median,1.0,7.248,0.0,minutes
study_protocol_mean,1.0,11.087200169340464,8.726270053475936,minutes
study_protocol_median,1.0,7.248,0.0,minutes
```

```csv
sample_id,original_value,estimate,final_value,decision
0259486-0002825,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
0259486-0002946,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
0259486-0002947,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
0259486-0003613,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
0259486-0004200,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
0259486-0004657,0,10.0,,"candidate estimate rejected; invalid source duration cleared, not imputed"
```

### Unresolved issues and code reference

No actual target passes the supported inference rules. Recommended Nurdle Patrol 10-minute protocol from accession metadata does not establish actual elapsed time: the observed positive durations vary, and the timer starts after the first nurdle. Therefore the six invalid durations are cleared at stage 8, not replaced with 10. Geographic Unkown never acts as a shared physical location. Non-Nurdle effort blanks are not automatically declared structurally impossible merely because unreported. Structural labels are limited to physically inapplicable field/setting/method combinations, such as mesh for hand picking and water-sampling depth outside water samples. Remaining unknown metadata stays missing.

Notebook headings 6a–6b and 9a final decision counts; documentation/imputation_evaluation.csv, imputation_baseline_comparison.csv, imputation_target_coverage.csv; audit/imputation_split_audit.csv, imputation_group_statistics.csv, imputation_validation.csv, imputation_log.csv.

```python
training = observed.loc[~observed.index.isin(holdout)]
assert not set(training.index) & holdout
stats = group_statistics(training, field, protocol_groups)
# no cross-study fallback is applied to missing source protocols
```


### Measurement systems and protected gaps

```csv
marine_setting,unit,records,concentrations,nurdle_amounts,durations,volunteers
Beach,pieces/m3,893,893,0,0,0
Nurdle Patrol,pieces/10 min,10615,0,10615,10609,10615
Ocean sediment,pieces/kg dry weight,580,580,0,0,0
Ocean water,pieces/m3,16987,16987,0,0,0
```

Water and beach use pieces/m3; sediment uses pieces/kg dry weight; Nurdle Patrol uses its separate standardized amount per 10 minutes. The [NOAA tutorial](https://www.ncei.noaa.gov/products/microplastics/help) supports separate setting-dependent systems. No raw nurdle counts in this CSV establish the standardization formula, so no amount is recalculated. Every source field, including archived attributes, has a decision in missing_value_decisions.csv. Remaining counts for geography include Unkown; structural numeric blanks remain missing but have explicit statuses. Final counts include the later invalid corrections.

## 7. Archive verified redundant or derivable attributes

### Inspection and actual findings

Inspected empty/constant columns, complete unique sample_id, extra export IDs, x/y projection relationships and concentration classification endpoints across setting/unit combinations.

No empty or constant attributes. ObjectId and GlobalID are additional export identifiers. All 29,068 available x/y pairs reconstruct from longitude/latitude; maximum component error 7.45058059692e-08 m, tolerance 0.001 m. Seven polar records have missing projected x/y, which remain missing in the archive.

### Rule and justification

Archive original ObjectId, GlobalID, x and y by sample_id, then remove them from the master. Reconstruct spherical Web Mercator with R=6378137 metres: x=R*radians(longitude); y=R*log(tan(pi/4+radians(latitude)/2)).

The numeric projection relationship is established for every supplied projected pair. The archive preserves original strings and missingness. Concentration class/range cannot be declared fully derivable: the source water Very High category includes both >10 and >=10 endpoint conventions.

### Executed changes and before/after evidence

Four source attributes removed from the master; 29,075 keyed provenance rows preserve their original values. No references, DOI or accession fields are dropped. Four date convenience components remain intentionally.

```csv
original_column,action,reason,where_preserved_or_reconstruction_rule
ObjectId,archive and remove,additional GIS identifier; sample_id is the verified key,audit/removed_columns_provenance.csv; input preserved
GlobalID,archive and remove,additional GIS identifier; sample_id is the verified key,audit/removed_columns_provenance.csv; input preserved
x,archive and remove,EPSG:3857 spherical Mercator relationship verified for all available pairs,audit/removed_columns_provenance.csv; input preserved
y,archive and remove,EPSG:3857 spherical Mercator relationship verified for all available pairs,audit/removed_columns_provenance.csv; input preserved
```

### Unresolved issues and code reference

Classification endpoint rules remain source-reported; class_relationship evidence is retained in concentration_class_relationship.csv rather than an unverified reconstruction rule.

Notebook heading 7; documentation/column_decisions.csv; audit/removed_columns_provenance.csv; audit/projection_verification.csv.

```python
reconstructed_x = 6378137.0 * np.radians(clean.longitude.astype(float))
assert projection_errors[["x_error_m", "y_error_m"]].max().max() <= .001
```


## 8. Correct invalid values and retain statistical outliers

### Inspection and actual findings

Checked finite numeric values, latitude/longitude bounds, nonnegative concentrations/depths, positive effort/mesh, integer count/position fields, depth relationships, and within-study concentration tails. Domain-invalid donor values were excluded during the earlier evaluation before corrections were applied here.

Invalid numeric cells corrected: 6 across 6 records. These are the six zero-minute durations. Suspicious water-depth/bottom-depth relationships: 0. Outlier groups: 116, of which 76 assessed and 40 unassessed. Plausible extremes flagged: 1,717.

### Rule and justification

Clear invalid durations to missing, retain source values and reasons in the audit, and flag affected records. Use original observed measurements for upper log1p Q3+1.5 IQR fences within setting × unit × method × accession groups. Include zeros. Require n>=20 and positive IQR; otherwise leave unassessed.

Log1p accommodates skew and zero values. Small/zero-IQR groups cannot support stable fences and are not pooled across incompatible methods/studies. Standardized amounts need not be integer because they are normalized measurements; raw effort counts/positions do. Unusual plausible concentrations are review candidates, not errors.

### Executed changes and before/after evidence

6 duration cells cleared, 0 later duration estimates applied. All reported standardized nurdle amounts remain traceable and unchanged. All 1,717 flagged concentration extremes and all meaningful zero measurements remain in the master.

```csv
sample_id,field,original_value,reason,corrected_value
0259486-0002825,collecting_time_min,0,nonpositive_duration_mesh_or_count,
0259486-0002946,collecting_time_min,0,nonpositive_duration_mesh_or_count,
0259486-0002947,collecting_time_min,0,nonpositive_duration_mesh_or_count,
0259486-0003613,collecting_time_min,0,nonpositive_duration_mesh_or_count,
0259486-0004200,collecting_time_min,0,nonpositive_duration_mesh_or_count,
0259486-0004657,collecting_time_min,0,nonpositive_duration_mesh_or_count,
```

```csv
sample_id,marine_setting,unit,microplastics_measurement,standardized_nurdle_amount,ncei_accession_number
0211007-0000201,Ocean water,pieces/m3,0.073436,,211007
0211007-0000202,Ocean water,pieces/m3,0.146868,,211007
0211007-0000207,Ocean water,pieces/m3,0.084232,,211007
0211007-0000208,Ocean water,pieces/m3,0.060476,,211007
0211007-0000209,Ocean water,pieces/m3,0.066956,,211007
0211007-0000210,Ocean water,pieces/m3,0.079912,,211007
```

### Unresolved issues and code reference

A source study may still contain unrecognized errors. Review flags are not scientific proof of invalidity. Rare protocols and constant groups remain explicitly unassessed.

Notebook headings 8a–8b; audit/invalid_value_corrections.csv; audit/outlier_group_report.csv; audit/review_queue.csv.

```python
transformed = np.log1p(values)
assess = len(values) >= 20 and (q3 - q1) > 0
fence = q3 + 1.5 * (q3 - q1)
# flagged observations remain in the master
```


## 9. Export before-and-after evidence and diagnostic PNGs

### Inspection and actual findings

Checked compact examples for headers/categories, dates, duplicate decisions, geography recovery/Unkown, candidate numeric estimates, invalid corrections, archived fields and retained outliers.

The master contains 29,075 rows x 75 columns. There are 9,431 review-queue entries and 184,130 audited source-to-final cell differences. Representation-only numeric/date changes are explicitly labelled rather than presented as changed measurements.

### Rule and justification

Export complete evidence separately and show only selected columns/small tables in the notebook. Label Unkown as unresolved and candidate estimates as unapplied. Existing PNGs preserve earlier executed evidence; none were regenerated for this refinement. Use current CSV eligibility tables for the updated rules.

This keeps the notebook readable while retaining reviewable, record-linked evidence. Empty duplicate/imputation logs represent genuine zero-change outcomes, not missing implementation.

### Executed changes and before/after evidence

Saved PNG tables and figures for missingness, geographic fills, remaining Unknown geography, observed-versus-imputed comparison and retained outliers. observed_vs_imputed.png states the number actually imputed and labels the holdout scatter as evaluation estimates only. Numeric imputation and duplicate removal were evaluated but applied zero times; no artificial examples are created.

```csv
column,missing_before,imputed_count,remaining_missing_count,known_structural_count
ocean_bottom_depth_m,28743,0,28743,11508
water_sample_depth_m,12141,0,12141,12088
sediment_sample_depth_m,28395,0,28395,27620
mesh_size_mm,10662,0,10662,10633
volunteers_number,18460,0,18460,0
collecting_time_min,18460,0,18466,0
```

### Unresolved issues and code reference

Audit tables include sensitive distinctions: candidates are not fills, Unkown is not recovery, and source text review flags are not confirmed corrections. See PNG captions/labels and dictionary statuses.

Notebook headings 9a–9b; evidence/before_after_tables/; evidence/figures/; cell_change_audit.csv.

```python
export(clean, 'data/ocean_microplastics_cleaned.csv')
table_png(imputation_examples[['sample_id', 'original_value', 'estimate', 'final_value', 'decision']], 'imputation_decisions')
```


## 10. Final validation and clean-kernel reproducibility

### Inspection and actual findings

Validated row reconciliation, keys and original identifier strings, date reconstruction, coordinate bounds, recorded labels, all-cell provenance, Unknown reconciliation, Not Applicable, donor separation, structural gaps, numeric preservation, units, retained extremes, archives and every exported column after reload.

All 15 current summary validation checks passed, alongside the notebook's source, donor, measurement, schema and join assertions. Geographic provenance rows: 174,450; numeric estimate audit rows: 0. Original SHA256 remains 25b0132849b9a3823699cfc018b2abd5b6a29b19ad21bd53c326f2176f1b36d4.

### Rule and justification

Fail assertions at the cause rather than loosening them. Reload every CSV master column as text, explicitly parse numeric representations using round-trip Python float, and compare identifiers/statuses/flags/Unkown and all observed values.

This verifies the exported artifact, not merely in-memory data. Numeric holdouts are excluded before group statistics; whole-location holdouts additionally exclude every observation at those coordinates. Geographic holdout donor separation is asserted independently.

### Executed changes and before/after evidence

83 successful validation results exported. The external runner executes every cell in two fresh kernels, checks all code-cell execution counts and error outputs, and compares all CSV hashes. Its actual result is saved in documentation/reproducibility.json after the second successful execution.

```csv
check,passed,evidence
input SHA256 unchanged,True,25b0132849b9a3823699cfc018b2abd5b6a29b19ad21bd53c326f2176f1b36d4
row reconciliation,True,"[{'source_rows': 29075, 'removed_identical_rows': 0, 'conflicting_ID_rows': 0, 'retained_repeated_measurement_rows': 1421, 'retained_rows': 29075}]"
complete unique sample IDs,True,29075
original string identifier: sample_id,True,"exact original strings, including leading zeros"
original string identifier: ncei_accession_number,True,"exact original strings, including leading zeros"
timestamp reconstruction,True,full second precision; timezone not invented
nullable date integers,True,Int64
valid coordinates,True,both coordinates checked
```

### Unresolved issues and code reference

Reproducible label agreement and numeric preservation do not establish scientific truth. No imputation accuracy claim is made for a new study with no donors. Boundary agreement cannot establish historical jurisdiction.

Notebook heading 10; documentation/validation_results.csv; documentation/reproducibility.json.

```python
assert not set(training.index) & holdout
assert len(geo_log) == len(clean) * len(geo_fields)
assert actual.equals(expected.astype('string').fillna(''))
```


## 11. Save deliverables and remaining limitations

### Inspection and actual findings

Checked required files, executed notebook outputs, the single master dataset, complete documentation, provenance, decision tables, reference cache and report figures.

Final retained records: 29,075; exact-coordinate geography fills: 15; reference fills: 0; numeric values imputed: 0; remaining Unkown geographic cells: 98,687; invalid cells corrected: 6; plausible extremes retained: 1,717.

### Rule and justification

Keep one master CSV. Treat Unkown, unknown numeric blanks, structural gaps, explicit Not Applicable, candidates and estimates as distinct concepts. Retain all linked evidence and the public-domain cache for offline geographic reruns.

The project requires an honest cleaning result, not maximum apparent completeness. Every action is justified using observed data or documented protocol/reference limits.

### Executed changes and before/after evidence

Saved the main notebook, master CSV, sequential report, README, requirements, missing-value/column/geographic/imputation/validation/dictionary tables and requested audits. No downstream sampling/PCA/modeling portfolio or presentation was created.

```csv
field,exact_coordinate_fills,remaining_unknown_count
ocean,2,1387
region,0,15766
subregion,0,27232
country,0,17391
state,13,18800
beach_location,0,18111
```

### Unresolved issues and code reference

Geography remains incomplete; Unkown is Unknown rather than United Kingdom. Coarse coordinates can conflate coastal sites. Modern land boundaries do not establish historical/offshore attribution; admin/sea/beach alternatives were not applied without a responsible mapping. Missing protocols and invalid effort cannot be reconstructed by a broad median; no numeric estimates passed the application rules. Clock semantics and timezone remain unknown. Standardized nurdle calculations cannot be verified from this CSV. Review flags retain source uncertainty.

Notebook heading 11; README.md; documentation/data_dictionary.csv; reference_data/reference_sources.md.

```python
(root / 'documentation/cleaning_report.md').write_text(report, encoding='utf-8')
```


## Current analysis safeguards and schema

Numeric, class, named-beach and effort eligibility are separate. Shared-endpoint classifications remain unresolved: 712; class-eligible: 27876. All eight supported corrections are traceable. Use scripts/cleaned_data.py and documentation/csv_schema.json for typed CSV loading. analysis_rows requires one setting, matching unit, method, accession, reference and explicit mesh/depth protocol; it only filters eligible rows and does not aggregate, sample or run PCA. Two numeric-only beach labels remain excluded from named-beach eligibility. Six invalid durations remain missing; no numeric imputation is applied. Unkown is unresolved geography, distinct from Not Applicable. Pooled global PCA remains unjustified; later PCA needs a coherent subset, meaningful nonconstant features, missing-data plan, transformations and scaling.

## Current refinement: verified text, source periods and unit safeguards

The current master is 29,075 x 75; visualization is 29,075 x 34; support is 29,075 x 42. Raw data remain unchanged; zero records were removed and zero numerical values were newly corrected or imputed. Existing six invalid durations remain missing. Both notebooks execute identical cleaning decisions from raw input.

Two explicit long-reference mappings repair publisher-verified author hyphens in 59 records, preserving accented letters and all other source wording. The cell audit preserves original strings. All 39 method labels are retained; reviewed whitespace/missing-token normalization recognizes category nonbreaking spaces without guessing damaged characters. Remaining ambiguous source-text/geography cases: 23, including the two numeric-only beach labels. Exact-coordinate fills and conflicts are unchanged.

Authoritative NCEI descriptions for eight Beach studies report area or dry-mass concentrations where this export says pieces/m3. Their 487 records remain unchanged, with measurement_unit_review_flag and withheld numeric/class eligibility pending conversion verification. See audit/measurement_unit_review.csv and cached cleaning_review_sources.json. Numeric eligible: 28,588; class eligible: 27,876. The 712 shared endpoints remain unresolved separately; no blanket endpoint convention was imposed. source_concentration_class/source_concentration_class_range now preserve raw classifications explicitly.

Period metadata was verified for 95 accessions; one was unavailable. There are 147 outside-period dates plus seven records lacking a verified period; all 154 remain review cases with original full timestamps. No extraction date is documented. Metadata-period discrepancies do not prove the source timestamp is wrong. There are 1,421 possible-replicate rows, retained without proof of duplication; 2,840 records carry conservative numerical source/protocol review flags. All 1,717 plausible outlier candidates remain unchanged.

The explicit schema supports full-master loading and typed visualization/support subsets. Reloading and a one-to-one join preserve all values, identifier strings, flags and second-resolution dates. Current missingness for every master field is in current_missingness.csv; no unsupported gaps were filled. The existing readiness audit independently checks saved files and records remaining conditions. No new figures, additional Markdown reports or data-reduction outputs were created.
