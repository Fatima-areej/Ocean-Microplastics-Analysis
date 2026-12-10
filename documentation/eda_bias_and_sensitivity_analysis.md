# EDA Bias and Sensitivity

## Original analytical emphasis

The six original sections contain 31 static figures. Ocean water appears in 23 and Nurdle Patrol in 13, including six shared figures. The strongest regional imbalance is in Section 5. Six of its seven figures use Nurdle Patrol records, mainly from the United States, Texas and Gulf Coast storm windows. The original protocol and trend results rely heavily on Atlantic and Pacific water observations. Beach and sediment appear in the archive overview and shared comparisons, with little setting-specific analysis.

The [audit table](../data/eda_extension/existing_eda_audit.csv) records this review by section. The [geography inventory](../data/eda_extension/geographic_archive_coverage.csv) reports archive coverage by setting, ocean, country and region. Coverage describes research activity. Concentration profiles, separate setting summaries and supported comparisons address environmental patterns.

## Comparison definitions

A study is counted using its NCEI accession as a reproducible proxy. Accessions do not establish statistical independence. Same-accession pairings still admit different cruise tracks, protocols, seasons and places within a broad stratum. Study-balanced and spatial-cell-balanced medians are medians of respective group medians. An ocean-balanced value is the median of supported ocean medians. These quantities differ from a row-weighted median and all remain conditional on the sampled records.

The five-year comparison sequence removes date-review rows up front. Each shared stratum needs at least five observations per ocean at each controlled stage. Mesh bands, depth bands, latitude zones and coast-distance bands add progressively stricter restrictions. Equal stratum weighting is used once the first control is added. For the study-balanced stage, accessions are given equal weight within each stratum. The final same-accession stage additionally requires exact reported mesh equality. Individual instruments have separate filtered comparisons, including Manta and Neuston.

The deterministic 20-seed sensitivity experiment caps each ocean × method × five-year period × accession stratum at 25 records while keeping all smaller strata. The primary seed is 20261210. These are sensitivity draws, not population samples or replacements for the full analytical datasets.

## Uncertainty and trend limits

Cluster bootstrap percentile intervals use 499 draws and seed 20261210. Whole accessions are resampled for observation medians. Paired contrasts and annual study slopes resample accession medians. Groups with fewer than six accession clusters remain without interval estimates. Dependence can persist across accessions, and intervals do not account for archive selection or measurement error.

Annual slopes use Theil–Sen applied to annual medians (≥5 records per year, ≥5 years and ≥5-year span). Spearman is omitted for constant annual medians. Repeated sites use exact archived coordinates within accession, method, exact mesh and depth band. No interpolated period is treated as observed. A fixed-coordinate slope describes the records available at that coordinate.

Regression centers transformed outcomes and predictors within accession × ocean × instrument. It excludes sparse groups and covariates with insufficient within-group accession variation, checks matrix rank, reports VIF and residual diagnostics, and uses accession-clustered intervals with largest-accession sensitivity. Basin and instrument main effects are absorbed and not independently estimated. Cyclic longitude and six-month-shifted annual harmonics avoid a longitude discontinuity and account for hemispheric timing. The model describes associations, not physical mechanisms. Exploratory intervals are not a multiple-testing controlled set of discoveries.

## Geography, settings and interpretive limits

The grid uses 72 equal longitude bins and 24 equal sin(latitude) bins. Spherical area is constant, not normalized to the fraction of a cell covered by water. The maps display observed cells, and low-support cells have separate styling. The hotspot reference requires at least 50 observations and three accessions in a basin/method/mesh/depth/period group. Cell-study medians require three records each. A candidate requires the configured observations and number of contributing studies with medians above the reference P90. Gates of 10/2, 20/3 and 30/4 test sensitivity. Candidate status does not establish persistence or a source.

The cached Natural Earth coastline is generalized and present-day. Within-protocol coastal comparisons do not identify emissions or account for the direction of currents. The offshore subtropical regions are latitude proxies, not gyre polygons. Scientific water, sediment, Beach and volunteer pellet data measure different quantities. The Beach unit-review exclusions and Nurdle Patrol named-beach eligibility are inherited. Standardized pellets per ten minutes do not establish true raw counts or individual collection rates. Freshwater classification is conservative and based on explicit named examples. Sparse geographic coverage cannot be interpreted as low pollution.
