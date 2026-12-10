# Global microplastics EDA findings

Results describe the saved analytical subsets. Counts labelled accessions are proxies for research-study independence.

## G01 Which basins can the archive describe?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Count observed rows, accession clusters and occupied equal-area cells per reported ocean.

**Finding and evidence** — Atlantic 10,671 observations / 38 accessions; Pacific 5,376 observations / 27 accessions; Indian 528 observations / 16 accessions; Arctic 385 observations / 8 accessions; Southern 27 observations / 3 accessions

**Interpretation** — The regional records are real and highly uneven. Southern Ocean medians describe very sparse cruises.

**Action** — Fund repeated, protocol-matched Southern Ocean and polar monitoring and publish coverage alongside concentrations.

**Limitations** — The Southern Ocean has 27 observations in 12 cells. Accessions are proxies for independent studies.

**Confidence** — Strongly supported.

[Figure](../figures/eda_extension/s8_ocean_profiles.png) · [Evidence table](../data/eda_extension/ocean_profiles.csv)

## G02 Do pooled ocean contrasts survive common protocol and geographic support?

**Setting and scope** — Ocean water. All ten basin pairs.

**Method** — Compare each pair in stages. Equalize shared strata and compare within the same accession and exact mesh in the strictest stage.

**Finding and evidence** — 5/10 pairs retain full protocol/geography overlap, 5/10 retain same-study overlap, and 3 supported pooled differences reverse direction.

**Interpretation** — Changes in supported data, stratum weights and study mix alter the comparisons. An overall ocean ranking has insufficient common support.

**Action** — Coordinate cross-basin studies with harmonized mesh, depth, periods and repeated sampling within shared environmental domains.

**Limitations** — Grouped matching leaves residual geography and protocol differences. The strict estimates describe overlapping accessions only.

**Confidence** — Previously apparent pattern explained by sampling bias.

[Figure](../figures/eda_extension/s9_common_support.png) · [Evidence table](../data/eda_extension/cross_ocean_common_support.csv)

## G03 Where is there repeated evidence of elevated measurements?

**Setting and scope** — Ocean water. Global equal-area grid.

**Method** — Compare the cell's contributing study medians with the basin/protocol/period P90, then change support thresholds.

**Finding and evidence** — 694 sampled cells. Candidate cell–strata at each gate: ≥10 observations/≥2 accessions: 0 of 18 supported, ≥20 observations/≥3 accessions: 0 of 2 supported, ≥30 observations/≥4 accessions: 0 of 1 supported. The highest supported relaxed-gate study-balanced median was 9.22 pieces/m³ (Pacific Ocean, cell 18:8, 80 observations, 2 accessions). 1 accession medians exceeded the protocol reference P90.

**Interpretation** — The maps separate intensity of research from recorded concentration. Sparse cells may warrant additional visits.

**Action** — Use candidate cells and support gaps to plan repeat surveys before ranking locations for intervention.

**Limitations** — Coverage maps use all water rows. The period-based candidate screen excludes date-review records. The grid includes land and unsampled water.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s10_global_spatial.png) · [Evidence table](../data/eda_extension/hotspot_threshold_sensitivity.csv)

## G04 Are offshore observations higher than coastal observations?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Pair >500 km and ≤50 km medians within accession, basin, instrument, exact mesh, depth and period.

**Finding and evidence** — Atlantic Ocean: 7 accessions, median group difference 0.0216 pieces/m³; Indian Ocean: 1 accessions, median group difference 0.0714 pieces/m³; Pacific Ocean: 4 accessions, median group difference 0.005 pieces/m³. Accession-balanced medians and 95% cluster intervals: Atlantic Ocean 0.02376 [-0.03806, 0.289] pieces/m³

**Interpretation** — The estimates compare observed, supported groups. Results may vary with location and study composition.

**Action** — Pair coastal and offshore stations along repeated standardized transects before targeting source investigations.

**Limitations** — A mapped coastline is generalized. Gradients cannot identify a land-based source. Coastal and offshore groups may use different sites.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s11_coast_distance.png) · [Evidence table](../data/eda_extension/coast_within_protocol.csv)

