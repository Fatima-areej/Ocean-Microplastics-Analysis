# Independent cleaning readiness audit

**Decision: NEEDS CLEANING FIXES.** Audited 2026-12-05 after the user-authorized marker change from UK to `Unkown`. The current marker uses the requested spelling and means Unknown; it is not a location. The audit itself is read-only: the dataset, notebook, decision tables and existing logs were hashed before inspection and are checked unchanged after report creation. No sampling, aggregation reduction or PCA was run.

This audit recalculates results from original/cleaned files and original donors. Existing notebook assertions are evidence of execution only, not the basis of the verdict. Numeric holdout predictions, geographic donor pools and outlier fences were independently rebuilt; logged train/test hashes were checked against independently selected source rows.

## Check-by-check decision

| check | topic | status | finding |
| --- | --- | --- | --- |
| 1 | Rows and removals | PASS | 29,075 original = 29,075 cleaned; removed 0, added 0; duplicate audit rows 0; exact original duplicates 0. |
| 2 | Record IDs and leading zeros | PASS | Blank/duplicate IDs 0; identifier mismatches 0; source sample IDs starting zero 29,075; accession strings starting zero 0. |
| 3 | Observed values and change audit | PASS | 85,353 observed source-string changes and 98,702 blank-to-value changes; 184,055 log rows; unlogged 0, mismatched 0, duplicate log keys 0. Numeric meaning changed in 6 cells. |
| 4 | Types, physical validity and categories | FAIL | Invalid retained numeric cells []; parse/date mismatches 0; depth conflicts 0; unit mismatches 0; unintended category edits 0; classification contradictions 2 and strict-endpoint conflicts 6. The two zero/Very High records need source review or explicit quarantine. |
| 5 | Date decomposition | PASS | Reconstruction mismatches 0; source clock frequencies {'05:00:00': 18626, '06:00:00': 10449}; timezone absent and not invented. |
| 6 | Geographic preservation, inference and Unknown marker | PASS | Inferred cells 15 with 51 original-donor links; provenance cells 174,450; independently recovered coordinate conflicts 300; holdout prediction/support discrepancies 0, leaks 0; remaining Unkown cells 98,687; old UK geographic cells 0. |
| 7 | Missingness and independent imputation evaluation | PASS | Recomputed 55,076 held-out attempts: prediction/support/spread discrepancies 0, leaks 0, training-hash mismatches 0; structural fills 0; pollution gaps filled 0; actual imputations 0; missing-decision mismatches 0. |
| 8 | Units and measurement-system compatibility | WARNING | Unit inconsistencies 0; four settings and three unit families; water and beach share a label but represent different media/protocols and must remain separate analytical subsets. |
| 9 | Archived/redundant attributes | PASS | Removed exactly ['global_id', 'object_id', 'x', 'y']; archived field mismatches 0; 29,068 available projected pairs, maximum independently reconstructed error 7.450580597e-09 m (tolerance 0.001 m); original missing x/y pairs 7. |
| 10 | Independent outliers and invalid-value audit | PASS | NumPy-recomputed candidate count 1,717; saved-flag differences 0; threshold/group discrepancies 0/116; zero-duration corrections 6, audit discrepancies 0; all flagged IDs retained. |
| 11 | Reload schema and executed artifacts | PASS | 58 columns, no accidental index; invalid flag tokens 0; executed code cells 20. Default CSV parsing does not retain an explicit nullable/date/identifier schema: accession becomes int64, sample_date becomes object; use explicit schema. |
| 12 | Reduction readiness | WARNING | Aggregation and sampling are conditional; pooled global PCA is not justified. Define coherent setting/unit/protocol subsets, handle Unknown geography as missing, protect source/cluster structure and predeclare any missing-data/scaling plan. |

## 1–3. Record reconciliation, identifiers and all observed-value changes

Original: 29,075 x 36; cleaned: 29,075 x 58. No removed or added IDs, so no removal needs an invented reason. The empty duplicate audit is appropriate. 1,421 rows repeat the inspected scientific attributes but retain distinct source IDs. IDs such as `0211007-0000201` preserve leading zeros. NCEI accession strings are preserved exactly, without adding zeros absent in the original.

