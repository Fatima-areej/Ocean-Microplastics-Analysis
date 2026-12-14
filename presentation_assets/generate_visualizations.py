"""Build presentation figures from immutable project inputs. Run from the project root."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, io, json, re, urllib.request, textwrap
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, patches
from matplotlib.collections import PolyCollection
from matplotlib.ticker import FuncFormatter
from PIL import Image, ImageDraw
import shapefile
from pyproj import Transformer

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
REF=OUT/"reference";TABLES=OUT/"supporting_tables"
for p in [REF,TABLES,OUT/"photos"]:p.mkdir(exist_ok=True)
NAVY,GREY="#142B45","#475569"
BLUE,ORANGE,GREEN,RED,SKY,PURPLE,UNKNOWN="#0072B2","#E69F00","#009E73","#D55E00","#56B4E9","#CC79A7","#999999"
SETTING=["Ocean water","Nurdle Patrol","Beach","Ocean sediment"]
LABEL={"Ocean water":"Ocean water","Nurdle Patrol":"Nurdle Patrol","Beach":"Scientific Beach","Ocean sediment":"Ocean sediment"}
COLORS=dict(zip(SETTING,[BLUE,ORANGE,GREEN,PURPLE]))
FONT="Arial" if any(f.name=="Arial" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family":FONT,"font.size":15,"text.color":NAVY,"axes.labelcolor":NAVY,
"axes.edgecolor":"#CBD5E1","xtick.color":GREY,"ytick.color":GREY,"axes.spines.top":False,
"axes.spines.right":False,"figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white",
"svg.fonttype":"none","axes.axisbelow":True})
manifest=[];checks=[];discrepancies=[];layout_checks=[]
def read(path):return pd.read_csv(ROOT/path,dtype={"sample_id":"string","ncei_accession_number":"string"})
def verify(name,test,evidence):
    checks.append(dict(check=name,passed=bool(test),evidence=str(evidence)))
    assert test,(name,evidence)
def fetch(url,path):
    if not path.exists():
        request=urllib.request.Request(url,headers={"User-Agent":"MicroplasticsUniversityProject/1.0"})
        with urllib.request.urlopen(request,timeout=90) as response:path.write_bytes(response.read())
    return path
def canvas(title,subtitle="",size=(12,7)):
    fig=plt.figure(figsize=size)
    fig.text(.055,.95,title,fontsize=23,fontweight="bold",va="top")
    if subtitle:fig.text(.055,.884,subtitle,fontsize=13,color=GREY,va="top")
    return fig
def axis(fig,bounds=(.24,.19,.68,.62)):return fig.add_axes(bounds)
def save(fig,name,source,n,kind,unit,insight,limits,k=None):
    credit="Source: NOAA NCEI project exports. " if kind not in ["photograph","concept diagram","scientific schematic"] else ""
    fig.text(.055,.025,credit+limits,fontsize=9,color=GREY,va="bottom")
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    text_items=list(fig.texts)
    for ax in fig.axes:
        text_items += [ax.title,ax.xaxis.label,ax.yaxis.label]
        if ax.get_legend():text_items += ax.get_legend().get_texts()
        for chart_table in ax.tables:
            text_items += [cell.get_text() for cell in chart_table.get_celld().values()]
    for text in text_items:
        if text.get_text() and text.get_visible():
            bbox=text.get_window_extent(renderer)
            inside=bbox.x0>=0 and bbox.y0>=0 and bbox.x1<=fig.bbox.width and bbox.y1<=fig.bbox.height
            layout_checks.append(dict(figure=name,text=text.get_text(),inside_canvas=inside))
            assert inside,(name,"clipped text",text.get_text(),bbox.bounds)
    fig.savefig(OUT/(name+".png"),dpi=300);fig.savefig(OUT/(name+".svg"));plt.close(fig)
    manifest.append(dict(filename=name,source_file=source,observation_count=n,accession_count=k,
        chart_type=kind,measurement_unit=unit,main_insight=insight,limitations=limits,formats="PNG 300 DPI; SVG"))
def shapes(path):
    with ZipFile(path) as z:
        stem=next(n[:-4] for n in z.namelist() if n.endswith(".shp"))
        reader=shapefile.Reader(shp=io.BytesIO(z.read(stem+".shp")))
        return list(reader.shapes())
def land():
    path=fetch("https://naciscdn.org/naturalearth/110m/physical/ne_110m_land.zip",REF/"ne_110m_land.zip")
    rings=[]
    for s in shapes(path):
        edges=list(s.parts)+[len(s.points)]
        rings.extend(np.array(s.points[a:b]) for a,b in zip(edges,edges[1:]))
    return rings
def table(fig,rows,headers,bounds,widths,size=14):
    ax=fig.add_axes(bounds);ax.axis("off")
    t=ax.table(cellText=rows,colLabels=headers,cellLoc="left",loc="center",colWidths=widths)
    t.auto_set_font_size(False);t.set_fontsize(size);t.scale(1,2.4)
    for (r,c),cell in t.get_celld().items():
        cell.set_facecolor("white");cell.set_edgecolor("white")
        cell.set_text_props(color=BLUE if r and c==len(headers)-1 and headers[-1]=="After cleaning" else NAVY,weight="bold" if not r else "normal")
    return t
def snapshot():
    paths=[p for folder in ["data","audit","documentation","scripts","figures","reports","presentations","reference_data"]
        for p in (ROOT/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    paths+=list(ROOT.glob("*.ipynb"))
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
def generate():
    import nbformat
    before=snapshot()
    for p in ROOT.glob("*.ipynb"):nbformat.read(p,4)
    for p in (ROOT/"documentation").glob("*.md"):p.read_text(encoding="utf-8-sig")
    raw=pd.read_csv(ROOT/"data/original_data.csv",dtype="string",keep_default_na=False)
    clean=read("data/ocean_microplastics_cleaned.csv")
    water=read("data/analytical_ocean_water.csv");nurdle=read("data/analytical_nurdle_patrol.csv")
    timed=water.loc[~water.date_review_flag].copy()
    verify("raw and master dimensions",raw.shape==(29075,36) and clean.shape==(29075,75),(raw.shape,clean.shape))
    verify("source accession totals",clean.ncei_accession_number.nunique()==96 and water.ncei_accession_number.nunique()==73,
           (clean.ncei_accession_number.nunique(),water.ncei_accession_number.nunique()))
    verify("retained source IDs",set(raw['Unique ID'])==set(clean.sample_id) and clean.sample_id.is_unique,len(clean))
    verify("setting units separate",water.unit.eq('pieces/m3').all() and nurdle.unit.eq('pieces/10 min').all(),
           (water.unit.unique().tolist(),nurdle.unit.unique().tolist()))
    polygons=land()
    fig=canvas("Global coverage is uneven","Recorded sampling locations, not pollution severity",size=(12,8))
    transform=Transformer.from_crs("EPSG:4326","+proj=robin +datum=WGS84",always_xy=True)
    mapped=[]
    for ring in polygons:
        x,y=transform.transform(ring[:,0],ring[:,1]);mapped.append(np.c_[x,y])
    for i,s in enumerate(SETTING):
        ax=axis(fig,[.045+(i%2)*.5,.17+(1-i//2)*.31,.45,.28])
        ax.add_collection(PolyCollection(mapped,facecolors="#ECEFF2",edgecolors="#C5CDD3",linewidths=.3))
        ax.autoscale_view();ax.set_aspect("equal");ax.axis("off")
        d=clean[clean.marine_setting.eq(s)];x,y=transform.transform(d.longitude.to_numpy(),d.latitude.to_numpy())
        ax.scatter(x,y,s=5,alpha=.3,c=COLORS[s],marker=["o","D","s","^"][i],linewidths=0)
        ax.set_title(f"{LABEL[s]}   n={len(d):,}",fontsize=15)
    save(fig,"01_global_sampling_coverage","original_data.csv; cleaned coordinates",len(clean),"Robinson maps","sample locations",
        "Coverage spans four settings.","All source records shown. Natural Earth 110m land. Accessions are study proxies.",96)
    counts=raw["Marine Setting"].value_counts().reindex(SETTING)
    verify("original setting counts",counts.tolist()==[16987,10615,893,580],counts.to_dict())
    fig=canvas("Water and pellet searches dominate the archive");ax=axis(fig)
    ax.barh([LABEL[s] for s in SETTING],counts,color=[COLORS[s] for s in SETTING],height=.56)
    for i,v in enumerate(counts):ax.text(v+250,i,f"{v:,}  ({v/len(raw):.1%})",va="center")
    ax.invert_yaxis();ax.set(xlim=(0,22000),xlabel="Original observations")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v:,.0f}"))
    save(fig,"02_setting_distribution","data/original_data.csv",len(raw),"bar","observations","Water and Nurdle dominate.",
        "Original population includes all 893 scientific Beach records.",96)
    order=[s+" Ocean" for s in ["Atlantic","Pacific","Indian","Arctic","Southern"]]
    oceans=water.groupby("ocean").agg(n=("sample_id","size"),k=("ncei_accession_number","nunique")).reindex(order)
    verify("ocean counts",oceans.n.tolist()==[10671,5376,528,385,27],oceans.to_dict())
    profiles=read("data/eda_extension/ocean_profiles.csv").set_index("ocean")
    verify("ocean accession counts",oceans.k.eq(profiles.studies.reindex(order)).all(),oceans.k.tolist())
    fig=canvas("Global coverage does not mean balanced coverage");ax=axis(fig)
    ax.barh([s.split()[0] for s in order],oceans.n,color=[BLUE]*4+[RED],height=.55)
    for i,r in enumerate(oceans.itertuples()):ax.text(r.n+160,i,f"{r.n:,} observations / {r.k} accessions",va="center")
    ax.invert_yaxis();ax.set(xlim=(0,15600),xlabel="Ocean-water observations")
    save(fig,"03_ocean_sampling_imbalance","analytical_ocean_water.csv; ocean_profiles.csv",len(water),"bar","observations",
        "Southern Ocean has only 27 records.","Accessions may contribute to more than one ocean.",73)
    fields={"Ocean":"Ocean","Region":"Region","Subregion":"Subregion","Country":"Country","State":"State",
        "Beach Location":"Beach location","Mesh Size (mm)":"Mesh size","Water Sample Depth (m)":"Water-sample depth",
        "Ocean Bottom Depth (m)":"Seabed depth","Sediment Sample Depth (m)":"Sediment-sample depth"}
    missing=raw[list(fields)].eq("").sum().sort_values(ascending=False)
    decisions=read("documentation/missing_value_decisions.csv").set_index("original_column")
    verify("raw missing counts",missing.eq(decisions.missing_before.reindex(missing.index)).all(),missing.to_dict())
    fig=canvas("Many attributes were unreported or inapplicable");ax=axis(fig,[.28,.17,.64,.65]);pct=missing/len(raw)*100
    ax.barh([fields[f] for f in missing.index],pct,color=BLUE,height=.6)
    for i,v in enumerate(pct):ax.text(v-1 if v>90 else v+1,i,f"{v:.1f}%",va="center",ha="right" if v>90 else "left",color="white" if v>90 else NAVY,fontsize=13)
    ax.invert_yaxis();ax.set(xlim=(0,100),xlabel="Missing in original records (%)")
    save(fig,"04_original_missingness","original_data.csv; missing_value_decisions.csv",len(raw),"percentage bar","percent",
        "Missingness has field-specific meanings.","Missingness includes structurally inapplicable fields.")
    c=clean.set_index("sample_id");r=raw.set_index("Unique ID");examples=[];example_ids=[]
    for old,new in [("USA","United States"),("Columbia","Colombia"),("Guatamala","Guatemala")]:
        sid=r.index[r.Country.eq(old)][0];verify("alias "+old,c.loc[sid,"country"]==new,sid)
        examples.append(["Country",old,new])
        example_ids.append(sid)
    sid=r.index[r.Unit.eq("pieces/10 mins")][0];verify("unit label",c.loc[sid,"unit"]=="pieces/10 min",sid)
    examples.append(["Unit label","pieces/10 mins","pieces/10 min"])
    example_ids.append(sid)
    verify("duration example",r.loc["0259486-0002825","Collecting Time (min)"]=="0" and pd.isna(c.loc["0259486-0002825","collecting_time_min"]),"0259486-0002825")
    verify("class example",c.loc["0308031-0000061","concentration_class"]=="Very Low" and c.loc["0308031-0000061","microplastics_measurement"]==0,"0308031-0000061")
    verify("ocean example",r.loc["0259486-0005185","Ocean"]=="" and c.loc["0259486-0005185","ocean"]=="Atlantic Ocean","0259486-0005185")
    examples += [["Collection duration","0 minutes","Missing"],["Class (measured zero)","Very High","Very Low"],["Ocean","Blank","Atlantic Ocean"]]
    example_ids += ["0259486-0002825","0308031-0000061","0259486-0005185"]
    evidence=pd.DataFrame(examples,columns=["attribute","before","after"]).assign(sample_id=example_ids)
    evidence.to_csv(TABLES/"cleaning_examples.csv",index=False)
    geo=read("audit/geographic_fill_log.csv")
    supported=geo[geo.sample_id.eq(example_ids[-1])&geo.field.eq("ocean")]
    verify("ocean example donor evidence",supported.donor_support_count.gt(0).all() and len(supported)==1,supported.to_dict("records"))
    corrections=read("audit/classification_corrections.csv")
    supported=corrections[corrections.sample_id.eq(example_ids[-2])&corrections.field.eq("concentration_class")]
    verify("classification source evidence",len(supported)==1 and supported.source_evidence.notna().all(),supported.to_dict("records"))
    fig=canvas("Verified examples of cleaning")
    table(fig,examples,["Attribute","Before cleaning","After cleaning"],[.04,.16,.92,.64],[.29,.34,.37])
    save(fig,"05_cleaning_before_after","source/master; category, invalid, class and geographic logs",len(clean),"comparison table","field-specific",
        "Verified changes preserve measurement meaning.","Examples: duration 0259486-0002825; class 0308031-0000061; ocean 0259486-0005185.")
    fields=[("water_sample_depth_m","Water-sample depth"),("sediment_sample_depth_m","Sediment-sample depth"),
        ("mesh_size_mm","Mesh size"),("volunteers_number","Volunteers"),("collecting_time_min","Collection duration"),
        ("standardized_nurdle_amount","Standardized amount"),("microplastics_measurement","Microplastic measurement")]
    rows=[]
    for field,label in fields:
        values=[]
        for s in SETTING:
            d=clean[clean.marine_setting.eq(s)];mask=d[field+"_status"].eq("structural_not_applicable")
            values.append("— Structural" if mask.all() else "P  Protocol" if mask.any() or d[field].isna().any() else "R  Recorded")
        rows.append([label]+values)
    fig=canvas("Missing fields have different meanings","R = relevant and recorded   P = protocol-dependent or unknown   — = structural")
    table(fig,rows,["Field","Water","Nurdle Patrol","Beach","Sediment"],[.03,.15,.94,.65],[.28,.18,.18,.18,.18],12.5)
    save(fig,"06_structural_missingness","cleaned master *_status; simple cleaning cell 13",len(clean),"status matrix","field relevance",
        "Structural gaps differ from unknowns.","Unreported volunteers and durations outside Nurdle Patrol remain unknown, not automatically structural.")
    # Reproduce one study's exact IQR flags.
    group=water[water.ncei_accession_number.eq("211007")&water.sampling_method.eq("Neuston net")]
    z=np.log1p(group.microplastics_measurement);q1,med,q3=z.quantile([.25,.5,.75]);fence=q3+1.5*(q3-q1)
    flags=z.gt(fence)
    verify("study outlier flags",flags.eq(group.outlier_review_flag).all(),int(flags.sum()))
    verify("retained outlier total",int(clean.outlier_review_flag.sum())==1717,1717)
    independent_flags=pd.Series(False,index=clean.index)
    for key,donors in clean.groupby(["marine_setting","unit","sampling_method","ncei_accession_number"],dropna=False):
        field="standardized_nurdle_amount" if key[0]=="Nurdle Patrol" else "microplastics_measurement"
        logged=np.log1p(donors[field].dropna());low,high=logged.quantile([.25,.75])
        if len(logged)>=20 and high>low:
            independent_flags.loc[logged.index]=logged.gt(high+1.5*(high-low))
    verify("independent all-setting IQR flags",independent_flags.eq(clean.outlier_review_flag).all(),int(independent_flags.sum()))
    fig=canvas("Flagged extremes remain review candidates",f"Atlantic water / Neuston net / accession 211007 / n={len(group):,}")
    ax=axis(fig,[.09,.29,.43,.42])
    ax.bxp([dict(med=med,q1=q1,q3=q3,whislo=z.min(),whishi=fence,fliers=[])],positions=[1],
        orientation="horizontal",widths=.28,showfliers=False,patch_artist=True,
        boxprops={"facecolor":"white","edgecolor":BLUE,"linewidth":2},medianprops={"color":NAVY,"linewidth":2})
    for x,label,tx,ty in [(q1,"Q1",.05,1.72),(med,"Median",.28,1.55),(q3,"Q3",.54,1.72),(fence,"Upper IQR\nthreshold",.88,1.58)]:
        ax.annotate(label,(x,1.14),xytext=(tx,ty),textcoords=("axes fraction","data"),ha="center",fontsize=13,
            arrowprops={"arrowstyle":"-","color":GREY})
    ax.set(xlim=(-fence*.06,fence*1.22),xlabel="ln(1 + concentration)",yticks=[],ylim=(.7,1.9),title="Quartiles and group threshold")
    full=axis(fig,[.62,.29,.32,.42])
    full.scatter(z[~flags],np.zeros((~flags).sum()),s=12,c=BLUE,marker="o",alpha=.35)
    full.scatter(z[flags],np.ones(flags.sum()),s=18,c=RED,marker="^",alpha=.5)
    full.axvline(fence,color=GREY,ls="--",lw=1)
    full.set(yticks=[0,1],yticklabels=["Within\nthreshold","Flagged"],ylim=(-.7,1.7),xlabel="ln(1 + concentration)",title=f"All {len(group):,} observations")
    full.tick_params(axis="y",labelsize=12)
    full.text(.98,.94,f"{flags.sum()} flagged",transform=full.transAxes,ha="right",fontsize=13)
    fig.text(.09,.19,"Concentration units: pieces/m³ water. Panels use different x-axis ranges.",fontsize=12,color=GREY)
    fig.text(.09,.13,"1,717 records flagged across all settings; all retained.",fontsize=17,fontweight="bold")
    save(fig,"07_outlier_detection","water CSV; audit/outlier_group_report.csv",len(group),"group boxplot","log1p concentration",
        "An outlier is not necessarily an error.","Fence uses log1p Q3 + 1.5 IQR. Groups require n≥20 and positive IQR.",1)
    analytical=read("data/ocean_microplastics_analytical.csv");monthly=read("data/analytical_study_monthly_summary.csv")
    verify("reduction sizes",analytical.shape==(28588,46) and monthly.shape==(1039,16),(analytical.shape,monthly.shape))
    column_decisions=read("documentation/reduction_column_decisions.csv")
    verify("core attribute count",int(column_decisions.in_master_analytical.sum())==31,int(column_decisions.in_master_analytical.sum()))
    fig=canvas("Reduction creates complementary analytical views")
    ax=axis(fig,[.04,.13,.92,.69]);ax.axis("off")
    nodes=[(.02,.72,"Original dataset","29,075 rows × 36 columns"),(.37,.72,"Cleaned master","29,075 rows × 75 columns"),
        (.72,.72,"Core attributes","75 to 31 (−58.67%)"),(.72,.29,"Eligible engineered master","28,588 rows × 46 columns"),
        (.13,.29,"Separate aggregation branch","1,039 study-method-month rows")]
    for x,y,label,detail in nodes:
        ax.text(x,y,label,fontsize=15,fontweight="bold",va="top");ax.text(x,y-.10,detail,fontsize=13,va="top")
    for start,end in [((.28,.67),(.34,.67)),((.64,.67),(.69,.67)),((.83,.52),(.83,.36)),((.70,.23),(.57,.23))]:
        ax.annotate("",end,start,arrowprops={"arrowstyle":"->","color":BLUE,"lw":2})
    ax.text(.70,.04,"Eligibility: 29,075 to 28,588",fontsize=12)
    ax.text(.13,.04,f"Aggregation reduces rows by {(1-len(monthly)/len(analytical))*100:.2f}%",fontsize=13,color=BLUE)
    save(fig,"08_reduction_workflow","reduction notebook; analytical CSV; monthly summary",len(analytical),"workflow","rows and fields",
        "Sample-level and aggregated outputs coexist.","Aggregation never replaces the analytical sample-level master.")
    vals=water.microplastics_measurement.dropna()
    verify("water skewness",abs(vals.skew()-91.7762)<.001 and abs(np.log1p(vals).skew()-4.7911)<.001,(vals.skew(),np.log1p(vals).skew()))
    fig=canvas("Log(1 + x) makes the long tail easier to inspect","Same 16,987 water measurements in both panels; valid zeros retained")
    for bounds,v,label,color in [([.085,.20,.39,.58],vals,"Concentration (pieces/m³ water)",BLUE),
        ([.58,.20,.36,.58],np.log1p(vals),"ln(1 + concentration in pieces/m³)",GREEN)]:
        ax=axis(fig,bounds);ax.hist(v,bins=35,color=color,edgecolor="white",linewidth=.4)
        ax.set(xlabel=label,ylabel="Observations");ax.text(.97,.92,f"Skewness {v.skew():.2f}",transform=ax.transAxes,ha="right",fontsize=15)
        ax.ticklabel_format(axis="y",style="sci",scilimits=(0,0))
    save(fig,"09_raw_vs_log_distribution","analytical_ocean_water.csv",len(vals),"paired histograms","raw and log1p concentration",
        "Log1p reduces extreme skew.","Both panels include the full range; no zeros or extreme values are truncated.",73)
    pca=read("documentation/ocean_water_pca_variance.csv")
    verify("PCA count",pca.n_complete_cases.eq(16934).all(),16934)
    verify("PCA variance",abs(pca.explained_variance_ratio.iloc[:3].sum()*100-56.5345)<.001,pca.explained_variance_ratio.tolist())
    fig=canvas("Three components retain 56.53% of feature variance","16,934 complete water observations / 8 features to 3 components / 62.5% fewer dimensions")
    ax=axis(fig,[.09,.19,.84,.61]);v=pca.explained_variance_ratio*100
    ax.bar(pca.component,v,color=[BLUE]*3+[UNKNOWN]*5)
    for i,value in enumerate(v):ax.text(i,value+.7,f"{value:.2f}%",ha="center",fontsize=13)
    ax.axhline(12.5,color=GREY,ls="--",lw=1);ax.text(7.45,12.9,"12.5% = eigenvalue 1",ha="right",fontsize=12)
    ax.set(ylabel="Explained feature variance (%)",xlabel="Principal component",ylim=(0,33))
    save(fig,"10_pca_variance","documentation/ocean_water_pca_variance.csv",16934,"scree bar","variance percent",
        "Three components compress eight standardized inputs.","PCA describes archive structure; it is not a validated pollution score.")
    fig=canvas("Mesh opening size changes which particles pass","Conceptual cross-section. Mesh specifications vary within instrument types.")
    for i,(opening,label) in enumerate([(1,"Larger openings"),(.4,"Smaller openings")]):
        ax=axis(fig,[.06+i*.49,.20,.41,.57]);ax.set(xlim=(0,6),ylim=(0,6));ax.axis("off");ax.set_title(label,fontsize=18)
        for y in np.arange(.4,5.8,opening+.15):ax.plot([3.3,3.3],[y,min(y+.15,5.8)],color=NAVY,lw=5)
        for y,radius in [(1.2,.13),(2.7,.25),(4.3,.48)]:
            ax.add_patch(patches.Circle((1,y),radius,facecolor=ORANGE,edgecolor=NAVY))
            fits=2*radius<opening;end=5.3 if fits else 2.9
            ax.annotate("",(end,y),(1+radius+.15,y),arrowprops={"arrowstyle":"->","color":BLUE,"lw":2})
            if fits:ax.add_patch(patches.Circle((5.3,y),radius,facecolor=ORANGE,edgecolor=NAVY))
        ax.text(3.3,-.03,"Mesh cross-section",ha="center",fontsize=13)
    save(fig,"11_mesh_size_illustration","conceptual schematic; source method and mesh fields",None,"scientific schematic","illustrative sizes",
        "Smaller openings retain more small particles.","Schematic only. It assigns no fixed mesh size to Manta or Neuston nets.")
    comparison=read("data/eda_extension/cross_ocean_common_support.csv")
    comp=comparison.loc[comparison.ocean_a.eq("Atlantic Ocean")&comparison.ocean_b.eq("Indian Ocean")&
        comparison.method_filter.eq("All methods")&comparison.stage.isin(["Pooled","+ Coast"])].copy()
    verify("saved reversal values",np.allclose(comp["median"],[.011,.0521935,.007988,.002],atol=1e-6),comp[["stage","ocean","n","median"]].to_dict("records"))
    # Independent reconstruction of the final shared-stratum weighted median.
    spatial=read("data/eda_extension/coast_distance_features.csv").set_index("sample_id")
    matched=timed[timed.ocean.isin(["Atlantic Ocean","Indian Ocean"])].copy()
    matched["mesh"]=pd.cut(matched.mesh_size_mm,[0,.1,.25,.30,.36,.50,1,np.inf])
    matched["period"]=matched.sample_year//5*5
    matched["depth"]=pd.cut(matched.water_sample_depth_m,[-1,0,10,200,np.inf])
    matched["latitude_zone"]=pd.cut(matched.latitude,[-91,-60,-40,-20,0,20,40,60,91])
    matched["coast"]=matched.sample_id.map(spatial.coast_band)
    keys=["sampling_method","mesh","period","depth","latitude_zone","coast"]
    matched=matched.dropna(subset=keys)
    matched["stratum"]=list(map(tuple,matched[keys].to_numpy()))
    support=matched.groupby(["stratum","ocean"]).size().unstack(fill_value=0)
    shared=support.index[support.ge(5).all(axis=1)]
    matched=matched[matched.stratum.isin(shared)]
    for ocean,group in matched.groupby("ocean"):
        weights=1/group.groupby("stratum").microplastics_measurement.transform("size")
        ordering=np.argsort(group.microplastics_measurement,kind="stable")
        cumulative=np.cumsum(weights.to_numpy()[ordering])
        estimate=group.microplastics_measurement.to_numpy()[ordering][np.searchsorted(cumulative,cumulative[-1]/2)]
        expected=comp[comp.stage.eq("+ Coast")&comp.ocean.eq(ocean)].iloc[0]
        verify("matched estimator "+ocean,len(group)==expected.n and np.isclose(estimate,expected["median"]),(len(group),estimate))
    comp.to_csv(TABLES/"ocean_reversal.csv",index=False)
    fig=canvas("Ocean pollution rankings reverse after matching","Simpson’s paradox–like subset reversal; this does not establish the true global ranking")
    for i,(stage,title) in enumerate([("Pooled","Pooled date-eligible records"),("+ Coast","Comparable conditions")]):
        ax=axis(fig,[.10+i*.46,.22,.35,.52])
        d=comp[comp.stage.eq(stage)].set_index("ocean").reindex(["Indian Ocean","Atlantic Ocean"])
        bars=ax.bar(["Indian","Atlantic"],d["median"],color=[ORANGE,BLUE])
        bars[0].set_hatch("//")
        for j,row in enumerate(d.itertuples()):
            ax.text(j,row.median+.002,f"{row.median:.6f}\nn={row.n:,}, k={row.studies}",ha="center",fontsize=13)
        ax.set(ylim=(0,.065),ylabel="Median pieces/m³ water" if not i else "",title=title)
        ax.yaxis.grid(True,color="#E5E7EB",lw=.6)
    save(fig,"12_ocean_ranking_reversal","cross_ocean_common_support.csv; independent weighted-median reconstruction",int(comp.loc[comp.stage.eq("Pooled"),"n"].sum()),
        "paired bars","pieces/m³ water","Basin ordering reverses within comparable support.",
        "Controls include method, mesh, period, depth, latitude and coast. k = accessions.",73)
    positive=water[water.microplastics_measurement.gt(0)&water.sampling_method.isin(["Manta net","Neuston net"])].copy()
    positive["z"]=np.log10(positive.microplastics_measurement)
    positive["cell"]=(np.floor(positive.latitude/5)*5).astype(int).astype(str)+"_"+(np.floor(positive.longitude/5)*5).astype(int).astype(str)
    pooled=positive.groupby("sampling_method").z.median();pooled_ratio=10**(pooled["Manta net"]-pooled["Neuston net"])
    overlap=positive.groupby(["cell","sampling_method"]).agg(n=("z","size"),median=("z","median"),year=("sample_year","median")).unstack().dropna()
    overlap=overlap[(overlap["n"]["Manta net"]>=5)&(overlap["n"]["Neuston net"]>=5)]
    similar=overlap[(overlap["year"]["Manta net"]-overlap["year"]["Neuston net"]).abs()<=1]
    ratio=10**(similar["median"]["Manta net"]-similar["median"]["Neuston net"]).median()
    verify("18 net-overlap cells",len(similar)==18,(len(similar),pooled_ratio,ratio))
    fig=canvas("The net contrast shrinks in overlapping areas",size=(8,6));ax=axis(fig,[.34,.24,.58,.48])
    ax.barh(["Positive records\npooled","18 cells,\nsimilar years"],[pooled_ratio,ratio],color=[BLUE,ORANGE],height=.5)
    for i,value in enumerate([pooled_ratio,ratio]):ax.text(value+.4,i,f"{value:.1f}×",va="center")
    ax.axvline(1,color=GREY,ls="--");ax.invert_yaxis();ax.set(xlim=(0,30),xlabel="Manta / Neuston ratio")
    save(fig,"12b_net_comparison","water CSV; EDA cell 50 estimator",len(positive),"ratio bar","positive-value log-median ratio",
        "Pooled and overlapping comparisons differ.","Median year within 1; broad five-degree cells leave residual confounding.")
    pd.DataFrame([{"estimator":"pooled","ratio":pooled_ratio},{"estimator":"18 similar-year cells","ratio":ratio}]).to_csv(TABLES/"net_ratios.csv",index=False)
    timed["period_start"]=timed.sample_year//5*5
    period=timed.groupby("period_start").agg(n=("sample_id","size"),k=("ncei_accession_number","nunique"),
        refs=("short_reference","nunique"),median=("microplastics_measurement","median"))
    period=period[period.n>=50];years=period.index;x=np.arange(len(period))
    baseline=period.loc[years<2010,"median"].median();latest=period.loc[2020,"median"]
    verify("93-fold estimand",round(latest/baseline)==93,(baseline,latest,latest/baseline))
    discrepancies.append("13A: the saved 93-fold baseline is the median of five pre-2010 period medians, 0.0027. It is not one designated baseline period. The 1990–1994 median also equals 0.0027.")
    period.to_csv(TABLES/"five_year_water.csv")
    fig=canvas("Recorded concentrations appear to rise dramatically",f"Latest / median of pre-2010 period medians = {latest/baseline:.1f}×; changing samples and protocols")
    ax=axis(fig,[.10,.39,.84,.37]);support_ax=axis(fig,[.10,.18,.84,.13])
    ax.plot(x,period["median"],"o-",color=BLUE,lw=2)
    for i,value in enumerate(period["median"]):ax.text(i,value+.008,f"{value:.4g}",ha="center",fontsize=12)
    ax.axhline(baseline,color=GREY,ls="--",lw=1);ax.set(ylabel="Median pieces/m³ water",ylim=(0,.30),xticks=[])
    support_ax.bar(x,period.n,color=UNKNOWN)
    for i,row in enumerate(period.itertuples()):support_ax.text(i,row.n+130,f"{row.n:,}\nk={row.k}",ha="center",fontsize=9)
    support_ax.set(xlim=ax.get_xlim(),ylim=(0,6000),ylabel="n",xticks=x,xticklabels=[f"{p}\n–{p+4}" for p in years])
    save(fig,"13a_apparent_historical_trend","water CSV; EDA cells 57–59",len(timed),"line and support bars","pieces/m³ water",
        "The pooled archive series rises sharply.","Date-review rows excluded. Periods need n≥50; zeros retained. k = accessions.",73)
    mix=pd.crosstab(timed.period_start,timed.sampling_method.where(timed.sampling_method.isin(["Neuston net","Manta net"]),"Other")).reindex(years)
    mix=mix.div(mix.sum(axis=1),axis=0)*100
    verify("recent instrument shares",np.allclose(mix.loc[2020,["Neuston net","Manta net","Other"]],[3.9039039,78.4784785,17.6176176],atol=.01),mix.loc[2020].to_dict())
    mix.to_csv(TABLES/"method_composition.csv")
    fig=canvas("Sampling instruments changed across the same periods",f"{int(period.n.sum()):,} date-eligible water observations across supported periods; {timed.ncei_accession_number.nunique()} accessions")
    ax=axis(fig,[.10,.22,.84,.52]);bottom=np.zeros(len(years))
    for method,color,hatch in [("Neuston net",BLUE,""),("Manta net",ORANGE,"//"),("Other",UNKNOWN,"..")]:
        values=mix[method].to_numpy();ax.bar(x,values,bottom=bottom,color=color,hatch=hatch,label=method,width=.65)
        for i,(value,b) in enumerate(zip(values,bottom)):
            if value>18:ax.text(i,b+value/2,f"{value:.0f}%",ha="center",va="center",color="white" if method=="Neuston net" else NAVY,fontsize=12)
        bottom+=values
    ax.set(ylim=(0,100),ylabel="Observations (%)",xticks=x,xticklabels=[f"{p}\n–{p+4}" for p in years])
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.04),ncol=3,frameon=False,fontsize=13)
    save(fig,"13b_sampling_method_change","water CSV; EDA cell 62",len(timed),"100% stacked bar","percent observations",
        "Neuston gives way to Manta and other methods.","2020–2024: 3.9% Neuston, 78.5% Manta, 17.6% other.",73)
    fig=canvas("Method-specific trends differ from the pooled pattern");ax=axis(fig,[.11,.22,.83,.52]);method_tables=[]
    for method,color,marker,ls in [("Neuston net",BLUE,"o","-"),("Manta net",ORANGE,"D","--")]:
        original_method=timed[timed.sampling_method.eq(method)]
        d=original_method.groupby("period_start").agg(size=("microplastics_measurement","size"),median=("microplastics_measurement","median"),studies=("ncei_accession_number","nunique")).reindex(years)
        d.loc[d["size"].lt(50)|d["size"].isna(),"median"]=np.nan
        supported=original_method[original_method.period_start.isin(d.index[d['median'].notna()])]
        ax.plot(x,d["median"],color=color,marker=marker,ls=ls,lw=2,label=f"{method}: n={len(supported):,}, k={supported.ncei_accession_number.nunique()}")
        method_tables.append(d.assign(method=method).reset_index())
    ax.set_yscale("symlog",linthresh=.001)
    ax.set(ylabel="Median pieces/m³ water\n(symmetric log scale; zero retained)",xticks=x,xticklabels=[f"{p}\n–{p+4}" for p in years])
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.05),ncol=2,frameon=False,fontsize=12)
    save(fig,"13c_method_specific_trends","water CSV; EDA cell 65",len(timed),"method line","pieces/m³ water, symlog",
        "Instrument-restricted curves differ from the pooled rise.","At least 50 observations per method/period. Missing support creates gaps.",73)
    pd.concat(method_tables).to_csv(TABLES/"method_trends.csv",index=False)
    values=nurdle.standardized_nurdle_amount;extreme=values.gt(1000);n_high=int(extreme.sum())
    share=100*values[extreme].sum()/values.sum();search_share=100*extreme.mean()
    verify("extreme Nurdle count",n_high==62 and len(values)==10615,(n_high,len(values),share))
    fig=canvas("A tiny fraction of searches dominates reported amounts","Summed standardized reports, not a verified total of physical pellets")
    ax=axis(fig,[.25,.27,.68,.44])
    for i,value in enumerate([search_share,share]):
        ax.barh(i,value,color=ORANGE,height=.38,hatch="//");ax.barh(i,100-value,left=value,color=BLUE,height=.38)
        if i==0:
            ax.annotate(f"{n_high:,}/{len(values):,} = {value:.2f}%",(value/2,i+.19),xytext=(15,i-.43),
                arrowprops={"arrowstyle":"-","color":GREY},ha="center",fontsize=14)
        else:ax.text(value/2,i,f"{value:.2f}%",ha="center",va="center",fontsize=15)
        ax.text(value+(100-value)/2,i,f"{100-value:.2f}%",ha="center",va="center",color="white",fontsize=15)
    ax.set(yticks=[0,1],yticklabels=["Searches","Summed standardized\namounts"],xlim=(0,100),ylim=(1.5,-.7),xlabel="Share (%)")
    ax.legend(handles=[patches.Patch(facecolor=ORANGE,hatch="//",label="Above 1,000 standardized pieces/10 min"),
        patches.Patch(facecolor=BLUE,label="Other reports")],loc="lower center",bbox_to_anchor=(.5,1.02),ncol=2,frameon=False,fontsize=10)
    save(fig,"14a_nurdle_extreme_contribution","analytical_nurdle_patrol.csv",len(values),"100% stacked bars",
        "standardized pieces/10 min","A few records dominate the standardized sum.","The 0.58% segment is drawn to scale.",1)
    pd.DataFrame([dict(extreme_n=n_high,all_n=len(values),search_share_pct=search_share,sum_share_pct=share)]).to_csv(TABLES/"nurdle_extremes.csv",index=False)
    np_time=nurdle.loc[~nurdle.date_review_flag].copy();np_time["lat_r"]=np_time.latitude.round(2);np_time["lon_r"]=np_time.longitude.round(2)
    sites=np_time.groupby(["beach_location","lat_r","lon_r"]).agg(
        state=("state","first"),size=("standardized_nurdle_amount","size"),
        median=("standardized_nurdle_amount","median")).reset_index()
    first=sites[sites.beach_location.eq("Galveston Bay - Texas City dike")&sites["size"].ge(5)].sort_values("median",ascending=False).iloc[0]
    second=sites[sites.beach_location.eq("Texas City dike")&sites["size"].ge(5)].sort_values("median",ascending=False).iloc[0]
    verify("two Texas groups",first["size"]==5 and first["median"]==16135 and second["size"]==8 and second["median"]==286,(first.to_dict(),second.to_dict()))
    local=np_time[np_time.longitude.between(-95.25,-94.4)&np_time.latitude.between(28.9,29.9)]
    fig=canvas("Two recorded Texas City groups merit follow-up","Separate archived names and rounded-location groups remain separate")
    ax=axis(fig,[.08,.18,.52,.60])
    for s in shapes(ROOT/"reference_data/eda_extension/ne_10m_coastline.zip"):
        edges=list(s.parts)+[len(s.points)]
        for a,b in zip(edges,edges[1:]):
            line=np.array(s.points[a:b])
            if line[:,0].max()>=-95.25 and line[:,0].min()<=-94.4 and line[:,1].max()>=28.9 and line[:,1].min()<=29.9:
                ax.plot(line[:,0],line[:,1],color="#A9B6C0",lw=.7,zorder=0)
    ax.scatter(local.longitude,local.latitude,s=14,color=UNKNOWN,alpha=.4,label=f"Individual searches (n={len(local):,})")
    for row,color,marker in [(first,RED,"D"),(second,BLUE,"s")]:
        ax.scatter(row.lon_r,row.lat_r,facecolors="none" if marker=="D" else color,marker=marker,s=240 if marker=="D" else 65,edgecolors=color,linewidths=2,zorder=6 if marker=="D" else 5)
    ax.set(xlim=(-95.25,-94.4),ylim=(28.9,29.9),xlabel="Longitude (°)",ylabel="Latitude (°)")
    ax.set_aspect(1/np.cos(np.radians(29.4)))
    fig.text(.65,.29,f"Grey circles: {len(local):,}\nindividual searches",fontsize=12,color=GREY,va="top")
    fig.text(.65,.21,"Summaries overlap at the\nrecorded rounded position.",fontsize=12,color=GREY,va="top")
    fig.text(.65,.12,"Medians: standardized\npieces / 10 min",fontsize=12,color=GREY,va="top")
    for y,my,row,color,title in [(.73,.62,first,RED,"Galveston Bay –\nTexas City dike"),(.48,.425,second,BLUE,"Texas City dike")]:
        fig.text(.65,y,title,color=color,fontsize=17,fontweight="bold",va="top")
        fig.text(.65,my,f"Median {row['median']:,.0f}\nfrom {int(row['size'])} searches",fontsize=16,va="top")
    save(fig,"14b_galveston_nurdle_case_study","nurdle CSV; EDA cell 91",len(local),"local map","standardized pieces/10 min",
        "Separate named sites warrant repeat investigation.","No facility or pollution-source attribution. Coastline: Natural Earth 10m.",1)
    pd.DataFrame([first,second]).to_csv(TABLES/"texas_city_groups.csv",index=False)
    fig=canvas("How pellet leakage can reach shorelines","Conceptual pathway supported by external evidence, not attribution for these samples")
    ax=axis(fig,[.04,.22,.92,.48]);ax.axis("off")
    for x,title,detail in [(.02,"Production and handling","Industrial sites and transport"),(.38,"Accidental release","Spills or escaped pellets"),(.73,"Water transport","Shoreline accumulation")]:
        ax.text(x,.72,title,fontsize=17,fontweight="bold");ax.text(x,.52,detail,fontsize=13,color=GREY)
    for a,b in [(.29,.36),(.66,.71)]:ax.annotate("",(b,.65),(a,.65),arrowprops={"arrowstyle":"->","color":BLUE,"lw":2.5})
    for i in range(3):
        icon=axis(fig,[.09+i*.32,.23,.20,.21]);icon.set(xlim=(0,1),ylim=(0,1));icon.axis("off")
        if i==0:
            icon.add_patch(patches.Polygon([[.1,.15],[.1,.55],[.3,.7],[.3,.55],[.5,.7],[.5,.55],[.88,.55],[.88,.15]],
                closed=True,fill=False,edgecolor=NAVY,lw=2))
            icon.add_patch(patches.Rectangle((.69,.55),.10,.28,fill=False,edgecolor=NAVY,lw=2))
            for xx in [.24,.45,.66]:icon.add_patch(patches.Rectangle((xx,.28),.09,.10,facecolor=BLUE))
        elif i==1:
            icon.add_patch(patches.Polygon([[.15,.87],[.6,.87],[.7,.50],[.25,.38]],closed=True,fill=False,edgecolor=NAVY,lw=2))
            icon.plot([.25,.55],[.69,.69],color=NAVY,lw=2)
            icon.scatter([.56,.64,.73,.68,.84],[.43,.34,.20,.10,.12],s=45,color=ORANGE,edgecolors=NAVY,linewidths=.5)
        else:
            for yy in [.23,.44,.65]:
                xx=np.linspace(.06,.6,70);icon.plot(xx,yy+.04*np.sin(xx*28),color=BLUE,lw=1.8)
            icon.plot([.70,.85],[.1,.85],color=NAVY,lw=2)
            icon.scatter([.79,.84,.88,.83],[.3,.47,.62,.18],s=40,color=ORANGE,edgecolors=NAVY,linewidths=.5)
    save(fig,"14c_industrial_pellet_pathway","California Water Boards Nurdle page; ITOPF Plastic Pellets",None,"concept diagram","none",
        "Handling and transport can lead to accidental releases.","Potential pathway only. No specific facility is established as a source.")
    storms=[("Hanna","2020-07-25"),("Laura","2020-08-27"),("Ida","2021-08-29"),("Nicholas","2021-09-14"),("Beryl","2024-07-08"),("Francine","2024-09-11")]
    gulf=np_time[np_time.state.isin(["Texas","Louisiana"])].copy();gulf["date"]=pd.to_datetime(gulf.sample_date);records=[]
    for name,date in storms:
        date=datetime.fromisoformat(date)
        pre=gulf.loc[gulf.date.ge(date-timedelta(days=30))&gulf.date.lt(date),"standardized_nurdle_amount"]
        post=gulf.loc[gulf.date.gt(date)&gulf.date.le(date+timedelta(days=30)),"standardized_nurdle_amount"]
        records.append(dict(storm=name,landfall=date.date(),before=pre.median(),after=post.median(),n_before=len(pre),n_after=len(post)))
    storm_table=pd.DataFrame(records)
    verify("six storm windows",np.allclose(storm_table[["before","after","n_before","n_after"]],[
        [6.5,16,56,29],[23,62,29,67],[10,20,33,74],[10,22,37,87],[1,27,9,9],[8.5,18,20,15]]),records)
    discrepancies.append("15: the original EDA pools Texas AND Louisiana for every storm. These figures preserve its exact timestamp comparisons, including the strict after-landfall window.")
    fig=canvas("Post-storm median reports were higher in all six windows","Texas and Louisiana pooled for each 30-day window; observational comparisons")
    ax=axis(fig,[.18,.20,.69,.58])
    for i,row in enumerate(storm_table.itertuples()):
        ax.plot([row.before,row.after],[i,i],color="#CBD5E1",lw=2)
        ax.scatter(row.before,i,color=BLUE,marker="o",s=90,zorder=3);ax.scatter(row.after,i,color=ORANGE,marker="D",s=90,zorder=3)
        ax.annotate(f"{row.before:g} (n={row.n_before})",(row.before,i),xytext=(0,-23),textcoords="offset points",ha="center",fontsize=12)
        ax.annotate(f"{row.after:g} (n={row.n_after})",(row.after,i),xytext=(0,12),textcoords="offset points",ha="center",fontsize=12)
    ax.set(yticks=range(6),yticklabels=[f"{r.storm}  {r.landfall.year}" for r in storm_table.itertuples()],xlim=(0,72),ylim=(5.6,-.8),xlabel="Median standardized pieces / 10 min")
    ax.scatter([],[],color=BLUE,marker="o",label="Before");ax.scatter([],[],color=ORANGE,marker="D",label="After")
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.04),ncol=2,frameon=False)
    save(fig,"15_hurricane_before_after","nurdle CSV; EDA cell 94",len(gulf),"paired dots","standardized pieces/10 min",
        "All six windows have higher post-storm medians.","Volunteers, sites and seasons differ. Beryl has n=9 per side. Causation unestablished.",1)
    storm_table.to_csv(TABLES/"storm_windows.csv",index=False)
    return before

def photos():
    import subprocess
    records=[]
    items=[
        dict(filename="11a_manta_net_photo",
             source_url="https://commons.wikimedia.org/wiki/File:Mise_en_%C5%93uvre_d%27un_filet_Manta_(Ifremer_00721-83313_-_36583).jpg",
             download_url="https://image.ifremer.fr/data/00721/83313/hd/36583.jpg",
             author="Olivier Dugornay / Ifremer",license="CC BY 4.0",
             license_url="https://creativecommons.org/licenses/by/4.0/",label="Manta net",retrieved_resolution="Original"),
        dict(filename="11b_neuston_net_photo",
             source_url="https://commons.wikimedia.org/wiki/File:Fis00999_(27889417360).jpg",
             download_url="https://live.staticflickr.com/7587/27889417360_2d6288e5c3_b.jpg",
             author="Allen Shimada, NOAA/NMFS/OST / NOAA Photo Library",license="CC BY 2.0",
             license_url="https://creativecommons.org/licenses/by/2.0/",label="Neuston tow net",retrieved_resolution="1024 x 768 source preview; full-resolution original blocked")]
    for item in items:
        name=item["filename"]; original=OUT/"photos"/(name+"_source.jpg")
        try:
            if not original.exists():
                subprocess.run(["curl.exe","--fail","--location","--max-time","20","--connect-timeout","5",
                    item["download_url"],"--output",str(original)],check=True,capture_output=True,timeout=25)
            with Image.open(original) as decoded:
                decoded.load()
                image=decoded.copy()
            fig=canvas(item["label"],"Verified instrument photograph / mesh specifications vary by study")
            ax=axis(fig,[.055,.14,.89,.66]);ax.imshow(image);ax.axis("off")
            save(fig,name,item["source_url"],None,"photograph","none",item["label"],
                f"Photo: {item['author']}. {item['license']}. Source preview; full credits in photo_attribution.csv.")
            records.append(dict(**item,changes="Source download bytes preserved. Separate export resized and labelled.",
                verification="Instrument description and license checked on Commons, 2026-12-13.",
                sha256=hashlib.sha256(original.read_bytes()).hexdigest()))
            verify(name+" image resolution",image.width>=1000,image.size)
            if "preview" in item["retrieved_resolution"]:
                discrepancies.append(name+": licensed source preview available at 1024 x 768; full-resolution original download blocked. PNG/SVG exports cannot add photograph detail.")
        except Exception as error:
            if original.exists() and name=="11a_manta_net_photo":original.unlink()
            discrepancies.append(f"{name}: licensed photograph identified, but download unavailable ({type(error).__name__}). Source and license: {item['source_url']}, {item['license_url']}.")
    pd.DataFrame(records).to_csv(OUT/"photo_attribution.csv",index=False)
    pd.DataFrame(items).to_csv(REF/"photo_source_catalog.csv",index=False)

def screenshots():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",args=["--no-sandbox"])
        for name,source in [("16a_global_explorer","s10_global_ocean_explorer"),("16b_temporal_explorer","s13_ocean_time_explorer")]:
            page=browser.new_page(viewport={"width":1920,"height":1080},offline=True)
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            try:
                path=ROOT/"figures/explanatory_final"/(source+".html")
                page.goto(path.as_uri());page.wait_for_selector("#chart .main-svg")
                for field,value in [("ocean","Pacific Ocean"),("method","Manta net"),("first","2015"),("last","2020")]:page.select_option("#"+field,value)
                label=page.locator("#summary").inner_text()
                verify(name+" filter count",label.startswith("898 observations from 9 accession"),label)
                verify(name+" script errors",not errors,errors)
                capture=REF/(name+"_actual_screenshot.png");page.screenshot(path=str(capture),full_page=True)
                image=Image.open(capture);image.save(OUT/(name+".png"),dpi=(300,300))
                import base64
                encoded=base64.b64encode(capture.read_bytes()).decode()
                (OUT/(name+".svg")).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{image.width}" height="{image.height}" viewBox="0 0 {image.width} {image.height}"><image width="{image.width}" height="{image.height}" xlink:href="data:image/png;base64,{encoded}"/></svg>',encoding="utf-8")
                manifest.append(dict(filename=name,source_file=str(path.relative_to(ROOT)),observation_count=898,accession_count=9,
                    chart_type="actual browser screenshot",measurement_unit="pieces/m³ water",main_insight="Filters show coverage and estimates.",
                    limitations="SVG embeds a real screenshot raster, not editable dashboard data.",formats="1920 px PNG 300 DPI metadata; raster-embedded SVG"))
            except Exception as error:discrepancies.append(f"{name}: screenshot unavailable: {error}")
            page.close()
        browser.close()

def accessibility():
    matrices={"Normal":np.eye(3),
        "Deuteranopia":[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]],
        "Protanopia":[[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]],
        "Tritanopia":[[1.255528,-.076749,-.178779],[-.078411,.930809,.147602],[.004733,.691367,.303900]]}
    source=Image.open(OUT/"12_ocean_ranking_reversal.png").convert("RGB");previews=[]
    for name,matrix in matrices.items():
        rgb=np.asarray(source)/255;linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        result=np.clip(linear@np.array(matrix).T,0,1);display=np.where(result<=.0031308,12.92*result,1.055*result**(1/2.4)-.055)
        previews.append((name,(display*255).astype("uint8")))
    previews.append(("Grayscale",np.asarray(source.convert("L").convert("RGB"))))
    fig=canvas("Labels and values remain readable across colour previews","Illustrative Machado full-severity simulations and grayscale; no formal certification",size=(16,11))
    for i,(label,image) in enumerate(previews):
        ax=axis(fig,[.025+(i%2)*.5,.12+(2-i//2)*.24,.45,.215]);ax.imshow(image);ax.axis("off");ax.set_title(label,fontsize=15)
    save(fig,"17_accessibility_comparison","ranking reversal; Machado matrices in existing ethics notebook",None,"vision simulations","none",
        "Labels, values and hatching supplement colour.","Simulation cannot replace audience or assistive-technology testing.")
    def luminance(color):
        rgb=np.array([int(color[i:i+2],16)/255 for i in [1,3,5]])
        linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        return float(linear@np.array([.2126,.7152,.0722]))
    ratios=[dict(foreground=c,background="#FFFFFF",ratio=1.05/(luminance(c)+.05)) for c in [NAVY,GREY]]
    pd.DataFrame(ratios).to_csv(TABLES/"text_contrast.csv",index=False)
    verify("text contrast",all(r["ratio"]>=4.5 for r in ratios),ratios)

def finish(before):
    sources={
        "01":"data/original_data.csv; data/ocean_microplastics_cleaned.csv; presentation_assets/reference/ne_110m_land.zip",
        "03":"data/analytical_ocean_water.csv; data/eda_extension/ocean_profiles.csv",
        "04":"data/original_data.csv; documentation/missing_value_decisions.csv",
        "05":"data/original_data.csv; data/ocean_microplastics_cleaned.csv; audit/category_changes.csv; audit/invalid_value_corrections.csv; audit/classification_corrections.csv; audit/geographic_fill_log.csv",
        "06":"data/ocean_microplastics_cleaned.csv; Ocean_Microplastics_Cleaning_Simple.ipynb",
        "07":"data/ocean_microplastics_cleaned.csv; data/analytical_ocean_water.csv; audit/outlier_group_report.csv",
        "08":"documentation/reduction_column_decisions.csv; data/ocean_microplastics_analytical.csv; data/analytical_study_monthly_summary.csv; Ocean_Microplastics_Reduction_Transformation.ipynb",
        "09":"data/analytical_ocean_water.csv",
        "11":"Conceptual diagram based on sampling_method and mesh_size_mm, data/ocean_microplastics_cleaned.csv",
        "12":"data/eda_extension/cross_ocean_common_support.csv; data/analytical_ocean_water.csv; data/eda_extension/coast_distance_features.csv",
        "12b":"data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 50",
        "13a":"data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cells 57-59",
        "13b":"data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 62",
        "13c":"data/analytical_ocean_water.csv; Ocean_Microplastics_EDA.ipynb physical cell 65",
        "14a":"data/analytical_nurdle_patrol.csv",
        "14b":"data/analytical_nurdle_patrol.csv; reference_data/eda_extension/ne_10m_coastline.zip; Ocean_Microplastics_EDA.ipynb physical cell 91",
        "14c":"https://www.waterboards.ca.gov/sanfranciscobay/water_issues/programs/stormwater/Industrial/Nurdle.html; https://www.itopf.org/knowledge-resources/documents-guides/plastic-pellets/",
        "15":"data/analytical_nurdle_patrol.csv; Ocean_Microplastics_EDA.ipynb physical cell 94",
        "17":"presentation_assets/12_ocean_ranking_reversal.png; Ocean_Microplastics_Ethics.ipynb"
    }
    for row in manifest:
        prefix=row['filename'].split('_')[0]
        if prefix in sources:row['source_file']=sources[prefix]
    pd.DataFrame(manifest).to_csv(OUT/"figure_manifest.csv",index=False)
    for row in manifest:
        for ext in ["png","svg"]:verify(row["filename"]+" "+ext,(OUT/(row["filename"]+"."+ext)).is_file(),"exists")
        picture=Image.open(OUT/(row['filename']+'.png'));picture.load()
        verify(row['filename']+' 300 DPI',all(abs(v-300)<.1 for v in picture.info.get('dpi',(0,0))),picture.info.get('dpi'))
        import xml.etree.ElementTree as ET
        parsed=ET.parse(OUT/(row['filename']+'.svg'))
        verify(row['filename']+' SVG valid',parsed.getroot().tag.endswith('svg'),'XML parsed')
    verify("original file hashes preserved",before==snapshot(),len(before))
    pd.DataFrame(checks).to_csv(TABLES/"validation_results.csv",index=False)
    pd.DataFrame(layout_checks).to_csv(TABLES/"layout_checks.csv",index=False)
    (TABLES/"preserved_hashes.json").write_text(json.dumps(before,indent=2),encoding="utf-8")
    (TABLES/"discrepancies.json").write_text(json.dumps(discrepancies,indent=2),encoding="utf-8")
    thumbs=[p for p in sorted(OUT.glob("*.png")) if p.stem!="contact_sheet"];rows=(len(thumbs)+3)//4
    board=Image.new("RGB",(2400,390*rows),"white");draw=ImageDraw.Draw(board)
    for i,path in enumerate(thumbs):
        image=Image.open(path);image.thumbnail((580,340));x=600*(i%4);y=390*(i//4)
        board.paste(image,(x+(600-image.width)//2,y+25));draw.text((x+8,y+6),path.stem,fill=NAVY)
    board.save(OUT/"contact_sheet.png",dpi=(300,300))
    lines=["# Marine Microplastics presentation assets",
        "Run python presentation_assets/generate_visualizations.py from the repository root. Saved inputs remain read-only. Only calculations required to verify displayed statistics are reproduced.",
        "Install pip install -r presentation_assets/requirements.txt. Chrome is required for real browser screenshots. Cached references and photos support offline reruns.",
        "Scientific figures use PNG 300 DPI and SVG with text preserved. Photo and screenshot SVGs contain raster evidence. All originals remain unchanged.",
        "The collection provides alternatives for a presentation capped at 15 slides. It does not require a separate slide for every asset. No presentation was created.",
        "## Figures"]
    for row in manifest:lines.append(f"- **{row['filename']}**. {row['main_insight']} {row['limitations']} Source {row['source_file']}.")
    lines+=["## Discrepancies and scope",*discrepancies,
        "## Reference data",
        "Natural Earth land https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/ . Download https://naciscdn.org/naturalearth/110m/physical/ne_110m_land.zip . Public domain https://www.naturalearthdata.com/about/terms-of-use/ . WGS84 coordinates transformed to Robinson for the global map. Local coastline uses the project's cached Natural Earth 10m archive.",
        "Pellet pathway sources https://www.waterboards.ca.gov/sanfranciscobay/water_issues/programs/stormwater/Industrial/Nurdle.html and https://www.itopf.org/knowledge-resources/documents-guides/plastic-pellets/ . These establish potential pathways, not the source of specific project observations.",
        "Photograph author, source URL, download URL, license and modifications appear in photo_attribution.csv. Retain credits when reusing. Unmodified retrieved JPEG bytes are in photos/. The Neuston image is a 1024 x 768 source preview, not the blocked full-resolution original. reference/photo_source_catalog.csv also records the licensed Manta candidate that could not be downloaded.",
        "## Interpretation",
        "06 uses actual *_status rules. Unknown volunteers and durations outside Nurdle Patrol are not automatically structural.",
        "07 is a within-study/method/unit/setting rule, not a single global threshold.",
        "09 includes all zero and extreme measurements. The heavy raw concentration mass near zero is intentional.",
        "10 dashed line at 12.5% is equivalent to eigenvalue one for eight standardized features.",
        "12B uses positive-only log medians, explicitly excluding zero for this estimator.",
        "13A baseline is the median of supported pre-2010 period medians. 13C uses a zero-preserving symmetric log axis. Unsupported periods remain gaps.",
        "14A concerns standardized reported sums. 14B keeps named/two-decimal-coordinate groups separate.",
        "15 preserves exact original timestamp-window selection across both states.",
        "17 simulations are illustrative. Formal accessibility and human usability are unverified."]
    (OUT/"README.md").write_text("\n\n".join(lines)+"\n",encoding="utf-8")
    archive=OUT/"Microplastics_Presentation_Assets.zip"
    with ZipFile(archive,"w",ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file() and p!=archive and "__pycache__" not in p.parts:z.write(p,"presentation_assets/"+p.relative_to(OUT).as_posix())
    print(f"Completed {len(manifest)} figures and {len(checks)} checks. Archive {archive}",flush=True)
    print("Evidence notes:",discrepancies,flush=True)

if __name__=="__main__":
    before=generate()
    photos()
    screenshots()
    accessibility()
    finish(before)