## G05 Are offshore subtropical proxy bands elevated?

**Setting and scope** — Ocean water. North/South Atlantic and Pacific, South Indian.

**Method** — Pair offshore 20–40° and other latitudes within each basin/hemisphere and study protocol.

**Finding and evidence** — North Atlantic: 3 accessions, median group difference 0.2283 pieces/m³; North Pacific: 4 accessions, median group difference -0.00108 pieces/m³; South Atlantic: 2 accessions, median group difference -0.2334 pieces/m³; South Pacific: 1 accessions, median group difference 0.02761 pieces/m³

**Interpretation** — The estimates compare observed, supported groups. Results may vary with location and study composition.

**Action** — Revisit elevated proxy regions using circulation-informed transects and a consistent protocol.

**Limitations** — Latitude is a proxy and the set of comparison latitudes differs by basin. Geography, currents and cruise routes still co-vary.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s12_subtropical_proxies.png) · [Evidence table](../data/eda_extension/subtropical_within_protocol.csv)

## G06 Can concentration changes be established at repeatedly sampled sites?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Use annual medians, Theil–Sen slopes and Spearman rank association with five supported years. Repeat at exact archived coordinates.

**Finding and evidence** — Atlantic Ocean: 3 protocol series; Pacific Ocean: 3 protocol series; Indian Ocean: 0 protocol series; Arctic Ocean: 1 protocol series; Southern Ocean: 0 protocol series. 0 exact-location series pass the slope gate.

**Interpretation** — Study/protocol trends can describe the sampled periods. Fixed-location evidence is much narrower.

**Action** — Maintain repeat stations, preserve coordinate precision and retain the same method through time.

**Limitations** — Temporal coverage, effort and locations change. Descriptive slopes do not establish basin-wide increases or decreases.

**Confidence** — Inconclusive.

[Figure](../figures/eda_extension/s13_basin_time.png) · [Evidence table](../data/eda_extension/ocean_study_protocol_trends.csv)

## G07 Do scientific water observations show repeatable local seasons?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Compare local summer and winter within matched accession, protocol, equal-area cell and period. Use calendar months in the tropics.

**Finding and evidence** — Atlantic Ocean: 6 accessions, median group difference -0.03632 pieces/m³; Pacific Ocean: 4 accessions, median group difference 0 pieces/m³. Accession-balanced medians and 95% cluster intervals: Atlantic Ocean -0.03632 [-2.723, 0.8254] pieces/m³

**Interpretation** — The estimates compare observed, supported groups. Results may vary with location and study composition.

**Action** — Schedule repeat visits to the same stations in all seasons and compare matching months within the tropics.

**Limitations** — Broader archive distributions mix different locations, studies and coverage. Matched cells still span broad areas.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s14_ocean_seasons.png) · [Evidence table](../data/eda_extension/season_within_protocol.csv)

## G08 Does a surface-to-intermediate difference remain within protocol?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Pair surface and >10–200 m water-sample depths within accession, instrument, mesh, cell and period.

**Finding and evidence** — No paired group met the support rule.

**Interpretation** — The estimates compare observed, supported groups. Results may vary with location and study composition.

**Action** — Measure vertically paired water samples in each basin and record mesh, filtered volume and actual collection depth.

**Limitations** — Surface nets and subsurface instruments frequently lack overlap. Sample depth and seabed depth represent different quantities.

**Confidence** — Inconclusive.

[Figure](../figures/eda_extension/s15_depth_comparisons.png) · [Evidence table](../data/eda_extension/depth_within_protocol.csv)

## G09 Where do observed sediment concentrations vary within the available study coverage?

**Setting and scope** — Ocean sediment. Atlantic, Pacific, Indian.

**Method** — Compare study/basin/site groups within the setting and inspect archived depth, period and coastal context.

**Finding and evidence** — 580 eligible observations from 18 accessions. Study/basin medians with n≥5 range from 1.633 to 2450 pieces/kg dry weight.

**Interpretation** — Spatial and depth comparisons are constrained by sparse study overlap and settings-specific sampling.