| field | changed_observed | blank_to_value |
| --- | --- | --- |
| sample_date | 29075 | 0 |
| latitude | 157 | 0 |
| longitude | 275 | 0 |
| ocean | 0 | 1389 |
| region | 220 | 15766 |
| subregion | 0 | 27232 |
| country | 51 | 17391 |
| state | 0 | 18813 |
| beach_location | 656 | 18111 |
| ocean_bottom_depth_m | 332 | 0 |
| water_sample_depth_m | 13470 | 0 |
| sediment_sample_depth_m | 1 | 0 |
| mesh_size_mm | 353 | 0 |
| collecting_time_min | 10615 | 0 |
| standardized_nurdle_amount | 10615 | 0 |
| microplastics_measurement | 6488 | 0 |
| unit | 11195 | 0 |
| long_reference | 315 | 0 |
| organization | 1192 | 0 |
| keywords | 343 | 0 |

These are source-string differences, not all scientific measurement changes: date formatting, numeric representation, whitespace and reviewed category/unit aliases are included. Every changed cell was joined to its original/cleaned audit values by sample_id and field; missing or contradictory records were explicitly counted.

Actual observed numeric changes:

| sample_id | field | original | cleaned |
| --- | --- | --- | --- |
| 0259486-0002825 | collecting_time_min | 0 | (missing) |
| 0259486-0002946 | collecting_time_min | 0 | (missing) |
| 0259486-0002947 | collecting_time_min | 0 | (missing) |
| 0259486-0003613 | collecting_time_min | 0 | (missing) |
| 0259486-0004200 | collecting_time_min | 0 | (missing) |
| 0259486-0004657 | collecting_time_min | 0 | (missing) |

## 4–5. Domain checks, categories and timestamps

Coordinate bounds, nonfinite values, negative measurements/depths, nonpositive retained mesh/effort, integer count rules and depth relationships were recalculated. Retained violations: []; suspicious depth relationships: 0. All 29,075 parsed timestamps agree with the original source format and reconstruct from year/month/day/time. All source times are 05:00 or 06:00; this is not evidence for timezone or actual survey clock times.

Reported class/range conflicts: 8. Of these, 6 equal a strict > threshold and need an explicit endpoint policy. The other 2 are substantive contradictions: Beach records 0308031-0000061 and 0308031-0000062 report zero pieces/m3 while labelled Very High (>40000). Both contradictions already exist in the original Botterell et al. 2025 / accession 308031 records, so preservation alone does not make them reliable. Neither appears in the current review queue. This is a cleaning-readiness FAIL, not permission to guess which source field is wrong. Classification labels must not be used for reduction until reviewed.

| sample_id | setting | amount | class | range | issue |
| --- | --- | --- | --- | --- | --- |
| 0278059-0000008 | Beach | 40000.0 | Very High | >40000 | endpoint_convention |
| 0259486-0002008 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint_convention |
| 0259486-0003305 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint_convention |
| 0259486-0004868 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint_convention |
| 0285700-0000217 | Ocean sediment | 200.0 | Very High | >200 | endpoint_convention |
| 0308031-0000061 | Beach | 0.0 | Very High | >40000 | contradiction |
| 0308031-0000062 | Beach | 0.0 | Very High | >40000 | contradiction |
| 0259486-0009655 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint_convention |

## 6. Geographic provenance and unresolved locations

| field | original_unresolved | inferred | remaining_Unkown | unresolved_pct | Not_Applicable |
| --- | --- | --- | --- | --- | --- |
| ocean | 1389 | 2 | 1387 | 4.77 | 0 |
| region | 15766 | 0 | 15766 | 54.23 | 0 |
| subregion | 27232 | 0 | 27232 | 93.66 | 0 |
| country | 17391 | 0 | 17391 | 59.81 | 0 |
| state | 18813 | 13 | 18800 | 64.66 | 1104 |
| beach_location | 18111 | 0 | 18111 | 62.29 | 0 |

Independent recovery checks found 0 mismatches: []. Every fill was matched to original source donors at exact Decimal coordinate pairs, excluding inferred values. State fills have originally recorded parent countries and matching eligible donors. A total of 300 original coordinate/field conflicts remains visible in geographic_conflicts.csv; disagreement never becomes an automatic fill. Original recorded labels, including country names, were retained after the explicit standardizations.

| sample_id | field | value | original_donors | country |
| --- | --- | --- | --- | --- |
| 0259486-0005185 | ocean | Atlantic Ocean | 1 | United States |
| 0259486-0009211 | ocean | Atlantic Ocean | 1 | United States |
| 0259486-0010147 | state | Texas | 4 | United States |
| 0259486-0010148 | state | Texas | 4 | United States |
| 0259486-0010263 | state | Texas | 4 | United States |
| 0259486-0010264 | state | Texas | 4 | United States |
| 0259486-0010356 | state | Texas | 4 | United States |
| 0259486-0010459 | state | Texas | 4 | United States |

