# Independent cleaning readiness audit

**Decision: READY WITH CONDITIONS.** 29,075 original = 29,075 retained + 0 excluded. Audited 2026-12-05 from saved original, master, source caches and audit tables. No reduction performed.

Existing source-backed classification corrections remain verified against original BODC subsamples and archived NOAA definitions. Original classifications are now explicit source columns; analysis classes remain separately masked. No scientific measurement was changed except the six documented invalid zero-minute durations cleared to missing.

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
| Independent outliers and units | PASS | All 1,717 plausible extremes retained; 116 original-group fences independently reproduced. Four settings remain separate despite matching unit strings. |
| Archived attributes | PASS | Original removed values preserved; independent projection error 7.45058059692e-09 m <= 0.001 m. |
| Explicit schema roundtrip | PASS | 75 columns; all values/types/booleans/IDs/missing markers match after explicit reload. Invalid boolean tokens are rejected, identifiers remain strings. |
| Visualization/support schema and exact one-to-one join | PASS | Master (29075, 75), visualization (29075, 34), support (29075, 42); all values and nullable types reconstruct exactly. |
| Guarded analysis selection | PASS | Incorrect setting/unit combinations and absent explicit protocol criteria are rejected; helper filters eligibility only and performs no aggregation/sampling/PCA. |
| Current missingness decisions | PASS | Every source-column before/after count reconciles; safe analysis class fields are intentionally missing for unresolved assignments, not imputed categories. |
| Execution and current reproducibility | PASS | 18 executed code cells, two fresh kernels, 76 identical CSV artifacts. Independent checks, not execution alone, determine this verdict. |

59 references have verified author-hyphen repairs, with original strings and publisher-deposited evidence. 712 shared endpoints remain unresolved. 487 Beach rows have unverified source area/mass-to-portal volume conversions; retained values and source classes are not corrected by guessing. Both eligibility fields are false for these rows.

Date status: {'within_metadata_period': 28921, 'outside_metadata_period': 147, 'source_period_unavailable': 7}. Metadata-period discrepancies may reflect stale accession metadata, not erroneous timestamps. All full timestamps remain unchanged. No documented extraction date was found; that cutoff cannot be verified. Date-dependent analyses must review date_review_flag.

| purpose | eligible | not_eligible |
| --- | --- | --- |
| numeric | 28588 | 487 |
| class | 27876 | 1199 |
| named_beach | 10962 | 18113 |
| effort | 10609 | 18466 |

Remaining missingness and Unknown counts are in current_missingness.csv; field-specific treatments are in missing_value_decisions.csv. No imputation was applied. Unkown remains unresolved, distinct from Not Applicable. Geographic conflicts, numeric-only beaches and source-label ambiguity remain review cases. All exact-coordinate fills still have original donors.

**Numerical summaries / later aggregation: READY WITH CONDITIONS.** Use numeric_summary_eligible, one setting/unit/study/method/protocol and original observed measurements. The unit-review rows are withheld pending conversion verification. Effort requires effort_summary_eligible. Outliers remain retained and require disclosure, not automatic capping.

**Class summaries: READY WITH CONDITIONS for eligible rows only.** Use class_for_analysis and class_summary_eligible. Shared endpoints and unverified conversions remain withheld. A source classification or a review flag does not establish an unambiguous assignment.

**Later sampling: READY WITH CONDITIONS.** Resolve the intended population and study/time/site clustering, retain possible replicates unless source evidence proves duplication, and review date flags before temporal stratification. An archive-row sample would not by itself represent global pollution.

**Pooled global PCA: NOT READY.** A later coherent subset needs scientifically meaningful nonconstant features, a missing-data plan, transformations and scaling. Do not include IDs, redundant date components, class/status/eligibility fields or unrelated measurement systems. No sampling, aggregation or PCA was executed.

The archived historical_pre_verification results and older PNGs are legacy evidence. Current tables and typed CSVs govern current eligibility; this audit does not create figures or a new report.

Read-only re-audit: 391 protected current/historical artifacts kept identical hashes. Only this report was updated by the audit.
