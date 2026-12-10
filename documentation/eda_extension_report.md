# Global EDA extension

The extension appends Sections 7–19 to the existing EDA. Run the notebook from the project root. Install requirements.txt and requirements-eda.txt in the notebook kernel. The existing Plotly PNG exports use Kaleido and a Chromium-based browser. The two extension HTML explorers embed Plotly and data for offline use.

| Sections | Investigation | Output |
| --- | --- | --- |
| 7–8 | Audit the legacy portfolio and profile water measurements in all five oceans | existing_eda_audit.csv, geographic_archive_coverage.csv, ocean profiles, extremes and protocol distributions |
| 9–10 | Compare common support, map coverage and test hotspot gates | cross-ocean comparison, cell summaries and hotspot threshold tables |
| 11–12 | Coast-distance and offshore subtropical proxy contrasts | coastline features and paired protocol contrasts |
| 13–15 | Trends, local seasons and water-sample depth | annual and decadal profiles, repeated-site and study slopes, seasonal and depth tables |
| 16–17 | Independent seabed, scientific Beach and regional Nurdle Patrol analyses | source-specific CSVs and plots with original units |
| 18–19 | Sensitivity, uncertainty, multivariable associations and findings | sensitivity tables, diagnostics, validation and evidence index |

Inputs are the existing analytical exports. The cleaned master supplies seabed depths by sample ID. Date analyses exclude date-review records. The scientific Beach file retains the prior numeric eligibility decision. Each setting retains its own units and concentration field. The geographic feature file is separate from approved data.

New CSVs live in data/eda_extension/. Charts and two interactive explorers live in figures/eda_extension/. The evidence index is global_findings_evidence_index.csv. Each row links methods, actual numbers, sample and accession counts, figures, tables, confidence, actions and limits.

## Priorities for interpretation

- Lead with coverage and common support. Put observation and accession counts beside each basin comparison, especially the Southern Ocean's 27 observations across three accessions. Distinguish counted observations from measured concentrations on maps.
- Show how the study and spatial weights change water concentration summaries. Use accession-balanced uncertainty where it is supported and present sparse basins as evidence gaps.
- Explain that elevated cell summaries can motivate repeat surveys. None met all of the hotspot screen requirements across the three thresholds tested, so these results cannot rank sites for intervention.
- Keep offshore and subtropical associations conditional on their observed protocols and basins. Show the positive and negative proxy contrasts together. Use repeat coastal, offshore and depth transects as monitoring priorities.
- Treat volunteer pellet observations as regional monitoring. Use the scientific Beach and sediment panels when discussing measured sand and dry sediment concentrations.

## Legacy review and corrections

- Section 2.6 and its summary now describe sums of standardized Nurdle Patrol amounts. The observed values and the 62-record calculation are preserved. Such sums do not represent verified totals of physical pellets.
- Unknown ocean labels remain unresolved. Named Great Lakes and river examples establish freshwater context only where the site label supplies evidence.
- Minimum reported positive concentration and its reciprocal are descriptive proxies. They do not recover measured filtered volumes or detection limits.
- A five-degree grid cell with median sample years within one year is broad overlap, not a paired sample. The saved net comparisons are retained with this interpretation.
- Latitude bands are accumulation proxies. A storm-window comparison and restricted Texas effort analysis retain geographic, seasonal and participation limitations.
- Within-setting observed class minima are not published boundaries. The cleaning policy withholds shared ambiguous endpoints. Positive values can occur in the water Very Low class.
- Counts and calculations are preserved apart from explicitly documented interpretation or display corrections. The exploratory notebook's original output helpers accept EDA_LEGACY_PREVIEW_DIR for isolated replay and can reuse the saved PNG counterparts of legacy interactive maps. The new interactive explorers are built independently and don't use Kaleido.

## Reproducible execution

Run all notebook cells in order. The supplementary requirements add SciPy, statsmodels, Plotly and Kaleido to the project's existing Python environment. Coastline geometry is read from the cached archive. Optional isolated replay writes legacy figure previews to the folder specified by `EDA_LEGACY_PREVIEW_DIR`; it reruns legacy calculations and HTML generation and uses the two archived static map previews. The extension rebuilds its own plots and explorers on every run.

- [Notebook validation](../data/eda_extension/extension_validation.csv) records assertions for subset reconciliation, valid distances, the antimeridian and fictional Null Island, hemisphere shifts, hotspot and trend gates, stratified coverage, Beach eligibility and embedded interactive data.
- [Offline browser checks](../data/eda_extension/interactive_validation.csv) record the actual rows and accession counts after applying combined filters, setting-specific units, range gaps and chart rendering.
- [Coastline reference](../reference_data/eda_extension/README.md) gives the source, archive version, license, geographic CRS and approximation limits.

Two fresh-kernel runs completed all 49 code cells. The notebook records 13 passing checks. Nine offline browser checks passed across the two explorers. Independent reads of the CSVs reproduced the 20 capped draws, four reported basin bootstrap intervals and all three hotspot gates. The 28,588 analytical sample IDs reconcile with the eligible cleaned-master records. File hashes confirm preservation of the raw, cleaned and analytical extracts, the original figure files and the explanatory notebook. Legacy tabular results agree with the original notebook after accounting for the documented wording changes.