Exact-coordinate holdout records checked: 14,925; donor/prediction discrepancies: 0; held-out donor leaks: 0. Named-beach recovery for Nurdle Patrol failed its gate and is not applied. Modern land containment provides candidate evidence only; it cannot certify offshore country or historical jurisdiction. There are no reference-derived automatic fills to validate. Candidate and boundary-disagreement tables must not be treated as cleaned labels.

`Unkown` occurs in 98,687 geographic cells and is counted as unresolved. Remaining literal UK geographic cells: 0. The 26 recorded United Kingdom country labels remain distinct. Explicit Not Applicable geography: 1104. Genuine UK abbreviations in original organizations/citations are legitimate source text, not Unknown markers.

Ambiguous recorded labels require analysis safeguards; these two numeric-only beach labels are preserved and already flagged:

| sample_id | beach_location | latitude | longitude | decision |
| --- | --- | --- | --- | --- |
| 0259486-0008357 | -79.513102 | 43.591418 | -79.513102 | retain source label; numeric-only site code or copied coordinate needs review |
| 0259486-0008525 | 1 | 43.941573 | -78.2994 | retain source label; numeric-only site code or copied coordinate needs review |

Do not aggregate them as verified named beaches. Country-scope labels such as Trinidad/Ascension and possible damaged text remain in the review queue. A recorded baseline is not ground truth; validation accuracy cannot certify source geography.

## 7. Remaining missingness and independent imputation verification

All 58 exported fields are listed below. Blank counts include structural and invalid-cleared numeric gaps; the separate structural column prevents confusing them with unknown gaps. Geographic marker values contribute to unresolved percentages, whereas explicit Not Applicable is excluded from unresolved counts.

| field | blank | Unkown | total_unresolved | unresolved_pct | structural_blank |
| --- | --- | --- | --- | --- | --- |
| sample_id | 0 | 0 | 0 | 0.0 | 0 |
| sample_date | 0 | 0 | 0 | 0.0 | 0 |
| latitude | 0 | 0 | 0 | 0.0 | 0 |
| longitude | 0 | 0 | 0 | 0.0 | 0 |
| ocean | 0 | 1387 | 1387 | 4.77 | 0 |
| region | 0 | 15766 | 15766 | 54.23 | 0 |
| subregion | 0 | 27232 | 27232 | 93.66 | 0 |
| country | 0 | 17391 | 17391 | 59.81 | 0 |
| state | 0 | 18800 | 18800 | 64.66 | 0 |
| beach_location | 0 | 18111 | 18111 | 62.29 | 0 |
| marine_setting | 0 | 0 | 0 | 0.0 | 0 |
| ocean_bottom_depth_m | 28743 | 0 | 28743 | 98.86 | 11508 |
| water_sample_depth_m | 12141 | 0 | 12141 | 41.76 | 12088 |
| sediment_sample_depth_m | 28395 | 0 | 28395 | 97.66 | 27620 |
| sampling_method | 0 | 0 | 0 | 0.0 | 0 |
| mesh_size_mm | 10662 | 0 | 10662 | 36.67 | 10633 |
| transect_number | 28777 | 0 | 28777 | 98.98 | 0 |
| sampling_point_on_beach | 28515 | 0 | 28515 | 98.07 | 0 |
| volunteers_number | 18460 | 0 | 18460 | 63.49 | 0 |
| collecting_time_min | 18466 | 0 | 18466 | 63.51 | 0 |
| standardized_nurdle_amount | 18460 | 0 | 18460 | 63.49 | 18460 |
| microplastics_measurement | 10615 | 0 | 10615 | 36.51 | 10615 |
| unit | 0 | 0 | 0 | 0.0 | 0 |
| concentration_class_range | 0 | 0 | 0 | 0.0 | 0 |
| concentration_class | 0 | 0 | 0 | 0.0 | 0 |
| short_reference | 0 | 0 | 0 | 0.0 | 0 |
| long_reference | 0 | 0 | 0 | 0.0 | 0 |
| doi | 0 | 0 | 0 | 0.0 | 0 |
| organization | 0 | 0 | 0 | 0.0 | 0 |
| keywords | 1400 | 0 | 1400 | 4.82 | 0 |
| ncei_accession_number | 0 | 0 | 0 | 0.0 | 0 |
| ncei_accession_link | 0 | 0 | 0 | 0.0 | 0 |
| sample_year | 0 | 0 | 0 | 0.0 | 0 |
| sample_month | 0 | 0 | 0 | 0.0 | 0 |
| sample_day | 0 | 0 | 0 | 0.0 | 0 |
| sample_time | 0 | 0 | 0 | 0.0 | 0 |
| ocean_status | 0 | 0 | 0 | 0.0 | 0 |
| region_status | 0 | 0 | 0 | 0.0 | 0 |
| subregion_status | 0 | 0 | 0 | 0.0 | 0 |
| country_status | 0 | 0 | 0 | 0.0 | 0 |
| state_status | 0 | 0 | 0 | 0.0 | 0 |
| beach_location_status | 0 | 0 | 0 | 0.0 | 0 |
| geography_inferred_flag | 0 | 0 | 0 | 0.0 | 0 |
| geography_unknown_flag | 0 | 0 | 0 | 0.0 | 0 |
| collecting_time_min_status | 0 | 0 | 0 | 0.0 | 0 |
| mesh_size_mm_status | 0 | 0 | 0 | 0.0 | 0 |
| water_sample_depth_m_status | 0 | 0 | 0 | 0.0 | 0 |
| sediment_sample_depth_m_status | 0 | 0 | 0 | 0.0 | 0 |
| ocean_bottom_depth_m_status | 0 | 0 | 0 | 0.0 | 0 |
| volunteers_number_status | 0 | 0 | 0 | 0.0 | 0 |
| microplastics_measurement_status | 0 | 0 | 0 | 0.0 | 0 |
| standardized_nurdle_amount_status | 0 | 0 | 0 | 0.0 | 0 |
| numeric_imputed_flag | 0 | 0 | 0 | 0.0 | 0 |
| invalid_value_flag | 0 | 0 | 0 | 0.0 | 0 |
| depth_review_flag | 0 | 0 | 0 | 0.0 | 0 |
| outlier_review_flag | 0 | 0 | 0 | 0.0 | 0 |
| outlier_assessment | 0 | 0 | 0 | 0.0 | 0 |
| source_text_review_flag | 0 | 0 | 0 | 0.0 | 0 |