**Action** — Target repeated seabed transects before ecological interpretation.

**Limitations** — No supplied Arctic or Southern sediment observations. Concentration does not establish harm to seabed ecosystems.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s16_sediment.png) · [Evidence table](../data/eda_extension/sediment_study_ocean_profiles.csv)

## G10 Where do observed beach concentrations vary within the available study coverage?

**Setting and scope** — Scientific Beach. Atlantic, Pacific, Indian.

**Method** — Compare study/basin/site groups within the setting and inspect archived depth, period and coastal context.

**Finding and evidence** — 406 eligible observations from 5 accessions. Study/basin medians with n≥5 range from 0 to 2.184e+04 pieces/m³ of sand.

**Interpretation** — Spatial and depth comparisons are constrained by sparse study overlap and settings-specific sampling.

**Action** — Confirm elevated sites with repeat scientific sand samples before cleanup prioritization.

**Limitations** — Instrument, depth, study and site vary together. The Beach subset excludes previously flagged unverified unit conversions.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s16_beach.png) · [Evidence table](../data/eda_extension/beach_study_ocean_profiles.csv)

## G11 Do volunteer patterns extend beyond Texas and the United States?

**Setting and scope** — Nurdle Patrol. Regional volunteer searches.

**Method** — Compare country/state summaries, named freshwater text and solo ten-minute months. Sites require five visits.

**Finding and evidence** — 1,573 searches outside the US label. The named group Galveston Bay - Texas City dike has a median of 16,135 standardized pieces/10 min over 5 searches. 9 country/state groups have at least six supported solo-search months. July and October medians in standardized pieces/10 min: Texas 7 to 30 (n=159/199); South Carolina 48 to 46 (n=17/49); New York 48 to 127 (n=28/15).

**Interpretation** — Repeated local extremes support follow-up. Regional seasonality remains conditional on the sites and volunteers represented.

**Action** — Use fixed repeat sites in underrepresented regions and separate documented freshwater monitoring from coastal monitoring.

**Limitations** — One accession can contain multiple references or campaigns. Standardized values are not physical totals and unknown ocean is not freshwater evidence.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s17_regional_nurdles.png) · [Evidence table](../data/eda_extension/nurdle_region_profiles.csv)

## G12 How sensitive are basin medians to the balance of observations, cells and accessions?

**Setting and scope** — Ocean water. Five oceans.

**Method** — Compare row and group medians, repeat capped draws, and resample accession clusters.

**Finding and evidence** — Atlantic Ocean has the widest median range across these summaries: 0.4748 pieces/m³. 4 basins meet the interval gate.

**Interpretation** — These are different descriptions of the archive. Sensitivity to weighting is direct evidence that some archive summaries depend on composition.

**Action** — Publish weighting definitions and paired coverage tables alongside any basin comparison.

**Limitations** — Intervals use 499 accession resamples. Equal weights leave original sampling selection unchanged.

**Confidence** — Strongly supported.

[Figure](../figures/eda_extension/s18_weight_sensitivity.png) · [Evidence table](../data/eda_extension/weighting_and_cluster_intervals.csv)

## G13 Which associations can be estimated within study and protocol?

**Setting and scope** — Ocean water. Pooled within-accession × basin × instrument.

**Method** — Check missingness and within-group variation, fit transformed concentrations and cluster uncertainty by accession where supported.

**Finding and evidence** — exploratory association. 16755 complete supported rows and 64 accession clusters. Within-group R² 0.050. Terms omitted for limited within-group support: sample_depth, mesh.

**Interpretation** — Slopes summarize within-group associations. Study, basin and method intercept differences are conditioned out.

**Action** — Design independent sampling that separates environmental gradients from method and study route.

**Limitations** — Complete cases and within-group overlap select a subset. Residual diagnostics, collinearity and largest-accession sensitivity constrain interpretation.

**Confidence** — Exploratory.

[Figure](../figures/eda_extension/s18_multivariate.png) · [Evidence table](../data/eda_extension/multivariate_associations.csv)
