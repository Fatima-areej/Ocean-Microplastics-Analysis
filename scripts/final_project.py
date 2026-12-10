"""Build the final communication outputs from saved analytical evidence."""
from pathlib import Path
import hashlib, json, re, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
from nbclient import NotebookClient

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data/post_reduction"
FIG=ROOT/"figures/explanatory_final"
DOC=ROOT/"documentation"
for folder in [OUT,FIG,ROOT/"presentations",ROOT/"reports/final"]: folder.mkdir(parents=True,exist_ok=True)
def read(path): return pd.read_csv(ROOT/path,dtype={"sample_id":"string","ncei_accession_number":"string"})
def hashes():
    files=[*ROOT.glob("data/*.csv"),*ROOT.glob("audit/*"),*ROOT.glob("figures/explanatory_draft/*"),
           ROOT/"Ocean_Microplastics_Reduction_Transformation.ipynb",*ROOT.glob("Ocean_Microplastics_Cleaning*.ipynb")]
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()}

def analyse():
    water=read("data/analytical_ocean_water.csv")
    index=read("documentation/global_findings_evidence_index.csv")
    index["finding_type"]=["Descriptive","Diagnostic","Environmental","Environmental","Environmental","Environmental","Environmental","Environmental","Environmental","Environmental","Descriptive","Diagnostic","Diagnostic"]
    index["variables"]=index.research_question
    index["effect_size"]="see numerical_evidence and supporting CSV"
    index["uncertainty"]="see supporting CSV; intervals withheld below six accession clusters"
    index["alternative_explanations"]="Study routes, instrument, period and location composition can co-vary."
    index["confidence_level"]=index.confidence_level.replace({"Previously apparent pattern explained by sampling bias":"Unsupported after controlling for bias"})
    index["headline"]=index.finding_id.isin(["G01","G02","G12"])
    index["selection_reason"]=np.where(index.headline,"Direct reproducible evidence, global scope and a clear consequence for monitoring.","Conditional environmental evidence or insufficient independent support for a headline.")
    # retain original findings in the inventory with their present interpretation
    text=(DOC/"eda_findings.md").read_text(encoding="utf-8")
    legacy=[]
    for line in text.splitlines():
        match=re.match(r"\| (\d\.\d) \| (.*?) \| (.*?) \| (.*?) \|",line)
        if match:
            number,claim,evidence,status=match.groups()
            legacy.append(dict(finding_id="L"+number,research_question=claim,environmental_setting="See original section",
                geographical_scope="Scope stated in finding",numerical_evidence=claim,methodology=evidence,
                confidence_level="Exploratory" if "care" in status.lower() else "Moderately supported",
                interpretation=claim,limitations="Historical finding. Read current G findings before generalization.",
                visualization_filename="figures/eda",supporting_csv_filename="documentation/eda_findings.md",
                finding_type="Diagnostic",alternative_explanations="See original EDA and current matched comparisons.",
                headline=False,selection_reason="Historical context. Current global evidence takes priority."))
    legacy.extend([
        dict(finding_id="C01",research_question="Which approved cleaning changes affect scientific interpretation?",
             environmental_setting="All source settings",geographical_scope="Archive",observation_count=29075,
             numerical_evidence="Six zero durations cleared. Two contradictory class labels corrected from source evidence. All 29,075 IDs retained.",
             methodology="Reviewed source corrections and cell-change provenance",confidence_level="Strongly supported",
             supporting_csv_filename="audit/classification_corrections.csv",visualization_filename="evidence/before_after_tables/date_decomposition.png",
             interpretation="Reviewed corrections differ from formatting and eligibility flags.",limitations="Saved cleaning evidence. Cleaning pipeline preserved.",
             finding_type="Diagnostic",actionable_recommendation="Use the explicit schema and eligibility flags."),
        dict(finding_id="R01",research_question="What does the existing subset PCA retain?",
             environmental_setting="Ocean water",geographical_scope="Archive",observation_count=16934,
             numerical_evidence="Three components explain 56.53% of standardized feature variance in the complete-case water subset.",
             methodology="Existing standardized subset PCA",confidence_level="Moderately supported",
             supporting_csv_filename="documentation/ocean_water_pca_variance.csv",visualization_filename="evidence/figures/ocean_water_pca_scree_loadings.png",
             interpretation="Components capture observed multivariate structure.",limitations="Protocol and period confounding. Missing-depth records excluded.",
             finding_type="Descriptive",actionable_recommendation="Interpret loadings and subset membership alongside the scores.")
    ])
    register=pd.concat([index,pd.DataFrame(legacy)],ignore_index=True)
    register.to_csv(DOC/"unified_findings_register.csv",index=False)
    (DOC/"unified_findings_register.md").write_text("# Unified findings register\n\nHistorical L findings retain their recorded wording and current interpretation. Missing legacy sample sizes require the original notebook context. G findings link to computed evidence.\n\n"+"\n\n".join(f"## {r.finding_id}\n\n{r.numerical_evidence}\n\nEvidence strength {r.confidence_level}. {r.limitations}" for r in register.itertuples()),encoding="utf-8")
    # new sensitivity estimates preserve every approved observation
    results=[]
    field="microplastics_measurement"; study="ncei_accession_number"
    use=water.loc[~water.date_review_flag]
    features=read("data/eda_extension/coast_distance_features.csv")
    for ocean,group in use.groupby("ocean"):
        largest=group[study].value_counts().index[0]
        for label,part in [("All date-eligible",group),("Exclude flagged extremes",group.loc[~group.outlier_review_flag]),("Exclude dominant accession",group.loc[group[study].ne(largest)])]:
            results.append(dict(ocean=ocean,restriction=label,n=len(part),studies=part[study].nunique(),median=part[field].median(),
                removed_accession=largest if label.endswith("accession") else "",interpretation="Sensitivity restriction, no approved rows removed"))
    sensitivity=pd.DataFrame(results)
    sensitivity.to_csv(OUT/"additional_sensitivity.csv",index=False)
    shape=[]
    for path in sorted(ROOT.glob("data/*.csv")):
        frame=read(path.relative_to(ROOT))
        shape.append(dict(file=str(path.relative_to(ROOT)),rows=len(frame),columns=len(frame.columns)))
    pd.DataFrame(shape).to_csv(OUT/"dataset_dimensions.csv",index=False)
    # eight focused charts use exact saved evidence
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"axes.spines.top":False,"axes.spines.right":False})
    portfolio=[]
    def save(fig,name,title,finding,source,encoding,alt,limits):
        fig.suptitle(title,fontsize=19,fontweight="bold",color="#143747")
        fig.text(.02,.015,f"{finding}   NOAA NCEI project exports. Accessions are study proxies.",fontsize=9)
        fig.tight_layout(rect=(0,.065,1,.91))
        fig.savefig(FIG/(name+".png"),dpi=170)
        plt.close(fig)
        portfolio.append(dict(chart=name,title=title,finding_id=finding,source_table=source,encoding=encoding,
            scale="Explicit on axis",aggregation="See axis and supporting evidence",eligibility="Existing numeric eligibility; date review excluded in temporal comparisons",
            alt_text=alt,limitations=limits,accessibility="Direct labels, position and markers supplement colour. Static PNG available.",
            rationale="Position supports precise comparisons. Direct labels reduce dependence on colour."))
    profiles=read("data/eda_extension/ocean_profiles.csv")
    fig,ax=plt.subplots(figsize=(12,6))
    ax.barh(profiles.ocean,profiles.n,color="#0072B2")
    for i,r in enumerate(profiles.itertuples()): ax.text(r.n+100,i,f"{r.n:,} / {r.studies} accessions",va="center")
    ax.set(xlim=(0,14000),xlabel="Eligible ocean-water observations")
    save(fig,"f01_coverage","Five oceans have very different research coverage","G01","data/eda_extension/ocean_profiles.csv","Bar length shows observations","Atlantic 10,671; Pacific 5,376; Indian 528; Arctic 385; Southern 27 water observations.","Counts describe research coverage.")
    compare=read("data/eda_extension/cross_ocean_common_support.csv")
    c=compare.loc[compare.method_filter.eq("All methods")&compare.ocean_a.eq("Atlantic Ocean")&compare.ocean_b.eq("Indian Ocean")&compare.stage.isin(["Pooled","+ Coast"])]
    fig,ax=plt.subplots(figsize=(12,6))
    for i,ocean in enumerate(["Atlantic Ocean","Indian Ocean"]):
        rows=c[c.ocean.eq(ocean)].set_index("stage").reindex(["Pooled","+ Coast"])
        ax.plot([0,1],rows["median"],marker=["o","s"][i],linestyle=["-","--"][i],color=["#0072B2","#D55E00"][i],label=ocean)
        for j,r in enumerate(rows.itertuples()): ax.annotate(f"{r.median:.4g}\nn={r.n}, k={r.studies}",(j,r.median),xytext=(10,8),textcoords="offset points")
    ax.set(xticks=[0,1],xticklabels=["Date-eligible pooled","Shared method, mesh, period, depth, latitude and coast"],ylabel="Median concentration (pieces/m³ water)",ylim=(0,.065),xlim=(-.2,1.5));ax.legend()
    save(fig,"f02_comparison","The Atlantic–Indian contrast reverses in the matched subset","G02","data/eda_extension/cross_ocean_common_support.csv","Position and distinct marker shapes","Indian median exceeds Atlantic in pooled data, and falls below it in the supported subset.","Matching changes the subset and estimand. Residual confounding remains.")
    weights=read("data/eda_extension/weighting_and_cluster_intervals.csv")
    fig,ax=plt.subplots(figsize=(12,6))
    for i,r in enumerate(weights.itertuples()):
        for j,col in enumerate(["observation_median","equal_accession_median","equal_cell_median"]):
            ax.scatter(getattr(r,col),i+(j-1)*.14,marker=["o","s","^"][j],color=["#0072B2","#D55E00","#009E73"][j],label=col.replace("_"," ") if i==0 else None)
    ax.set(yticks=range(len(weights)),yticklabels=weights.ocean,xlabel="Concentration (pieces/m³ water), log scale");ax.set_xscale("symlog",linthresh=.001);ax.set_xlim(left=0);ax.legend()
    save(fig,"f03_weights","The typical concentration depends on the weighting definition","G12","data/eda_extension/weighting_and_cluster_intervals.csv","Marker position and shape","For Atlantic water, row median is 0.011 and equal-accession median is 0.486 pieces/m³.","Equal weighting does not establish representative sampling.")
    pairs=read("data/eda_extension/paired_cluster_intervals.csv").query("contrast == 'offshore minus coastal'")
    fig,ax=plt.subplots(figsize=(12,6))
    for i,r in enumerate(pairs.itertuples()):
        if pd.notna(r.ci_low):ax.plot([r.ci_low,r.ci_high],[i,i],color="#0072B2",lw=3)
        ax.scatter(r.median,i,color="#0072B2")
        ax.annotate(f"k={r.studies}; {r.groups} matched groups",(r.median,i),xytext=(12,12),textcoords="offset points")
    ax.axvline(0,color="#555",ls="--");ax.set(yticks=range(len(pairs)),yticklabels=pairs.scope,xlabel="Offshore minus coastal concentration (pieces/m³ water)")
    save(fig,"f04_coast","Coastal and offshore evidence still carries substantial uncertainty","G04","data/eda_extension/paired_cluster_intervals.csv","Position and interval length","Atlantic offshore difference 0.024 with interval −0.038 to 0.289. Other basins lack enough accession clusters.","Intervals conditional on observed studies. Coast proximity cannot identify a source.")
    fig,axes=plt.subplots(1,2,figsize=(12,6))
    for ax,setting in zip(axes,["sediment","beach"]):
        d=read(f"data/eda_extension/{setting}_study_ocean_profiles.csv").sort_values("median")
        ax.scatter(d["median"],range(len(d)),color="#009E73" if setting=="sediment" else "#D55E00")
        ax.set(yticks=range(len(d)),yticklabels=d.ncei_accession_number+" / "+d.ocean.str.split().str[0],xlabel="pieces/kg dry sediment" if setting=="sediment" else "pieces/m³ sand",title=setting.capitalize())
        ax.set_xscale("symlog",linthresh=1)
    save(fig,"f05_settings","Sediment and sand require their own study comparisons","G09, G10","data/eda_extension/sediment_study_ocean_profiles.csv; data/eda_extension/beach_study_ocean_profiles.csv","Separate panels retain distinct units","Study medians vary substantially within each setting.","Methods and study locations differ. Small study counts.")
    month=read("data/eda_extension/nurdle_month_comparable_effort.csv")
    fig,ax=plt.subplots(figsize=(12,6))
    for state,marker,color in [("Texas","o","#0072B2"),("South Carolina","s","#D55E00"),("New York","^","#009E73")]:
        d=month.loc[month.country.eq("United States")&month.state.eq(state)].set_index("sample_month").reindex(range(1,13))
        ax.plot(d.index,d["median"].where(d.n.ge(10)),marker=marker,color=color,label=state)
    ax.set(xlabel="Calendar month",ylabel="Median standardized pieces/10 min",xticks=range(1,13));ax.legend()
    save(fig,"f06_regional","The Texas summer pattern varies in other regional records","G11","data/eda_extension/nurdle_month_comparable_effort.csv","Lines and marker shapes","July to October medians are 7 to 30 in Texas, 48 to 46 in South Carolina and 48 to 127 in New York.","Solo ten-minute searches only. Sites and volunteers may vary.")
    fig,ax=plt.subplots(figsize=(12,6))
    for i,(label,d) in enumerate(sensitivity.groupby("restriction",sort=False)):
        d=d.set_index("ocean").reindex(profiles.ocean)
        ax.scatter(d["median"],np.arange(5)+(i-1)*.15,marker=["o","s","^"][i],label=label)
    ax.set(yticks=range(5),yticklabels=profiles.ocean,xlabel="Median pieces/m³ water");ax.set_xscale("symlog",linthresh=.001);ax.set_xlim(left=0);ax.legend()
    save(fig,"f07_sensitivity","Extreme flags and dominant studies affect different subsets","G12","data/post_reduction/additional_sensitivity.csv","Position under three restrictions","The sensitivity table records each basin under all records, excluding extremes, and excluding its largest accession.","These restrictions diagnose composition. Approved data retain plausible extremes.")
    slopes=read("data/eda_extension/ocean_study_protocol_trends.csv")
    d=slopes.dropna(subset=["slope_per_year"])
    fig,ax=plt.subplots(figsize=(12,6))
    ax.scatter(d.slope_per_year,range(len(d)),color="#0072B2")
    ax.axvline(0,color="#555",ls="--")
    ax.set(yticks=range(len(d)),yticklabels=d.ocean.str.split().str[0]+" / "+d.ncei_accession_number,xlabel="Theil–Sen slope of annual median (pieces/m³ per year)")
    save(fig,"f08_time","Only seven study and protocol series support a trend estimate","G06","data/eda_extension/ocean_study_protocol_trends.csv","Slope position around zero","Seven qualifying study series and zero qualifying exact repeat-location series.","Routes and samples can change within studies. These slopes cannot establish basin trends.")
    pd.DataFrame(portfolio).to_csv(DOC/"final_visualization_design.csv",index=False)
    # reuse offline viewers with extra region/study controls and study balancing
    for name in ["s10_global_ocean_explorer","s13_ocean_time_explorer"]:
        source=(ROOT/"figures/eda_extension"/(name+".html")).read_text(encoding="utf-8")
        payload_match=re.search(r"const data=(.*?), byId=id=>",source)
        payload=json.loads(payload_match.group(1))
        source=source.replace('const data='+payload_match.group(1), 'const data='+payload_match.group(1))
        source=source.replace('<label>From year', '<label>Study<select id="study"></select></label><label>From year')
        source=source.replace("const r=data.records[byId('setting').value], sorted", "const r=data.records[byId('setting').value], sorted")
        source=source.replace("const years=sorted(2).map(String);", "setOptions('study',['All',...sorted(5)],'All');\n const years=sorted(2).map(String);")
        source=source.replace("if((ocean!=='All'", "if((byId('study').value!=='All'&&String(k)!==byId('study').value)||(ocean!=='All'")
        source=source.replace("['ocean','method','first','last','metric']", "['ocean','method','study','first','last','metric']")
        # attach recorded marine regions without deriving new geography
        from scripts.eda_global import add_context, VALUE, PELLETS, STUDY
        for setting, records in payload["records"].items():
            filename={"Ocean water":"ocean_water","Ocean sediment":"ocean_sediment","Beach":"beach","Nurdle Patrol":"nurdle_patrol"}[setting]
            frame=add_context(read(f"data/analytical_{filename}.csv"))
            field=PELLETS if setting=="Nurdle Patrol" else VALUE
            frame=frame.dropna(subset=["ocean","sampling_method","sample_year","cell_x","cell_y",STUDY,field])
            if payload["temporal"]: frame=frame.loc[~frame.date_review_flag]
            assert len(frame)==len(records)
            for record,region in zip(records,frame.region.fillna("Unknown")):
                record.append(region if region not in ["Unkown",""] else "Unknown")
        current=re.search(r"const data=(.*?), byId=id=>",source).group(1)
        source=source.replace("const data="+current,"const data="+json.dumps(payload,ensure_ascii=True))
        source=source.replace('<label>Study', '<label>Region<select id="region"></select></label><label>Study')
        source=source.replace("setOptions('study',['All',...sorted(5)],'All');", "setOptions('study',['All',...sorted(5)],'All');setOptions('region',['All',...sorted(7)],'All');")
        source=source.replace("[o,m,y,x,s,k,v]", "[o,m,y,x,s,k,v,region]")
        source=source.replace("if((byId('study')", "if((byId('region').value!=='All'&&region!==byId('region').value)||(byId('study')")
        source=source.replace("['ocean','method','study','first','last','metric']", "['ocean','method','region','study','first','last','metric']")
        if payload["temporal"]:
            source=source.replace('<p id="summary"', '<label>Weighting<select id="weight"><option>Observation</option><option>Equal accession</option></select></label><p id="summary"')
            source=source.replace("methods:new Set()", "methods:new Set(),byStudy:new Map()")
            source=source.replace("g.values.push(v);", "g.values.push(v);if(!g.byStudy.has(k))g.byStudy.set(k,[]);g.byStudy.get(k).push(v);")
            source=source.replace("g.values.sort((a,b)=>a-b);const median", "g.observationN=g.values.length;if(byId('weight').value==='Equal accession'){g.values=[...g.byStudy.values()].map(v=>q(v.sort((a,b)=>a-b),.5));}g.values.sort((a,b)=>a-b);const median")
            source=source.replace("['ocean','method','region','study','first','last','metric']", "['ocean','method','region','study','first','last','metric','weight']")
            source=source.replace("const g=groups.get(key);", "const g=groups.get(key);")
            source=source.replace("'Median '+median.toPrecision(4)", "byId('weight').value+' median '+median.toPrecision(4)")
            source=source.replace("g.values.length+' observations'", "g.observationN+' observations'")
        (FIG/(name+".html")).write_text(source,encoding="utf-8")
    return pd.DataFrame(portfolio)