Missing-value decision mismatches: []. Structural cells with actual numeric values inserted: 0; structural-status mismatches: 0. Numeric imputations in the master/log: 0/0. This is an evaluated rejection, not unlogged imputation.

| field | original_zero | cleaned_zero | source_missing_to_zero |
| --- | --- | --- | --- |
| microplastics_measurement | 5210 | 5210 | 0 |
| standardized_nurdle_amount | 1940 | 1940 | 0 |

### Independently recomputed holdout results

Recomputed 55,076 predictions/attempts from original observed donors, using the saved held-out IDs solely to define tests. Training sets were rebuilt without those IDs. Whole-location tests also excluded matching coordinate locations. Prediction/count/spread discrepancies 0, separation violations 0, training-hash discrepancies 0. Groups use setting/method/accession/reference; site groups add exact coordinates, never the Unknown marker.

| split | method | eligible | predictions | coverage | mae | median_error |
| --- | --- | --- | --- | --- | --- | --- |
| heldout_locations | exact_location_median | 2180 | 0 | 0.0 | — | — |
| heldout_locations | setting_method_median | 2180 | 2180 | 1.0 | 9.21605504587156 | 0.0 |
| heldout_locations | study_protocol_mean | 2180 | 2180 | 1.0 | 13.45585793401354 | 11.308269152817186 |
| heldout_locations | study_protocol_median | 2180 | 2180 | 1.0 | 9.21605504587156 | 0.0 |
| random_values | exact_location_median | 500 | 43 | 0.086 | 4.534883720930233 | 0.0 |
| random_values | setting_method_median | 500 | 500 | 1.0 | 7.248 | 0.0 |
| random_values | study_protocol_mean | 500 | 500 | 1.0 | 11.087200169340464 | 8.726270053475936 |
| random_values | study_protocol_median | 500 | 500 | 1.0 | 7.248 | 0.0 |

| field | setting | eligible | predictions | coverage | mae | median_error |
| --- | --- | --- | --- | --- | --- | --- |
| collecting_time_min | Nurdle Patrol | 2180 | 2180 | 1.0 | 9.21605504587156 | 0.0 |
| mesh_size_mm | Beach | 162 | 161 | 0.9938271604938271 | 0.0 | 0.0 |
| mesh_size_mm | Ocean sediment | 133 | 128 | 0.9624060150375939 | 0.0 | 0.0 |
| mesh_size_mm | Ocean water | 3446 | 3401 | 0.9869413813116656 | 0.001202587474272273 | 0.0 |
| ocean_bottom_depth_m | Ocean sediment | 65 | 61 | 0.9384615384615385 | 81.77786885245901 | 0.0 |
| ocean_bottom_depth_m | Ocean water | 9 | 7 | 0.7777777777777778 | 391.68571428571425 | 6.25 |
| sediment_sample_depth_m | Beach | 47 | 47 | 1.0 | 0.0 | 0.0 |
| sediment_sample_depth_m | Ocean sediment | 65 | 64 | 0.9846153846153847 | 0.0 | 0.0 |
| volunteers_number | Nurdle Patrol | 2073 | 2073 | 1.0 | 1.9594790159189581 | 0.0 |
| water_sample_depth_m | Ocean water | 3387 | 3374 | 0.9961617950989076 | 6.329282750444576 | 0.0 |

