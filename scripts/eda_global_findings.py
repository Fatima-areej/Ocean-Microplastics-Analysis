"""Build the findings index and documentation from current EDA results."""
from pathlib import Path
import pandas as pd

from scripts.eda_global import BOOTSTRAPS, OCEANS, PELLETS, SEED, STUDY, VALUE


def write_findings(root, profiles, comparison, cells, hot_counts, coast_pairs, proxy_pairs,
                   study_trends, site_trends, season_pairs, depth_pairs, sediment, beach,
                   volunteer_regions, nurdle_seasons, sites, weights, intervals, model):
    root = Path(root)
    docs = root / "documentation"
    output = root / "data" / "eda_extension"
    data = []

    def finding(code, question, setting, scope, method, numeric, n, k, visual, csv,
                confidence, interpretation, action, limits):
        data.append(dict(finding_id=code,research_question=question,environmental_setting=setting,
                         scope=scope,methodology=method,numerical_evidence=numeric,observation_count=int(n),
                         independent_study_count=int(k),visualization_filename="figures/eda_extension/"+visual,
                         supporting_csv_filename="data/eda_extension/"+csv,confidence=confidence,
                         interpretation=interpretation,actionable_recommendation=action,limitations=limits))

    water_file = pd.read_csv(root/"data/analytical_ocean_water.csv",dtype={STUDY:"string"})
    n_water,k_water = len(water_file),water_file[STUDY].nunique()
    temporal_water = water_file.loc[~water_file.date_review_flag]
    south = profiles.set_index("ocean").loc["Southern Ocean"]
    coverage = "; ".join(f"{r.ocean.split()[0]} {r.n:,} observations / {r.studies} accessions"
                         for r in profiles.itertuples())
    finding("G01","Which basins can the archive describe?","Ocean water","Five oceans",
            "Count observed rows, accession clusters and occupied equal-area cells per reported ocean.",
            coverage,n_water,k_water,"s8_ocean_profiles.png","ocean_profiles.csv","Strongly supported",
            "The regional records are real and highly uneven. Southern Ocean medians describe very sparse cruises.",
            "Fund repeated, protocol-matched Southern Ocean and polar monitoring and publish coverage alongside concentrations.",
            f"The Southern Ocean has {int(south.n)} observations in {int(south.occupied_cells)} cells. Accessions are proxies for independent studies.")

    pairs = comparison[comparison.method_filter.eq("All methods")]
    strict = pairs[pairs.same_study & pairs.shared_strata.gt(0)]
    strict_pairs = strict[["ocean_a","ocean_b"]].drop_duplicates()
    def side_differences(stage):
        return pairs[pairs.stage.eq(stage)].groupby(["ocean_a","ocean_b"])["median"].apply(
            lambda s: s.iloc[1]-s.iloc[0])
    pooled = side_differences("Pooled")
    controlled = side_differences("+ Coast")
    reversal = (pooled*controlled).lt(0).sum()
    finding("G02","Do pooled ocean contrasts survive common protocol and geographic support?","Ocean water","All ten basin pairs",
            "Compare each pair in stages. Equalize shared strata and compare within the same accession and exact mesh in the strictest stage.",
            f"{controlled.notna().sum()}/10 pairs retain full protocol/geography overlap, {len(strict_pairs)}/10 retain same-study overlap, and {reversal} supported pooled differences reverse direction.",
            len(temporal_water),temporal_water[STUDY].nunique(),"s9_common_support.png","cross_ocean_common_support.csv","Previously apparent pattern explained by sampling bias",
            "Changes in supported data, stratum weights and study mix alter the comparisons. An overall ocean ranking has insufficient common support.",
            "Coordinate cross-basin studies with harmonized mesh, depth, periods and repeated sampling within shared environmental domains.",
            "Grouped matching leaves residual geography and protocol differences. The strict estimates describe overlapping accessions only.")

    counts = ", ".join(f"≥{r.min_n} observations/≥{r.min_studies} accessions: {r.candidates} of {r.supported_cell_strata} supported"
                       for r in hot_counts.itertuples())
    screen = pd.read_csv(output/"hotspot_threshold_sensitivity.csv")
    high = screen.loc[screen.min_n.eq(10) & screen.n.ge(10) & screen.studies.ge(2)].nlargest(1,"median")
    high_note = ""
    if len(high):
        hit = high.iloc[0]
        high_note = (f" The highest supported relaxed-gate study-balanced median was {hit['median']:.3g} pieces/m³ "
                     f"({hit.ocean}, cell {hit.cell}, {hit.n} observations, {hit.studies} accessions). "
                     f"{hit.studies_above_p90} accession medians exceeded the protocol reference P90.")
    finding("G03","Where is there repeated evidence of elevated measurements?","Ocean water","Global equal-area grid",
            "Compare the cell's contributing study medians with the basin/protocol/period P90, then change support thresholds.",
            f"{len(cells)} sampled cells. Candidate cell–strata at each gate: {counts}."+high_note,
            n_water,k_water,"s10_global_spatial.png","hotspot_threshold_sensitivity.csv","Exploratory",
            "The maps separate intensity of research from recorded concentration. Sparse cells may warrant additional visits.",
            "Use candidate cells and support gaps to plan repeat surveys before ranking locations for intervention.",
            "Coverage maps use all water rows. The period-based candidate screen excludes date-review records. The grid includes land and unsampled water.")

    def contrast(code, question, scope, method, table, file, fig, limit, action):
        scope_col = "basin_proxy" if "basin_proxy" in table else "ocean"
        rows = table.groupby(scope_col).agg(k=(STUDY,"nunique"),n1=("n_first","sum"),
                                           n2=("n_second","sum"),med=("difference","median"))
        result = "; ".join(f"{key}: {int(r.k)} accessions, median group difference {r.med:.4g} pieces/m³"
                           for key,r in rows.iterrows()) or "No paired group met the support rule."
        interval_name = {"G04":"offshore minus coastal","G05":"subtropical minus other",
                         "G07":"summer minus winter","G08":"intermediate minus surface"}[code]
        bounds = intervals.loc[intervals.contrast.eq(interval_name)].dropna(subset=["ci_low","ci_high"])
        if len(bounds):
            result += ". Accession-balanced medians and 95% cluster intervals: " + "; ".join(
                f"{r.scope} {r.median:.4g} [{r.ci_low:.4g}, {r.ci_high:.4g}] pieces/m³"
                for r in bounds.itertuples())
        finding(code,question,"Ocean water",scope,method,result,rows.n1.sum()+rows.n2.sum(),
                table[STUDY].nunique(),fig,file,"Exploratory" if len(table) else "Inconclusive",
                "The estimates compare observed, supported groups. Results may vary with location and study composition.",
                action,limit)

    contrast("G04","Are offshore observations higher than coastal observations?","Five oceans",
             "Pair >500 km and ≤50 km medians within accession, basin, instrument, exact mesh, depth and period.",
             coast_pairs,"coast_within_protocol.csv","s11_coast_distance.png",
             "A mapped coastline is generalized. Gradients cannot identify a land-based source. Coastal and offshore groups may use different sites.",
             "Pair coastal and offshore stations along repeated standardized transects before targeting source investigations.")
    contrast("G05","Are offshore subtropical proxy bands elevated?","North/South Atlantic and Pacific, South Indian",
             "Pair offshore 20–40° and other latitudes within each basin/hemisphere and study protocol.",
             proxy_pairs,"subtropical_within_protocol.csv","s12_subtropical_proxies.png",
             "Latitude is a proxy and the set of comparison latitudes differs by basin. Geography, currents and cruise routes still co-vary.",
             "Revisit elevated proxy regions using circulation-informed transects and a consistent protocol.")
    studies = study_trends.dropna(subset=["slope_per_year"])
    repeated = site_trends.dropna(subset=["slope_per_year"])
    by_ocean = studies.groupby("ocean").size()
    trend_detail = "; ".join(f"{ocean}: {by_ocean.get(ocean,0)} protocol series" for ocean in OCEANS)
    finding("G06","Can concentration changes be established at repeatedly sampled sites?","Ocean water","Five oceans",
            "Use annual medians, Theil–Sen slopes and Spearman rank association with five supported years. Repeat at exact archived coordinates.",
            f"{trend_detail}. {len(repeated)} exact-location series pass the slope gate.",studies.n.sum(),
            studies[STUDY].nunique(),"s13_basin_time.png","ocean_study_protocol_trends.csv","Inconclusive",
            "Study/protocol trends can describe the sampled periods. Fixed-location evidence is much narrower.",
            "Maintain repeat stations, preserve coordinate precision and retain the same method through time.",
            "Temporal coverage, effort and locations change. Descriptive slopes do not establish basin-wide increases or decreases.")
    contrast("G07","Do scientific water observations show repeatable local seasons?","Five oceans",
             "Compare local summer and winter within matched accession, protocol, equal-area cell and period. Use calendar months in the tropics.",
             season_pairs,"season_within_protocol.csv","s14_ocean_seasons.png",
             "Broader archive distributions mix different locations, studies and coverage. Matched cells still span broad areas.",
             "Schedule repeat visits to the same stations in all seasons and compare matching months within the tropics.")
    contrast("G08","Does a surface-to-intermediate difference remain within protocol?","Five oceans",
             "Pair surface and >10–200 m water-sample depths within accession, instrument, mesh, cell and period.",
             depth_pairs,"depth_within_protocol.csv","s15_depth_comparisons.png",
             "Surface nets and subsurface instruments frequently lack overlap. Sample depth and seabed depth represent different quantities.",
             "Measure vertically paired water samples in each basin and record mesh, filtered volume and actual collection depth.")

    for code, label, rows, unit in [("G09","sediment",sediment,"pieces/kg dry weight"),
                                    ("G10","beach",beach,"pieces/m³ of sand")]:
        stats = rows.groupby([STUDY,"ocean"])[VALUE].agg(["size","median"])
        supported = stats[stats["size"].ge(5)]["median"]
        finding(code,f"Where do observed {label} concentrations vary within the available study coverage?",
                "Ocean sediment" if label=="sediment" else "Scientific Beach","Atlantic, Pacific, Indian",
                "Compare study/basin/site groups within the setting and inspect archived depth, period and coastal context.",
                f"{len(rows)} eligible observations from {rows[STUDY].nunique()} accessions. Study/basin medians with n≥5 range from {supported.min():.4g} to {supported.max():.4g} {unit}.",
                len(rows),rows[STUDY].nunique(),f"s16_{label}.png",f"{label}_study_ocean_profiles.csv","Exploratory",
                "Spatial and depth comparisons are constrained by sparse study overlap and settings-specific sampling.",
                "Target repeated seabed transects before ecological interpretation." if label=="sediment" else
                "Confirm elevated sites with repeat scientific sand samples before cleanup prioritization.",
                "Instrument, depth, study and site vary together. The Beach subset excludes previously flagged unverified unit conversions." if label=="beach" else
                "No supplied Arctic or Southern sediment observations. Concentration does not establish harm to seabed ecosystems.")

    np_all = pd.read_csv(root/"data/analytical_nurdle_patrol.csv",dtype={STUDY:"string"})
    named = sites[sites.n.ge(5)].sort_values("median",ascending=False)
    lead = named.iloc[0]
    countries = np_all.country.value_counts()
    non_us = len(np_all)-countries.get("United States",0)
    regional_months = nurdle_seasons[nurdle_seasons.n.ge(10)]
    support = regional_months.groupby(["country", "state"]).sample_month.nunique()
    seasonal_examples = []
    for state in ["Texas", "South Carolina", "New York"]:
        selected = regional_months.loc[regional_months.country.eq("United States") &
                                       regional_months.state.eq(state)].set_index("sample_month")
        if {7, 10}.issubset(selected.index):
            july, october = selected.loc[7], selected.loc[10]
            seasonal_examples.append(f"{state} {july['median']:g} to {october['median']:g} "
                                     f"(n={july.n}/{october.n})")
    seasonal_note = (" July and October medians in standardized pieces/10 min: " +
                     "; ".join(seasonal_examples) + ".") if seasonal_examples else ""
    finding("G11","Do volunteer patterns extend beyond Texas and the United States?","Nurdle Patrol",
            "Regional volunteer searches","Compare country/state summaries, named freshwater text and solo ten-minute months. Sites require five visits.",
            f"{non_us:,} searches outside the US label. The named group {lead.beach_location} has a median of {lead['median']:,.0f} standardized pieces/10 min over {lead.n} searches. {support.ge(6).sum()} country/state groups have at least six supported solo-search months."+seasonal_note,
            len(np_all),np_all[STUDY].nunique(),"s17_regional_nurdles.png","nurdle_region_profiles.csv","Exploratory",
            "Repeated local extremes support follow-up. Regional seasonality remains conditional on the sites and volunteers represented.",
            "Use fixed repeat sites in underrepresented regions and separate documented freshwater monitoring from coastal monitoring.",
            "One accession can contain multiple references or campaigns. Standardized values are not physical totals and unknown ocean is not freshwater evidence.")

    largest_swing = weights.assign(span=weights[["observation_median","equal_accession_median","equal_cell_median","sampled_median"]].max(axis=1)
                                   -weights[["observation_median","equal_accession_median","equal_cell_median","sampled_median"]].min(axis=1)).nlargest(1,"span").iloc[0]
    finding("G12","How sensitive are basin medians to the balance of observations, cells and accessions?",
            "Ocean water","Five oceans","Compare row and group medians, repeat capped draws, and resample accession clusters.",
            f"{largest_swing.ocean} has the widest median range across these summaries: {largest_swing.span:.4g} pieces/m³. {weights.cluster_ci_low.notna().sum()} basins meet the interval gate.",
            weights.n.sum(),temporal_water[STUDY].nunique(),"s18_weight_sensitivity.png","weighting_and_cluster_intervals.csv","Strongly supported",
            "These are different descriptions of the archive. Sensitivity to weighting is direct evidence that some archive summaries depend on composition.",
            "Publish weighting definitions and paired coverage tables alongside any basin comparison.",
            f"Intervals use {BOOTSTRAPS} accession resamples. Equal weights leave original sampling selection unchanged.")
    model_status = model.set_index("diagnostic").value.to_dict()
    model_detail = ""
    if model_status["fit status"]=="exploratory association":
        model_detail = (f" Within-group R² {float(model_status['within-group uncentered R²']):.3f}. "
                        f"Terms omitted for limited within-group support: {model_status['excluded terms']}.")
    finding("G13","Which associations can be estimated within study and protocol?",
            "Ocean water","Pooled within-accession × basin × instrument",
            "Check missingness and within-group variation, fit transformed concentrations and cluster uncertainty by accession where supported.",
            f"{model_status['fit status']}. {model_status['analysis rows']} complete supported rows and {model_status['distinct accession clusters']} accession clusters."+model_detail,
            model_status["analysis rows"],model_status["distinct accession clusters"],
            "s18_multivariate.png","multivariate_associations.csv","Exploratory" if model_status["fit status"]=="exploratory association" else "Inconclusive",
            "Slopes summarize within-group associations. Study, basin and method intercept differences are conditioned out.",
            "Design independent sampling that separates environmental gradients from method and study route.",
            "Complete cases and within-group overlap select a subset. Residual diagnostics, collinearity and largest-accession sensitivity constrain interpretation.")

    index = pd.DataFrame(data)
    index.rename(columns={"scope":"geographical_scope","confidence":"confidence_level"}).to_csv(
        docs/"global_findings_evidence_index.csv",index=False)
    blocks = ["# Global microplastics EDA findings",
              "Results describe the saved analytical subsets. Counts labelled accessions are proxies for research-study independence."]
    for row in index.itertuples():
        blocks += [f"## {row.finding_id} {row.research_question}",
            f"**Setting and scope** — {row.environmental_setting}. {row.scope}.",
            f"**Method** — {row.methodology}", f"**Finding and evidence** — {row.numerical_evidence}",
            f"**Interpretation** — {row.interpretation}",f"**Action** — {row.actionable_recommendation}",
            f"**Limitations** — {row.limitations}",f"**Confidence** — {row.confidence}.",
            f"[Figure](../{row.visualization_filename}) · [Evidence table](../{row.supporting_csv_filename})"]
    (docs/"global_pollution_findings.md").write_text("\n\n".join(blocks)+"\n",encoding="utf-8")
    actions=["# Monitoring and research actions",
             "Prioritize repeat observations and validation before drawing intervention conclusions from exploratory records."]
    for row in index.itertuples():
        actions.append(f"- **{row.finding_id}** {row.actionable_recommendation} {row.limitations}")
    (docs/"actionable_insights.md").write_text("\n\n".join(actions)+"\n",encoding="utf-8")
    return index