def notebooks():
    code="""from scripts.final_project import analyse
portfolio = analyse()
display(portfolio[['chart', 'finding_id', 'limitations']])
"""
    book=nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell("# Ocean microplastics explanatory analysis\n\nThe final narrative connects uneven coverage, comparable measurements and decisions about future monitoring. Source evidence remains in the EDA and reviewed cleaning files."),
        nbformat.v4.new_markdown_cell("#### Audience and vocabulary\n\nMicroplastics are small plastic particles. Nurdles are manufactured plastic pellets. Nurdle Patrol records volunteer pellet searches. Mesh size describes the openings in a sampling net. Sediment means seabed material. Concentration reports particles per measured volume or mass. A gyre is a large circulation system. Sampling bias means observed locations and protocols do not represent the whole ocean. Uncertainty describes limits on the estimated patterns."),
        nbformat.v4.new_code_cell(code)])
    chapters=[("Understanding the archive","f01_coverage","G01"),("Making comparable measurements","f02_comparison","G02"),("The meaning of a typical sample","f03_weights","G12"),("Investigating environmental gradients","f04_coast","G04"),("Seabed and scientific beach measurements","f05_settings","G09, G10"),("Time and repeat monitoring","f08_time","G06"),("A regional volunteer case study","f06_regional","G11"),("Checking robustness","f07_sensitivity","G12")]
    for title,file,ids in chapters:
        book.cells += [nbformat.v4.new_markdown_cell(f"#### {title}\n\nFinding {ids}. Read the figure alongside its evidence table and the limitations in the findings register."),
            nbformat.v4.new_code_cell(f"from IPython.display import Image, display\ndisplay(Image('figures/explanatory_final/{file}.png'))\ndisplay(portfolio.loc[portfolio.chart.eq('{file}'), ['title','source_table','alt_text','limitations']])")]
    book.cells += [nbformat.v4.new_markdown_cell("#### Decisions supported by the archive\n\nPrioritize repeat surveys in sparse basins, use consistent instruments on coastal and offshore transects, and retain fixed volunteer sites. Each intervention proposal requires local verification before implementation. The archive cannot establish a global pollution ranking or attribute emissions to an individual operator."),
        nbformat.v4.new_code_cell("import pandas as pd\ndisplay(pd.read_csv('documentation/recommendation_matrix.csv'))")]
    book.metadata={"kernelspec":{"name":"python3","display_name":"Python 3"}}
    path=ROOT/"Ocean_Microplastics_Explanatory.ipynb"
    NotebookClient(book,timeout=600,resources={"metadata":{"path":str(ROOT)}}).execute()
    nbformat.write(book,path)
    ethics=nbformat.read(ROOT/"Ocean_Microplastics_Ethics.ipynb",4)
    for i,cell in enumerate(ethics.cells):
        if cell.cell_type=="markdown" and cell.source.startswith("#### Current global extension ethics review"):
            ethics.cells=ethics.cells[:i]
            break
    # append authoritative current evidence, preserve prior cells as historical
    ethics.cells += [nbformat.v4.new_markdown_cell("#### Current global extension ethics review\n\nThe original sections above are historical. The current review distinguishes unresolved geography from freshwater evidence, observed class minima from source thresholds, and approximate latitude bands from verified gyres. Public author names are bibliographic metadata. Location fields require contextual review before public release."),
    nbformat.v4.new_code_cell("import pandas as pd\nfrom pathlib import Path\nraw_fields = pd.read_csv('data/original_data.csv', nrows=0).columns.tolist()\nprint('Source columns inspected', raw_fields)\ndisplay(pd.read_csv('documentation/final_accessibility_audit.csv'))\ndisplay(pd.read_csv('documentation/final_validation.csv'))")]
    # execute the new read-only section independently, retaining all historical outputs
    extra=nbformat.v4.new_notebook(cells=ethics.cells[-2:])
    NotebookClient(extra,timeout=180,resources={"metadata":{"path":str(ROOT)}}).execute()
    ethics.cells[-1]=extra.cells[-1]
    nbformat.write(ethics,ROOT/"Ocean_Microplastics_Ethics.ipynb")

if __name__=="__main__":
    analyse()