Duration medians can have median absolute error zero while mean absolute error is materially large; zero IQR does not establish low error. The six invalid durations have no original same-location effort donors, and broad observed duration range is 1–840 minutes. Do not use candidate 10-minute estimates as observed duration. Mesh/depth gaps occur in whole study/method groups with no original within-protocol donors. Volunteer counts are observed only for Nurdle Patrol; missing effort elsewhere cannot be invented from that setting. Good masked-value accuracy within observed protocols does not establish transfer to entirely absent protocols. Mean, median and mode proposals must not override these support limits.

Unreliable for automatic completion: collection duration; all unobserved mesh/depth protocols; volunteer counts outside the observed survey system. Concentrations and standardized nurdle amounts must remain separate and unmeasured pollution must never become zero.

## 8. Units: permitted analysis subsets

| marine_setting | unit | records | measured_values |
| --- | --- | --- | --- |
| Beach | pieces/m3 | 893 | 893 |
| Nurdle Patrol | pieces/10 min | 10615 | 10615 |
| Ocean sediment | pieces/kg dry weight | 580 | 580 |
| Ocean water | pieces/m3 | 16987 | 16987 |

Keep Ocean water, Beach, Ocean sediment and Nurdle Patrol separate. Identical pieces/m3 labels do not make beach substrate and water sampling comparable. Within each setting, source study, sampling method, mesh/depth selection and detection protocols still matter. Standardized nurdle amounts are not ordinary water concentrations or raw counts. No raw counts establish their formula, so do not recompute them from effort. [NOAA describes these comparability limits](https://www.ncei.noaa.gov/products/microplastics/help).

## 9. Removed columns

Exactly ObjectId, GlobalID, x and y were removed after normalization. All 29,075 archived record strings match the original. Projection was independently recomputed using x=R*longitude_radians and the equivalent Mercator expression y=R*asinh(tan(latitude_radians)), R=6378137 m. Maximum component error 7.450580597e-09 m is below 0.001 m. Seven original missing projected pairs remain blank in the archive. References, DOI, accession metadata and both classification columns remain retained. Date convenience fields are intentional and should be excluded as redundant PCA features, not deleted as a cleaning fix.

## 10. Outliers and invalid corrections

Independently rebuilt 116 groups from original numeric values using setting/unit/method/accession. NumPy log1p quartiles with a linear quantile rule, an upper Q3+1.5 IQR fence, n>=20 and positive IQR reproduce all 1,717 flags and saved thresholds (group discrepancies 0). Small/constant groups remain unassessed, not certified outlier-free. Valid extremes remain unchanged and retained. All six source zero durations are missing and documented with original values, flags and reasons; standardized nurdle values are unchanged. Automatic deletion or winsorization of review flags is not justified.

## 11. CSV reload and artifact checks

No accidental index columns were found. All seven quality flags contain only True/False; default pandas inference yields {'geography_inferred_flag': 'bool', 'geography_unknown_flag': 'bool', 'numeric_imputed_flag': 'bool', 'invalid_value_flag': 'bool', 'depth_review_flag': 'bool', 'outlier_review_flag': 'bool', 'source_text_review_flag': 'bool'}. Read sample_id and ncei_accession_number explicitly as strings, parse sample_date, and restore nullable integer fields; CSV itself cannot preserve Python extension dtypes. The saved notebook has 20 executed code cells with no saved error outputs. Audit calculations were independent of those success assertions.

## 12. Readiness by reduction method

| setting | records | candidate_numeric_fields | complete_case_rows |
| --- | --- | --- | --- |
| Ocean water | 16987 | microplastics_measurement, mesh_size_mm, water_sample_depth_m | 16934 |
| Beach | 893 | microplastics_measurement, mesh_size_mm, sediment_sample_depth_m | 248 |
| Ocean sediment | 580 | microplastics_measurement, mesh_size_mm, sediment_sample_depth_m, ocean_bottom_depth_m | 184 |
| Nurdle Patrol | 10615 | standardized_nurdle_amount, collecting_time_min, volunteers_number | 10609 |

### Aggregation — READY WITH CONDITIONS for unaffected numeric subsets; affected/class-based summaries need fixes

Aggregate measured values only within a defensible setting + unit + protocol/study context. Retain measured counts, zero counts, missing/Unknown counts, source support and reviewed/inferred geography indicators. Do not average Unknown geography as a physical place, combine Not Applicable with Unknown, pool incompatible unit/media families, or use rejected candidate estimates. Quarantine 0308031-0000061 and 0308031-0000062 from affected pollution/class summaries until the source contradiction is resolved; do not infer whether their concentration or classification is wrong. Exclude the two ambiguous beach labels from named-beach summaries until verified. Effort-based aggregates must exclude or explicitly report the six unknown/invalid durations. Scientific comparability may still require source metadata beyond this CSV.

### Sampling — READY WITH CONDITIONS

Keys and record preservation support a later reproducible sampling design. Account for four setting/unit strata, source-study imbalance, time and repeated-location clusters. There are 22,025 distinct exact coordinate locations and 1,421 records repeated on the inspected scientific attributes. Uniform row sampling describes this archive, not a probability sample of global pollution. Keep small strata/studies and record design weights/selection probabilities if inference requires them. No sampling was performed here.

| accession | records |
| --- | --- |
| 259486 | 10615 |
| 211007 | 6135 |
| 211008 | 2530 |
| 211009 | 1389 |
| 276422 | 1145 |

### PCA — NOT READY as one pooled matrix; optional only after a defensible subset/design

Eligible *candidate* scientific numeric features are the measured concentration plus appropriate mesh and sampling depth within water/beach/sediment subsets, or standardized nurdle amount + valid duration + volunteer count within Nurdle Patrol. The complete-case counts above describe availability, not scientific endorsement. Check nonconstant variance and within-protocol feature meaning first: mesh/depth can be fixed study settings, so PCA may mostly encode study differences and may offer little value.

Exclude sample/accession/export identifiers, transect number and beach position labels, categorical class/range codes, statuses and quality flags from numeric PCA. Exclude the duplicate year/month/day/time fields by default; dates are stratification/context unless a specific temporal feature design is justified. Latitude/longitude are not ordinary comparable-scale scientific predictors; global longitude wrap and degree distances require a separate spatial design. Do not encode the Unknown marker as a numeric location or include a concentration and its derived class together.

Use a clearly reported complete-case subset or a separately justified/revalidated missing-data method. Do not replace missing concentrations with zero, and do not use rejected imputation candidates. There are no actual imputed numeric values in this master; flags/statuses still make that verifiable. Consider appropriate skew transforms (for example log1p for nonnegative amounts), then scale selected variables within the coherent design. PCA implementations generally center rather than automatically standardize feature scales; [see the primary PCA documentation](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html). Fit transforms only on the intended analysis/training population if later validation is needed. No PCA was run.

## Required corrections versus acceptable limitations

No unlogged alteration, record loss, unsupported numeric imputation or outlier removal was found. **Required cleaning correction before an unrestricted readiness sign-off:** investigate original accession 0308031 source values for records 0308031-0000061 and 0308031-0000062; until verified, add explicit classification/source-consistency review flags and a documented quarantine policy. Do not silently overwrite their zero concentrations or Very High labels. Add the six strict-threshold endpoint cases to review and document the intended threshold convention before classification-based summaries. The existing checks did not detect these contradictions. This read-only audit reports these corrections without applying them. Also required before relevant analyses: verify/exclude numeric-only beach labels from beach-name aggregation, retain ambiguous country/text cases, load an explicit schema, separate compatible measurement subsets, carry unresolved geography/effort exclusions into summaries, and specify the missing-data/scaling/feature design before PCA.

Acceptable with disclosure: remaining Unknown geography, explicit structural gaps, zero imputation after failed/unsupported proposals, unverified clock semantics and nurdle standardization, incomplete historical/offshore boundary attribution, retained plausible extremes and unassessed small groups. These limit scope of inference; they do not justify fabricated completeness.

**Final decision: NEEDS CLEANING FIXES.** The two unflagged concentration/class contradictions prevent an unrestricted readiness sign-off. Unaffected setting/protocol subsets can support constrained aggregation and a documented sampling design, subject to the conditions above; the master needs explicit source-consistency review/quarantine before general use. Do not run pooled global PCA or treat Unknown markers/candidate estimates as scientific observations.

Read-only verification: SHA256 hashes of all 82 pre-existing protected artifacts were unchanged during this audit. Only this audit report was written.


## Fresh independent re-audit of the current saved files

This is a new recalculation for the repeated audit request, not a reliance on the prior verdict or notebook assertions. Original observations, donor pools, hidden test IDs, numeric statistics and NumPy fences were recalculated. The existing detailed field/subset guidance above remains applicable after these checks. The current marker is Unkown, following the explicit user correction; UK was not restored.

| check | topic | status | finding |
| --- | --- | --- | --- |
| 1 | Rows and removals | PASS | 29,075 original = 29,075 cleaned; zero removed/added IDs and zero duplicate-removal audit rows. |
| 2 | IDs and leading zeros | PASS | No missing/duplicate IDs or original identifier changes; 29,075 leading-zero sample IDs preserved. |
| 3 | All changed observed cells | PASS | 85,353 observed-string changes; 98,702 blank-to-value changes; all 184,055 audit entries match independently joined values. Exactly 6 numeric meaning changes, all cleared zero durations. |
| 4 | Types, physical and category consistency | FAIL | No retained numeric/date/coordinate/physical/unit violations; 2 substantive concentration/class contradictions and 6 strict-endpoint conflicts. |
| 5 | Date components | PASS | All 29,075 retained timestamps reproduce exactly; clock counts {'05:00:00': 18626, '06:00:00': 10449}. |
| 6 | Geographic provenance | PASS | 15 fills, 51 original-donor links; 14,925 holdout cases independently reproduced without leakage; 300 original coordinate/field conflicts; all 174,450 provenance cells match source/final values. Unkown cells 98,687, old UK cells 0. |
| 7 | Missingness and imputation | PASS | Recomputed 55,076 predictions with original donors; all estimates, donor counts, spread and 12 training hashes match, without donor/location leakage. Zero structural fills, zero pollution fills, zero applied numeric imputations; all missing decisions reconcile. |
| 8 | Measurement systems | WARNING | Four settings / three unit families; water, beach, sediment and Nurdle Patrol require separate treatment; source/method comparability remains conditional. |
| 9 | Redundant attributes | PASS | Four archived original fields match every source record. Independently reconstructed 29,068 Mercator pairs: max error 7.45058059692e-09 m; original seven missing projected pairs preserved. |
| 10 | Outliers and invalid corrections | PASS | NumPy independently reproduces all 1,717 retained outlier flags and 116 group thresholds/counts. Six zero-duration corrections match the original values and logs. |
| 11 | CSV reload and notebook | PASS | 58 exported columns, no accidental index, all flags valid, 20 executed cells and no saved errors. Default accession=int64, date=object; require explicit string/date/nullable schema. |
| 12 | Aggregation / sampling / PCA | WARNING | Unaffected coherent subsets: aggregation/sampling READY WITH CONDITIONS. Master requires review/quarantine for two class/concentration contradictions. Pooled PCA not ready; use the subset/feature/scaling plan below. |

### Independently reconfirmed problematic records

| sample_id | setting | amount | class | range | issue |
| --- | --- | --- | --- | --- | --- |
| 0278059-0000008 | Beach | 40000.0 | Very High | >40000 | endpoint |
| 0259486-0002008 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint |
| 0259486-0003305 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint |
| 0259486-0004868 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint |
| 0285700-0000217 | Ocean sediment | 200.0 | Very High | >200 | endpoint |
| 0308031-0000061 | Beach | 0.0 | Very High | >40000 | contradiction |
| 0308031-0000062 | Beach | 0.0 | Very High | >40000 | contradiction |
| 0259486-0009655 | Nurdle Patrol | 200.0 | Very High | >200 | endpoint |

The 2 zero/Very High contradictions still have 0 existing review-queue entries. Preserve original fields during source verification; add explicit consistency review flags/quarantine before unrestricted reduction. Six strict-threshold equality cases need a documented endpoint policy. No corrections were applied.

### Current remaining missingness: every exported field

| field | blank | Unkown | remaining_unresolved | percentage |
| --- | --- | --- | --- | --- |
| sample_id | 0 | 0 | 0 | 0.0 |
| sample_date | 0 | 0 | 0 | 0.0 |
| latitude | 0 | 0 | 0 | 0.0 |
| longitude | 0 | 0 | 0 | 0.0 |
| ocean | 0 | 1387 | 1387 | 4.77 |
| region | 0 | 15766 | 15766 | 54.23 |
| subregion | 0 | 27232 | 27232 | 93.66 |
| country | 0 | 17391 | 17391 | 59.81 |
| state | 0 | 18800 | 18800 | 64.66 |
| beach_location | 0 | 18111 | 18111 | 62.29 |
| marine_setting | 0 | 0 | 0 | 0.0 |
| ocean_bottom_depth_m | 28743 | 0 | 28743 | 98.86 |
| water_sample_depth_m | 12141 | 0 | 12141 | 41.76 |
| sediment_sample_depth_m | 28395 | 0 | 28395 | 97.66 |
| sampling_method | 0 | 0 | 0 | 0.0 |
| mesh_size_mm | 10662 | 0 | 10662 | 36.67 |
| transect_number | 28777 | 0 | 28777 | 98.98 |
| sampling_point_on_beach | 28515 | 0 | 28515 | 98.07 |
| volunteers_number | 18460 | 0 | 18460 | 63.49 |
| collecting_time_min | 18466 | 0 | 18466 | 63.51 |
| standardized_nurdle_amount | 18460 | 0 | 18460 | 63.49 |
| microplastics_measurement | 10615 | 0 | 10615 | 36.51 |
| unit | 0 | 0 | 0 | 0.0 |
| concentration_class_range | 0 | 0 | 0 | 0.0 |
| concentration_class | 0 | 0 | 0 | 0.0 |
| short_reference | 0 | 0 | 0 | 0.0 |
| long_reference | 0 | 0 | 0 | 0.0 |
| doi | 0 | 0 | 0 | 0.0 |
| organization | 0 | 0 | 0 | 0.0 |
| keywords | 1400 | 0 | 1400 | 4.82 |
| ncei_accession_number | 0 | 0 | 0 | 0.0 |
| ncei_accession_link | 0 | 0 | 0 | 0.0 |
| sample_year | 0 | 0 | 0 | 0.0 |
| sample_month | 0 | 0 | 0 | 0.0 |
| sample_day | 0 | 0 | 0 | 0.0 |
| sample_time | 0 | 0 | 0 | 0.0 |
| ocean_status | 0 | 0 | 0 | 0.0 |
| region_status | 0 | 0 | 0 | 0.0 |
| subregion_status | 0 | 0 | 0 | 0.0 |
| country_status | 0 | 0 | 0 | 0.0 |
| state_status | 0 | 0 | 0 | 0.0 |
| beach_location_status | 0 | 0 | 0 | 0.0 |
| geography_inferred_flag | 0 | 0 | 0 | 0.0 |
| geography_unknown_flag | 0 | 0 | 0 | 0.0 |
| collecting_time_min_status | 0 | 0 | 0 | 0.0 |
| mesh_size_mm_status | 0 | 0 | 0 | 0.0 |
| water_sample_depth_m_status | 0 | 0 | 0 | 0.0 |
| sediment_sample_depth_m_status | 0 | 0 | 0 | 0.0 |
| ocean_bottom_depth_m_status | 0 | 0 | 0 | 0.0 |
| volunteers_number_status | 0 | 0 | 0 | 0.0 |
| microplastics_measurement_status | 0 | 0 | 0 | 0.0 |
| standardized_nurdle_amount_status | 0 | 0 | 0 | 0.0 |
| numeric_imputed_flag | 0 | 0 | 0 | 0.0 |
| invalid_value_flag | 0 | 0 | 0 | 0.0 |
| depth_review_flag | 0 | 0 | 0 | 0.0 |
| outlier_review_flag | 0 | 0 | 0 | 0.0 |
| outlier_assessment | 0 | 0 | 0 | 0.0 |
| source_text_review_flag | 0 | 0 | 0 | 0.0 |

### Fresh duration imputation evaluation

| split | method | eligible | predictions | coverage | MAE | median_absolute_error |
| --- | --- | --- | --- | --- | --- | --- |
| heldout_locations | exact_location_median | 2180 | 0 | 0.0 | - | - |
| heldout_locations | setting_method_median | 2180 | 2180 | 1.0 | 9.21605504587156 | 0.0 |
| heldout_locations | study_protocol_mean | 2180 | 2180 | 1.0 | 13.45585793401354 | 11.308269152817186 |
| heldout_locations | study_protocol_median | 2180 | 2180 | 1.0 | 9.21605504587156 | 0.0 |
| random_values | exact_location_median | 500 | 43 | 0.086 | 4.534883720930233 | 0.0 |
| random_values | setting_method_median | 500 | 500 | 1.0 | 7.248 | 0.0 |
| random_values | study_protocol_mean | 500 | 500 | 1.0 | 11.087200169340464 | 8.726270053475936 |
| random_values | study_protocol_median | 500 | 500 | 1.0 | 7.248 | 0.0 |

**Final decision on the current files: NEEDS CLEANING FIXES.** Aggregation/sampling are conditional for unaffected compatible subsets. Do not proceed with an unrestricted master or pooled PCA until the documented consistency and analysis-design conditions are addressed.

Fresh read-only verification: all 82 pre-existing other project files retain their before-audit SHA256 hashes. Only this report was updated.
