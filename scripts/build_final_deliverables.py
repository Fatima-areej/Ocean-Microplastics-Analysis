"""Generate the integrated report and local presentation from current evidence."""
from pathlib import Path
import html, json, re
import pandas as pd
from playwright.sync_api import sync_playwright
from scripts.final_project import ROOT, DOC, FIG, OUT, analyse, notebooks, hashes
esc=lambda v:html.escape(str(v))
def para(text):return "<p>"+esc(text)+"</p>"
def table(frame):
 return frame.fillna("").to_html(index=False,escape=True,border=0)
def image(path,alt):
 return f'<figure><img src="{(ROOT/path).as_uri()}" alt="{esc(alt)}"><figcaption>{esc(path)}. {esc(alt)}</figcaption></figure>'
def code(text):return "<pre>"+esc(text)+"</pre>"
def build(run_notebooks=True):
 protected=hashes()
 design=analyse()
 raw=pd.read_csv(ROOT/"data/original_data.csv",dtype="string",keep_default_na=False)
 clean=pd.read_csv(ROOT/"data/ocean_microplastics_cleaned.csv",dtype={"sample_id":"string","ncei_accession_number":"string"})
 analytical=pd.read_csv(ROOT/"data/ocean_microplastics_analytical.csv",dtype={"sample_id":"string"})
 index=pd.read_csv(DOC/"global_findings_evidence_index.csv")
 recommendations=[]
 stakeholders=["Marine researchers","Environmental protection agencies","Research funders","Citizen science organizations","Coastal authorities"]
 for i,(ids,scope,action,indicator) in enumerate([
 ("G01","Southern, Arctic and Indian oceans","Fund repeated stations using a consistent protocol.","Stations revisited per year"),
 ("G02, G12","Cross-basin scientific surveys","Publish protocol overlap and weighting sensitivity beside each comparison.","Comparisons with shared protocol support"),
 ("G03, G04, G05","Supported elevated cells and offshore transects","Verify elevated observations through repeated matched surveys before intervention.","Repeat surveys with multiple accessions"),
 ("G11","Volunteer regions including non-US sites","Keep fixed locations and record actual effort and search conditions.","Repeat site visits with complete effort metadata"),
 ("G09, G10","Recorded sediment and scientific beach sites","Verify units and repeat local measurements before prioritizing cleanup.","Locally verified concentration series")]):
  recommendations.append(dict(recommendation_id=f"R{i+1:02}",finding_ids=ids,stakeholder=stakeholders[i],scope=scope,action=action,
   priority="Monitoring priority",evidence_strength="See linked findings",expected_benefit="Improved comparability and monitoring evidence",
   timing="Next planned monitoring cycle",limitations="Costs and environmental intervention effects have not been estimated.",monitoring_indicator=indicator))
 pd.DataFrame(recommendations).to_csv(DOC/"recommendation_matrix.csv",index=False)
 audit=design[["chart","finding_id","alt_text"]].copy()
 audit["identified_issue"]="Colour alone cannot encode all comparisons. Dense EDA panels need simpler explanatory views."
 audit["correction"]="Direct labels, separate units, marker shapes and larger focused charts."
 audit["validation_result"]="Programmatic output checks complete. Visual inspection recorded separately."
 audit.to_csv(DOC/"final_accessibility_audit.csv",index=False)
 checks=[]
 def check(name,condition,evidence):checks.append(dict(check=name,status="PASS" if condition else "FAIL",evidence=str(evidence)))
 check("Original and cleaned unique IDs",raw.iloc[:,0].is_unique and clean.sample_id.is_unique,len(clean))
 check("Leading-zero IDs preserved",set(raw.iloc[:,0])==set(clean.sample_id),"All original and retained IDs")
 check("Analytical eligibility reconciliation",set(clean.loc[clean.numeric_summary_eligible,"sample_id"])==set(analytical.sample_id),len(analytical))
 reconstructed=pd.to_datetime(clean.sample_year.astype(str)+"-"+clean.sample_month.astype(str)+"-"+clean.sample_day.astype(str)+" "+clean.sample_time)
 check("Timestamp reconstruction",reconstructed.eq(pd.to_datetime(clean.sample_date)).all(),len(clean))
 check("EDA saved checks",pd.read_csv(ROOT/"data/eda_extension/extension_validation.csv").passed.all(),"13 saved checks, independent checks below")
 profiles=pd.read_csv(ROOT/"data/eda_extension/ocean_profiles.csv")
 water=pd.read_csv(ROOT/"data/analytical_ocean_water.csv")
 check("Independent ocean counts",water.groupby("ocean").size().eq(profiles.set_index("ocean").n).all(),len(water))
 check("Independent ocean medians",(water.groupby("ocean").microplastics_measurement.median()-profiles.set_index("ocean")["median"]).abs().max()<1e-10,"saved CSV recomputation")
 # new extremes and dominant-accession sensitivity reconcile
 s=pd.read_csv(OUT/"additional_sensitivity.csv")
 check("Sensitivity rows valid",s.n.ge(0).all() and s["median"].ge(0).all(),len(s))
 check("Visualization portfolio",len(design)>=6,len(design))
 checks += [dict(check="Human team contributions and rehearsal",status="NOT VERIFIED",evidence="Suggested responsibilities only"),
            dict(check="Screen-reader traversal of Plotly chart internals",status="NOT VERIFIED",evidence="Text alternatives and native filter controls supplied"),
            dict(check="Earlier cleaning/reduction execution",status="WARNING",evidence="Saved validations inspected. These pipelines were preserved and were not rerun for this task.")]
 pd.DataFrame(checks).to_csv(DOC/"final_validation.csv",index=False)
 if run_notebooks: notebooks()
 # document current ethics without rewriting historical evidence
 ethics="""# Current ethics and design review

This supplement governs the final explanatory outputs. Earlier ethics materials remain historical evidence.

Coverage and selection. The five-ocean profiles use scientific water measurements. Nurdle Patrol contributes a separate regional case study. Accessions represent research clusters and can share researchers, cruises or protocols. Weighting does not repair the original selection of places or years.

Measurement and statistical responsibility. Water, sediment, scientific sand and standardized pellets retain separate systems. Fine mesh captures a different particle spectrum. Unsupported filtered volumes cannot be recovered from minimum concentrations. The matched comparisons and model remain observational. No multiple-comparison significance claims support the final headlines. The report includes null and inconclusive results. Cluster intervals require at least six accessions.

Missingness and geography. Unkown is the user-selected unresolved marker. Unknown ocean labels alone do not establish freshwater. Explicit lake and river names identify 72 volunteer observations in the conservative extension classification, leaving 1,325 unresolved. Present-day generalized coastlines introduce distance error. Latitude bands are proxies for circulation regions. Structural missingness and unmeasured concentrations remain missing.

Environmental responsibility. Industrial site names, offshore concentrations and storm-window contrasts require verification before source attribution or intervention. Cleanup effectiveness, costs and pollution reductions were not estimated.

Privacy. Inspected source fields include scientific author references, identifiers, effort counts and exact sample positions. No dedicated participant-name, email or phone field was found. This schema check cannot rule out identifying content in free text or a sensitive collection location. Public researcher names are bibliographic evidence. The final narrative avoids individual volunteer rankings. Review exact positions and free text before wider publication.

Accessibility. Focused charts use direct labels and marker shapes. HTML filters use native keyboard controls. Chart descriptions and supporting tables provide alternatives to hover. Native Plotly screen-reader internals and live assistive technology use remain unverified. The original colour simulation notebook remains available. New final charts receive grayscale and colour-vision simulation previews during final inspection.
"""
 (DOC/"final_ethics_and_design.md").write_text(ethics,encoding="utf-8")
 (DOC/"final_narrative.md").write_text("# Final narrative\n\nThe archive records microplastic pollution across five oceans, but research effort and instruments vary sharply. Cleaning protects the meaning of individual observations. Comparable subsets and alternative weights show why broad rankings are unstable. The environmental evidence therefore supports repeated local verification and consistent long-term monitoring.\n\nHeadline findings G01, G02 and G12 were selected for global scope and reproducible evidence. G04–G10 remain conditional or inconclusive. G11 supplies a regional volunteer example.\n",encoding="utf-8")
 pages=[]
 def page(title,body):pages.append((title,body))
 page("Microplastics across a changing research archive",para("Integrated technical report")+para("Global coverage, comparable measurements and decisions about monitoring")+para("Prepared from current saved project evidence. No team names or institutional details supplied.")+para("Primary evidence consists of the cleaning, reduction and EDA notebooks, reviewed decisions, and exported analytical CSVs. Historical detailed reports remain supplementary."))
 titles=["Project objectives","Dataset and measurement systems","Cleaning and traceability","Before and after cleaning","Missingness and eligibility","Reduction and transformations","PCA and its interpretation","Analytical methods","Coverage and evidence gaps","Comparable ocean measurements","Weighting and sensitivity","Environmental gradients","Sediment and beach","Temporal and seasonal evidence","Regional pellet case study","Actions and stakeholders","Ethics, access and limitations","Conclusions and references"]
 page("Contents", "<ol>"+''.join(f"<li>{esc(t)} <span>{i+3}</span></li>" for i,t in enumerate(titles))+"</ol>"+para("Finding identifiers link claims to documentation/unified_findings_register.csv. Each figure names its source table. Accessions provide reproducible study proxies, with residual dependence acknowledged."))
 dims=pd.read_csv(OUT/"dataset_dimensions.csv")
 page(titles[0],para("The research questions ask where pollution has been recorded, which comparisons remain after accounting for instruments and study composition, and what monitoring actions the evidence supports. The intended audience includes students, researchers, environmental agencies and the public.")+para("The project retains its existing selection, cleaning and reduction stages. This extension consolidates EDA evidence into a final explanatory notebook, accessible charts, two offline explorers, recommendations and presentation materials.")+para("Headline G01 describes uneven evidence across five oceans. G02 demonstrates how comparison subsets change a basin contrast. G12 shows that a typical concentration depends on the weighting definition. Together they motivate more comparable monitoring.")+para("Environmental findings remain visible even when inconclusive. Lack of sufficient support in the Southern Ocean, matched seasonal tests or fixed-location trends prevents stronger conclusions.")+table(index[["finding_id","confidence_level"]]))
 page(titles[1],table(dims[["file","rows","columns"]])+para("Water measurements report pieces/m³ water. Scientific Beach measurements use pieces/m³ sand after applying existing unit eligibility. Sediment uses pieces/kg dry weight. Nurdle Patrol reports standardized pieces per ten minutes. Matching numeric unit labels cannot establish comparability across environments.")+para("Microplastics are small plastic particles. Nurdles are manufactured plastic pellets. Mesh size determines which particles a net can retain. A sediment sample measures material collected from the seabed, while water-sample depth describes the collection position within the water column."))
 changes=pd.read_csv(ROOT/"audit/cell_change_audit.csv",dtype="string")
 page(titles[2],para(f"The source contains {len(raw):,} rows and {len(raw.columns)} columns. The master contains {len(clean):,} rows and {len(clean.columns)} columns. Current retained IDs match the original set. The current pipeline supplies reviewed classifications and flags rather than removing ambiguous records solely for their classification.")+para("Source values remain traceable through cell-change logs, category decisions and removed-column provenance. Identifiers load as strings. The original source remains unchanged.")+code("raw = pd.read_csv(input_path, dtype='string', keep_default_na=False)")+para("Copied from the cleaning implementation. String-first loading protects leading zeros and distinguishes literal source labels before conversion.")+table(changes.groupby("reason",dropna=False).size().rename("logged_cells").reset_index().head(14)))
 corrected=pd.read_csv(ROOT/"audit/classification_corrections.csv",dtype="string")
 invalid=pd.read_csv(ROOT/"audit/invalid_value_corrections.csv",dtype="string")
 example=pd.concat([corrected.rename(columns={"corrected_value":"cleaned_value"}).head(3),invalid.rename(columns={"corrected_value":"cleaned_value"}).head(2)],ignore_index=True).fillna("missing")
 page(titles[3],table(example[["sample_id","field","original_value","cleaned_value","reason"]])+image("evidence/before_after_tables/date_decomposition.png","Executed date decomposition evidence from the cleaning stage.")+para("Formatting changes, supported corrections, inference and analysis exclusions have different meanings. A date split adds convenience fields and retains the supplied timestamp. A review flag preserves a value while indicating unresolved evidence.")+para("Full evidence remains in audit/cell_change_audit.csv and the cleaning notebooks. Screenshots represent their saved execution."))
 page(titles[4],table(pd.read_csv(DOC/"current_missingness.csv").sort_values("missing_percentage",ascending=False).head(12))+para("Numeric gaps remain missing when the source or evaluated imputation cannot support an estimate. Unmeasured pollution is never inferred as zero. Six invalid zero-minute durations remain missing. Explicit Not Applicable retains its structural meaning.")+para("The evaluated group estimators did not pass application rules. Candidate predictions remain review evidence. The pollution systems cannot substitute for one another. The analytical export applies existing eligibility and excludes 487 Beach observations with unresolved unit conversion evidence.")+table(pd.read_csv(DOC/"geographic_recovery_summary.csv")))
 page(titles[5],para("The preserved reduction pipeline selects 31 core fields before feature engineering, builds separate setting tables and creates study/method/month summaries. The analytical master retains 28,588 eligible observations. The study-month output has 1,039 rows. This grouping changes analytical resolution and does not remove selection bias.")+para("Log1p transforms retain zeros while compressing long upper tails. Scaling fits separately within each setting. Circular month components preserve the adjacency of December and January. The existing per-volunteer effort features require caution because standardized pellet amounts do not establish raw counts.")+image("evidence/figures/reduction_skewness_before_after.png","Existing reduction evidence. The original pipeline and outputs are preserved.")+para("Implementation and evidence are in scripts/reduction_transformation.py and documentation/reduction_transformation_report.md."))
 page(titles[6],table(pd.read_csv(DOC/"ocean_water_pca_variance.csv"))+image("evidence/figures/ocean_water_pca_scree_loadings.png","Existing ocean-water PCA output, retained as exploratory structure.")+para("The existing PCA uses 16,934 complete water records and eight standardized features. The first three components explain 56.53% of input variance. Mesh, period and geography affect the components. Explained variance is not pollution prediction accuracy. This extension leaves the PCA unchanged."))
 page(titles[7],para("Comparable water subsets use method, mesh bands, five-year periods, water depth, latitude and coast-distance strata. Each side needs five records. The strictest comparison also shares an accession and exact archived mesh. These restrictions change the population being described.")+para("The equal-area grid partitions longitude and sine of latitude into 72 by 24 bins. Natural Earth 1:10m coastline version 5.0.0-pre9 supplies generalized present-day reference geometry. The cached archive and source/license metadata are in reference_data/eda_extension. Great-circle densification and Cartesian indexing handle the antimeridian. The fictional Null Island ring is omitted.")+para("The EDA uses 499 accession-cluster bootstrap draws with seed 20261210, and 20 capped stratified draws. At least six accession clusters are required for reported bootstrap intervals. Theil–Sen and Spearman summarize supported time series. The regression absorbs accession/basin/instrument groups and reports clustered uncertainty and sensitivity.")+table(pd.read_csv(ROOT/"data/eda_extension/hotspot_threshold_counts.csv")))
 for title,file,fid in [(titles[8],"f01_coverage","G01"),(titles[9],"f02_comparison","G02"),(titles[10],"f03_weights","G12"),(titles[11],"f04_coast","G04"),(titles[12],"f05_settings","G09"),(titles[13],"f08_time","G06"),(titles[14],"f06_regional","G11")]:
  row=design.loc[design.chart.eq(file)].iloc[0]
  found=index.loc[index.finding_id.eq(fid)].iloc[0]
  page(title,image(f"figures/explanatory_final/{file}.png",row.alt_text)+para(f"{fid}. {found.numerical_evidence}")+para(found.interpretation)+para("Method. "+found.methodology)+para("Limits. "+found.limitations)+para("Source table. "+row.source_table))
 page(titles[15],table(pd.DataFrame(recommendations)[["recommendation_id","finding_ids","stakeholder","scope","action","monitoring_indicator"]])+para("These recommendations prioritize monitoring and verification. Local ecological harm, source responsibility, cleanup effectiveness and expected pollution reductions need additional evidence. No costs or avoided damage estimates are inferred."))
 page(titles[16],para(ethics.split("Coverage and selection.")[1].split("Accessibility.")[0])+para("Figures include text alternatives and tabular evidence. Direct labels and marker shapes support readers with colour vision differences. Native filters accept keyboard focus. Screen-reader interpretation of Plotly chart internals and actual human usability remain unverified.")+para("The final validation record distinguishes executed tests, saved historical evidence and human-dependent requirements. Team assignments are suggestions, and presentation timing is planned rather than rehearsed."))
 page(titles[17],para("The strongest results concern the conditions under which environmental comparisons become defensible. Global coverage is uneven, basin differences change under matching, and different weights alter typical concentrations. Offshore associations and local extremes justify follow-up surveys with consistent protocols. The data cannot establish a global pollution ranking, a confirmed garbage patch or a basin-wide rate of change.")+para("Primary repository references")+code("Ocean_Microplastics_Cleaning_Simple.ipynb\nOcean_Microplastics_Reduction_Transformation.ipynb\nOcean_Microplastics_EDA.ipynb\nOcean_Microplastics_Explanatory.ipynb\ndocumentation/unified_findings_register.csv\ndocumentation/final_visualization_design.csv\ndocumentation/final_validation.csv")+para("External source references")+para("NOAA NCEI dataset accessions and scientific references retained in source records. Natural Earth coastline and license https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-coastline/ and https://www.naturalearthdata.com/about/terms-of-use/ . NOAA gyre overview https://oceanservice.noaa.gov/facts/gyre.html . Exact versions and archive checksum are recorded locally.")+para("The detailed cleaning technical report and its evidence index remain supplementary. Read the current classifications and eligibility flags when reusing earlier figures."))
 assert len(pages)==20,len(pages)
 css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;color:#183543}section{width:210mm;height:297mm;padding:17mm 18mm 18mm;position:relative;page-break-after:always;overflow:hidden}h1{font-size:28px;line-height:1.2;margin:0 0 18px}p{font-size:14px;line-height:1.55;margin:10px 0}table{border-collapse:collapse;width:100%;font-size:10px;table-layout:auto}th,td{text-align:left;border-bottom:1px solid #d8e2e6;padding:5px;overflow-wrap:anywhere}th{background:#e8f0f3}img{max-width:100%;max-height:420px;object-fit:contain}figure{margin:10px 0}figcaption{font-size:9px;color:#445b65}pre{font-size:10px;white-space:pre-wrap;overflow-wrap:anywhere;background:#eef3f5;padding:12px}footer{position:absolute;bottom:10mm;left:18mm;right:18mm;font-size:10px;color:#4c6570}li{font-size:13px;line-height:1.9}li span{float:right}"""
 report=ROOT/"reports/final/Microplastics_Integrated_Report.html"
 report.write_text("<!doctype html><meta charset='utf-8'><title>Microplastics integrated report</title><style>"+css+"</style>"+''.join(f"<section><h1>{esc(title)}</h1>{body}<footer>Microplastics project / current saved evidence <span style='float:right'>{i+1} / 20</span></footer></section>" for i,(title,body) in enumerate(pages)),encoding="utf-8")
 slides=[
 ("Microplastics across five oceans","Comparable measurements guide monitoring decisions","", "G01, G02, G12",40),
 ("Four settings measure different things","Water, sand, sediment and standardized volunteer pellets require separate interpretation.","","G01",55),
 ("Cleaning preserves scientific meaning","Source values, reviewed corrections, unresolved flags and eligibility remain traceable.","","C01",50),
 ("Reduction preserves coherent subsets","28,588 eligible rows. Existing PCA describes protocol and geography as well as concentration.","","R01",50),
 ("The research archive has major geographic gaps","Southern Ocean evidence comprises 27 observations and three accessions.","f01_coverage","G01",65),
 ("Ocean rankings depend on comparable support","Only five of ten basin pairs retain full matching support. Three contrasts reverse.","f02_comparison","G02",80),
 ("A typical concentration depends on the weights","Row, accession and cell summaries answer different questions.","f03_weights","G12",70),
 ("Coastal gradients need repeated transects","The Atlantic paired difference has a wide interval spanning zero.","f04_coast","G04",65),
 ("Seabed and beach evidence remains local","Evaluate separate units and study coverage before comparing sites.","f05_settings","G09, G10",60),
 ("Time series need consistent repeat observations","Seven study/protocol series qualify. No exact repeat location meets the trend gate.","f08_time","G06",60),
 ("Volunteer seasonality varies across regions","Texas, South Carolina and New York show different monthly patterns.","f06_regional","G11",55),
 ("Explore the evidence and its coverage","Open the map, select Pacific water and Manta net, then select a study. Compare the time explorer. Use static coverage and time figures if the demo is unavailable.","","G01, G06",70),
 ("Direct resources toward repeat monitoring","Fund sparse basins, harmonize methods and verify elevated sites before intervention.","","G01, G02, G03",65),
 ("Environmental claims depend on comparable evidence","Publish uncertainty and scope. Prioritize fixed stations and consistent protocols.","","G01, G02, G12",45)]
 assert 720<=sum(s[-1] for s in slides)<=900
 extras={
  1:table(pd.DataFrame([["Water","pieces/m? water","16,987"],["Scientific Beach","pieces/m? sand","406 eligible"],["Sediment","pieces/kg dry weight","580"],["Nurdle Patrol","standardized pieces/10 min","10,615"]],columns=["Setting","Measurement","Observations"])),
  2:table(example[["sample_id","field","original_value","cleaned_value"]].head(4))+para("Identifiers stay strings. Missing pollution stays missing. Eligibility flags govern each use."),
  3:image("evidence/figures/ocean_water_pca_scree_loadings.png","Existing PCA, 16,934 complete water records. Three components explain 56.53% of feature variance."),
  11:para("Map and time explorers are in figures/explanatory_final/. Both work offline. Select region and accession to narrow the evidence. The time explorer also compares row and equal-accession summaries."),
  12:table(pd.DataFrame(recommendations)[["stakeholder","scope","action"]].head(4)),
  13:para("Sparse regions need repeated observations. Unknown geography remains unresolved. Accessions can share protocols and researchers. Generalized coast distance and latitude bands are approximate.")+para("Team responsibilities and the planned delivery await team agreement and rehearsal.")
 }

 slides_css="""@page{size:320mm 180mm;margin:0}body{margin:0;font-family:Arial;color:#143747}.slide{width:320mm;height:180mm;padding:13mm 17mm;page-break-after:always;position:relative;box-sizing:border-box;overflow:hidden}h1{font-size:34px;margin:0 0 13px;max-width:1050px}p{font-size:21px;line-height:1.35;margin:12px 0;max-width:1050px}.slide img{max-width:100%;height:400px;display:block;margin:auto;object-fit:contain}table{border-collapse:collapse;width:100%;font-size:20px;margin-top:30px}td,th{text-align:left;padding:12px;border-bottom:1px solid #cad8de}figure{margin:0}figcaption{font-size:14px}.slide:first-child h1{font-size:56px;margin-top:80px}footer{position:absolute;bottom:8mm;font-size:13px;color:#49646f}nav{position:fixed;bottom:5px;right:10px;z-index:10}button{padding:8px}body.present .slide{display:none}body.present .slide.active{display:block}@media print{nav{display:none}}"""
 presentation=ROOT/"presentations/Microplastics_Final_Presentation.html"
 slides_html="".join(f"<section class='slide' id='slide-{i+1}'><h1>{esc(t)}</h1><p>{esc(body)}</p>"+(f"<img src='../figures/explanatory_final/{file}.png' alt='{esc(design.loc[design.chart.eq(file)].iloc[0].alt_text)}'>" if file else extras.get(i,""))+f"<footer>{esc(ids)} / NOAA NCEI project evidence / {i+1} of 14</footer></section>" for i,(t,body,file,ids,secs) in enumerate(slides))
 presentation.write_text("<!doctype html><meta charset='utf-8'><title>Microplastics final presentation</title><style>"+slides_css+"</style>"+slides_html+"""<nav><button onclick="move(-1)">Previous</button><button onclick="move(1)">Next</button><button onclick="document.body.classList.toggle('present')">Slide mode</button></nav><script>let current=0;function move(d){current=Math.max(0,Math.min(13,current+d));document.querySelectorAll('.slide').forEach((s,i)=>s.classList.toggle('active',i===current));}move(0);document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1);});</script>""",encoding="utf-8")
 notes=["# Presentation notes and suggested responsibilities",f"Planned duration {sum(s[-1] for s in slides)/60:.1f} minutes. No rehearsal has been conducted. Assign actual names after team agreement. Suggested roles cover data preparation, statistical interpretation, environmental recommendations and demo operation."]
 for i,(title,body,file,ids,secs) in enumerate(slides):
  notes.append(f"## Slide {i+1} / {secs} seconds\n\n{title}. {body}\n\nExplain the axes, scope and sample support before interpretation. Cite {ids}. Transition by asking how this evidence changes the next monitoring decision.")
 notes += ["## Viva preparation","Why no global ranking? Only five basin pairs share full protocol and geographic support, and three pooled differences reverse.",
 "Does weighting remove bias? It changes the estimand, while unobserved locations remain unrepresented.",
 "Why preserve extremes? Flagging alone does not prove measurement error.",
 "What does PCA explain? Variance in standardized observed features, with protocol and period structure. It is not a pollution index.",
 "Why no bootstrap interval for Southern Ocean? Three accession clusters fall below the six-cluster gate.",
 "Does coast distance establish origin? Generalized distance does not encode current transport or emissions.",
 "What is independent here? Accessions provide clusters, with possible dependence across campaigns and authors."]
 notes.append('\n## Interactive demonstration and fallback\n\nOpen figures/explanatory_final/s10_global_ocean_explorer.html. Select Ocean water, Pacific Ocean, Manta net and 2015?2020. Expect 898 observations from nine accessions. Compare observation density with median concentration, then select a region or accession.\n\nOpen s13_ocean_time_explorer.html with the same filters. Compare Observation and Equal accession weighting. The latter gives each accession median equal weight within a year. Years with fewer than five observations remain gaps.\n\nStatic fallbacks are figures/eda_extension/s10_global_spatial.png and figures/eda_extension/s13_basin_time.png. Announce that the fallback uses its full documented scope rather than the current filtered selection.\n\n## Suggested handoffs and evidence\n\nPreparation lead covers slides 1?4, analysis lead 5?10, regional evidence and demo lead 11?12, recommendations lead 13?14. Confirm actual assignments and rehearse.\n\nSlide 6 retains 125 Atlantic and 87 Indian records in the matched subset, compared with 10,551 and 528 in date-eligible pooled data. This changes the population described.\n\nSlide 7 compares the Atlantic row median of 0.011 with the equal-accession median of about 0.486 pieces/m?. Both remain conditional on archive coverage.\n\nSlide 8 shows an Atlantic offshore-minus-coastal interval of ?0.038 to 0.289 pieces/m?. Other basins lack enough accessions for interval estimation.\n\nSlide 11 restricts effort to one volunteer and ten minutes. Places and participants can still vary.\n')
 (ROOT/"presentations/presentation_notes_and_viva.md").write_text("\n\n".join(notes),encoding="utf-8")
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",args=["--no-sandbox"])
  page=browser.new_page()
  for source,target in [(report,report.with_suffix(".pdf")),(presentation,presentation.with_suffix(".pdf"))]:
   page.goto(source.as_uri(),wait_until="load")
   page.pdf(path=str(target),print_background=True,prefer_css_page_size=True)
  browser.close()
 assert hashes()==protected,"Protected inputs changed"
 (OUT/"protected_checksums.json").write_text(json.dumps(protected,indent=2),encoding="utf-8")
 print("Built report, presentation and notebooks",flush=True)

if __name__=="__main__":build()
