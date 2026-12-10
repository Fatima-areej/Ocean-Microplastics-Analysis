"""Shared calculations for sections 7–18 of the exploratory notebook."""
from pathlib import Path
from zipfile import ZipFile
import io

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
import shapefile
from scipy.spatial import cKDTree
from scipy.stats import spearmanr, theilslopes

OCEANS = [f"{name} Ocean" for name in ["Atlantic", "Pacific", "Indian", "Arctic", "Southern"]]
STUDY = "ncei_accession_number"
VALUE = "microplastics_measurement"
PELLETS = "standardized_nurdle_amount"
UNIT = "pieces/m³ of water"
SEED = 20261210
BOOTSTRAPS = 499
EARTH_KM = 6371.0088
COAST_BINS = [-1, 10, 50, 100, 500, np.inf]
COAST_LABELS = ["0–10", "10–50", "50–100", "100–500", ">500"]
DEPTH_LABELS = ["Surface (0 m)", "Shallow (>0–10 m)", "Intermediate (>10–200 m)", "Deep (>200 m)"]


def describe(frame, keys, field=VALUE):
    return frame.groupby(keys, observed=True, dropna=False).agg(
        n=(field, "count"), studies=(STUDY, "nunique"), median=(field, "median"),
        mean=(field, "mean"), q25=(field, lambda s: s.quantile(.25)),
        q75=(field, lambda s: s.quantile(.75)), p90=(field, lambda s: s.quantile(.90)),
        p95=(field, lambda s: s.quantile(.95)), maximum=(field, "max"),
        zero_pct=(field, lambda s: 100 * s.eq(0).mean()),
        first_year=("sample_year", "min"), last_year=("sample_year", "max"),
    ).assign(iqr=lambda d: d.q75 - d.q25).reset_index()


def equal_area(latitude, longitude, nx=72, ny=24):
    """Regular longitude × sin(latitude) bins have constant spherical area."""
    x = np.floor(((longitude + 180) % 360) / 360 * nx).astype(int)
    y = np.clip(np.floor((np.sin(np.radians(latitude)) + 1) / 2 * ny).astype(int), 0, ny - 1)
    return x, y


def add_context(data):
    data = data.copy()
    assert data.latitude.between(-90, 90).all() and data.longitude.between(-180, 180).all()
    data["cell_x"], data["cell_y"] = equal_area(data.latitude, data.longitude)
    data["cell"] = data.cell_y.astype(str) + ":" + data.cell_x.astype(str)
    data["period"] = data.sample_year // 5 * 5
    data["decade"] = data.sample_year // 10 * 10
    if "mesh_size_mm" in data:
        data["mesh_band"] = pd.cut(data.mesh_size_mm, [0, .1, .25, .30, .36, .50, 1, np.inf])
    if "water_sample_depth_m" in data:
        data["depth_band"] = pd.cut(data.water_sample_depth_m, [-1, 0, 10, 200, np.inf], labels=DEPTH_LABELS)
    data["latitude_zone"] = pd.cut(data.latitude, [-91, -60, -40, -20, 0, 20, 40, 60, 91])
    data["hemisphere"] = np.where(data.latitude < 0, "South", "North")
    data["season"] = seasons(data.sample_month, data.latitude)
    return data


def seasons(month, latitude):
    north = np.asarray(["Winter", "Spring", "Summer", "Autumn"])[(month.to_numpy() % 12) // 3]
    south = np.asarray(["Summer", "Autumn", "Winter", "Spring"])[(month.to_numpy() % 12) // 3]
    return np.where(np.abs(latitude) < 23.44, "Tropics", np.where(latitude < 0, south, north))


def sphere_xyz(lon_lat):
    lon, lat = np.radians(np.asarray(lon_lat)).T
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def coastline_lines(path):
    with ZipFile(path) as archive:
        name = next(name for name in archive.namelist() if name.endswith(".shp"))
        with shapefile.Reader(shp=io.BytesIO(archive.read(name))) as reader:
            for shape in reader.iterShapes():
                edges = list(shape.parts) + [len(shape.points)]
                for start, end in zip(edges, edges[1:]):
                    line = np.asarray(shape.points[start:end])
                    # natural earth includes a synthetic null island at (0°, 0°)
                    if len(line) == 5 and np.abs(line).max() < .01:
                        continue
                    yield line


def coastline_distance(path, locations):
    """Nearest spherical coast distance, sampled every ≤2 km along great-circle segments."""
    points = []
    for line in coastline_lines(path):
        xyz = sphere_xyz(line)
        starts, ends = xyz[:-1], xyz[1:]
        angle = 2 * np.arcsin(np.clip(np.linalg.norm(ends - starts, axis=1) / 2, 0, 1))
        pieces = np.maximum(1, np.ceil(angle * EARTH_KM / 2).astype(int))
        points.append(xyz)
        for steps in np.unique(pieces[pieces > 1]):
            mask = pieces == steps
            a, b, theta = starts[mask], ends[mask], angle[mask, None]
            for t in np.arange(1, steps) / steps:
                points.append((np.sin((1-t)*theta)*a + np.sin(t*theta)*b) / np.sin(theta))
    tree = cKDTree(np.concatenate(points))
    chord, _ = tree.query(sphere_xyz(locations[["longitude", "latitude"]]))
    return 2 * EARTH_KM * np.arcsin(np.clip(chord / 2, 0, 1))


def preview_lines(lines, step=5, minimum_vertices=5):
    """Decimate display outlines and split any antimeridian crossings."""
    for line in lines:
        if len(line) < minimum_vertices:
            continue
        preview = line[np.unique(np.r_[np.arange(0, len(line), step), len(line) - 1])]
        yield from np.split(preview, np.flatnonzero(np.abs(np.diff(preview[:, 0])) > 180) + 1)


def spatial_summary(water):
    cells = describe(water, ["cell", "cell_x", "cell_y"])
    extra = water.groupby("cell").agg(
        methods=("sampling_method", lambda s: " | ".join(sorted(set(s)))),
        oceans=("ocean", lambda s: " | ".join(sorted(set(s)))),
        dominant_study_share=(STUDY, lambda s: s.value_counts(normalize=True).iloc[0]),
        years=("sample_year", "nunique"), review_share=("outlier_review_flag", "mean"))
    cells = cells.join(extra, on="cell")
    cells["area_km2"] = 4 * np.pi * EARTH_KM**2 / (72 * 24)
    cells["longitude"] = (cells.cell_x + .5) * 5 - 180
    cells["latitude"] = np.degrees(np.arcsin((cells.cell_y + .5) / 12 - 1))
    cells["support"] = np.where((cells.n >= 20) & (cells.studies >= 3), "multi-study coverage", "limited coverage")
    return cells


def weight_median(values, weights):
    order = np.argsort(values, kind="stable")
    running = np.cumsum(np.asarray(weights)[order])
    return np.asarray(values)[order][np.searchsorted(running, running[-1] / 2)]


def common_support(data, pair, stages):
    """Give each shared stratum equal weight, then balance studies inside it."""
    records = []
    for label, keys, within_study, balanced in stages:
        sample = data[data.ocean.isin(pair)].dropna(subset=keys).copy()
        sample["_stratum"] = list(map(tuple, sample[keys].to_numpy())) if keys else [()] * len(sample)
        support = sample.groupby(["_stratum", "ocean"], observed=True).size().unstack(fill_value=0)
        support = support.reindex(columns=pair, fill_value=0)
        shared = support.index[support.ge(5 if keys else 1).all(axis=1)]
        sample = sample[sample._stratum.isin(shared)]
        for ocean in pair:
            part = sample[sample.ocean.eq(ocean)]
            if part.empty:
                estimate = np.nan
            elif not keys and not balanced:
                estimate = part[VALUE].median()
            else:
                weights = 1 / part.groupby("_stratum")[VALUE].transform("size")
                if balanced:
                    counts = part.groupby("_stratum")[STUDY].transform("nunique")
                    weights = 1 / (counts * part.groupby(["_stratum", STUDY])[VALUE].transform("size"))
                estimate = weight_median(part[VALUE], weights)
            records.append(dict(ocean_a=pair[0], ocean_b=pair[1], stage=label, ocean=ocean,
                                n=len(part), studies=part[STUDY].nunique(), shared_strata=len(shared),
                                cells=part.cell.nunique(), median=estimate, same_study=within_study))
    return records


def within_study_contrast(data, group_fields, exposure, first, second, value=VALUE, min_rows=5):
    """Pair medians only where both levels occur inside the same protocol group."""
    use = data.loc[data[exposure].isin([first, second])].dropna(subset=group_fields + [value])
    stats = use.groupby(group_fields + [exposure], observed=True)[value].agg(["size", "median"]).unstack()
    required = [("size", first), ("size", second)]
    if not all(key in stats for key in required):
        return pd.DataFrame(columns=group_fields + ["n_first", "n_second", "median_first", "median_second", "difference"])
    stats = stats.loc[stats[required].ge(min_rows).all(axis=1)]
    return pd.DataFrame(dict(n_first=stats["size"][first], n_second=stats["size"][second],
                             median_first=stats["median"][first], median_second=stats["median"][second],
                             difference=stats["median"][second]-stats["median"][first])).reset_index()


def trend_rows(data, keys, value=VALUE, min_years=5, min_per_year=5, min_span=5):
    rows = []
    for key, group in data.dropna(subset=keys).groupby(keys, observed=True):
        annual = group.groupby("sample_year")[value].agg(["size", "median"])
        annual = annual[annual["size"] >= min_per_year]
        span = int(annual.index.max() - annual.index.min()) if len(annual) else 0
        supported = len(annual) >= min_years and span >= min_span
        slope = theilslopes(annual["median"], annual.index).slope if supported else np.nan
        rho = spearmanr(annual.index, annual["median"]).statistic if supported and annual["median"].nunique()>1 else np.nan
        used = group[group.sample_year.isin(annual.index)]
        rows.append(dict(zip(keys, key if isinstance(key, tuple) else (key,)), years=len(annual),
                         span=span, n=len(used), studies=used[STUDY].nunique(),
                         slope_per_year=slope, spearman=rho,
                         status="descriptive slope" if supported else "insufficient yearly support"))
    return pd.DataFrame(rows)


def cluster_interval(groups, statistic=np.median, min_clusters=6, seed=SEED):
    """Percentile bootstrap resampling complete clusters, conditional on observed clusters."""
    groups = list(groups)
    if len(groups) < min_clusters:
        return np.nan, np.nan
    rng = np.random.default_rng(seed)
    draws = [statistic(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]))
             for _ in range(BOOTSTRAPS)]
    return tuple(np.quantile(draws, [.025, .975]))


def plot_finish(fig, folder, name, title, note, display_plot=True):
    for axis in fig.axes:
        if axis.get_xlabel() in {"Sample year", "Year"}:
            axis.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
        if axis.get_ylabel() == "Water-sample depth (m)":
            low, high = sorted(axis.get_ylim())
            ceiling = max(1, high)
            axis.set_ylim((ceiling, 0) if axis.yaxis_inverted() else (0, ceiling))
    fig.suptitle(title, fontsize=15, fontweight="bold")
    fig.text(.02, .013, "Source: NOAA NCEI analytical exports. " + note, fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, .055, 1, .94))
    fig.savefig(folder / f"{name}.png", dpi=160, bbox_inches="tight")
    if display_plot:
        plt.show()
    plt.close(fig)


def log_axis(axis, label, axis_name="y", threshold=.001):
    if axis_name == "y":
        axis.set_yscale("symlog", linthresh=threshold)
        axis.set_ylabel(label)
    else:
        axis.set_xscale("symlog", linthresh=threshold)
        axis.set_xlabel(label)


def map_points(axis, data, coast, color=None, size=8, **kwargs):
    axis.add_collection(coast())
    axis.set(xlim=(-180, 180), ylim=(-90, 90), xlabel="Longitude (°)", ylabel="Latitude (°)")
    axis.set_xticks([-180, -90, 0, 90, 180])
    axis.set_yticks([-60, 0, 60])
    return axis.scatter(data.longitude, data.latitude, c=color, s=size, **kwargs)


def hotspot_screen(water):
    keys = ["ocean", "sampling_method", "mesh_band", "depth_band", "period"]
    use = water.dropna(subset=keys).copy()
    groups = use.groupby(keys, observed=True)[VALUE]
    use["reference_p90"] = groups.transform(lambda s: s.quantile(.90))
    use["reference_n"] = groups.transform("size")
    use["reference_studies"] = use.groupby(keys, observed=True)[STUDY].transform("nunique")
    use = use.loc[use.reference_n.ge(50) & use.reference_studies.ge(3)]
    screens = []
    for cell_n, study_n in [(10, 2), (20, 3), (30, 4)]:
        for key, group in use.groupby(keys + ["cell"], observed=True):
            by_study = group.groupby(STUDY)[VALUE].agg(["median", "size"])
            by_study = by_study.loc[by_study["size"].ge(3)]
            eligible_group = group[group[STUDY].isin(by_study.index)]
            median = by_study["median"].median()
            p90 = group.reference_p90.iloc[0]
            candidate = (len(eligible_group) >= cell_n and len(by_study) >= study_n
                         and (by_study["median"] > p90).sum() >= study_n)
            screens.append(dict(zip(keys + ["cell"], key), min_n=cell_n, min_studies=study_n,
                                n=len(eligible_group), studies=len(by_study), median=median,
                                reference_p90=p90, studies_above_p90=int((by_study["median"]>p90).sum()),
                                candidate=candidate))
    return pd.DataFrame(screens)


def write_explorer(frames, coastline, path, temporal=False):
    """Embed the saved observations so filters recompute summaries locally."""
    from html import escape
    import json
    from plotly.offline import get_plotlyjs

    fields = ["ocean", "sampling_method", "sample_year", "cell_x", "cell_y", STUDY]
    records = {}
    units = {}
    for setting, frame in frames.items():
        value = PELLETS if setting == "Nurdle Patrol" else VALUE
        units[setting] = {"Ocean water": UNIT, "Ocean sediment": "pieces/kg dry sediment",
                          "Beach": "pieces/m³ of sand", "Nurdle Patrol": "standardized pieces/10 min"}[setting]
        use = frame.dropna(subset=fields + [value])
        if temporal:
            use = use.loc[~use.date_review_flag]
        records[setting] = use[fields + [value]].to_numpy().tolist()
    coast_x, coast_y = [], []
    for line in coastline:
        if len(line) < 5:
            continue
        preview = line[np.unique(np.r_[np.arange(0, len(line), 18), len(line)-1])]
        for i, (lon, lat) in enumerate(preview):
            if i and abs(lon-preview[i-1,0])>180:
                coast_x.append(None); coast_y.append(None)
            coast_x.append(round(float(lon), 3)); coast_y.append(round(float(lat), 3))
        coast_x.append(None); coast_y.append(None)
    title = "Ocean time-series explorer" if temporal else "Global sampling and concentration explorer"
    payload = json.dumps(dict(records=records, units=units, x=coast_x, y=coast_y, temporal=temporal),
                         ensure_ascii=True).replace("</", "<\\/")
    template = r"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><style>
body{font:16px system-ui;color:#16313d;background:#fff;margin:2em auto;max-width:1150px;padding:0 1em}
label{display:inline-block;margin:0 1em .8em 0} select{display:block;font:inherit;max-width:17em;padding:.35em}
#chart{min-height:520px} small{display:block;max-width:85ch} :focus-visible{outline:3px solid #0072b2}
[hidden]{display:none}
</style><h1>__TITLE__</h1>
<p id="instructions">Filter observations by setting, ocean, method and year.</p>
<label>Setting<select id="setting"></select></label><label>Ocean<select id="ocean"></select></label>
<label>Method<select id="method"></select></label><label>From year<select id="first"></select></label>
<label>Through year<select id="last"></select></label><label id="metricLabel">Metric<select id="metric"></select></label>
<p id="summary" aria-live="polite"></p><div id="chart" aria-label="Filtered microplastics chart"></div>
<small>Source: NOAA NCEI project analytical exports. Studies are accession proxies. Map cells use equal spherical area.
Methods and studies can remain confounded. Concentration maps use a log colour scale with zeros retained.
The time view omits date-review records and displays years with fewer than five observations as gaps.</small>
<script>__PLOTLY__</script><script>
const data=__DATA__, byId=id=>document.getElementById(id);
const setOptions=(id,items,selected)=>{byId(id).replaceChildren(...items.map(v=>new Option(v,v)));
 if(items.includes(selected))byId(id).value=selected;};
setOptions('setting',Object.keys(data.records),'Ocean water');
setOptions('metric',['Observations','Median concentration','Study count'],'Observations');
byId('metricLabel').hidden=data.temporal;
byId('instructions').textContent+=data.temporal
 ? ' The time series shows annual medians for years with five or more observations.'
 : ' The map shows sampled cells. Blank areas have no displayed evidence.';
function filters(){
 const r=data.records[byId('setting').value], sorted=i=>[...new Set(r.map(d=>d[i]))].sort();
 for(const [id,i] of [['ocean',0],['method',1]])setOptions(id,['All',...sorted(i)],byId(id).value);
 const years=sorted(2).map(String);
 setOptions('first',years,years[0]);setOptions('last',years,years.at(-1));draw();
}
function draw(){
 const setting=byId('setting').value, ocean=byId('ocean').value, method=byId('method').value;
 const first=+byId('first').value,last=+byId('last').value, metric=byId('metric').value, groups=new Map();
 let n=0, studies=new Set();
 for(const [o,m,y,x,s,k,v] of data.records[setting]){
  if((ocean!=='All'&&o!==ocean)||(method!=='All'&&m!==method)||y<first||y>last)continue;
  const key=data.temporal?y:s*72+x;
  if(!groups.has(key))groups.set(key,{values:[],studies:new Set(),min:y,max:y,methods:new Set()});
  const g=groups.get(key);g.values.push(v);g.studies.add(k);g.methods.add(m);
  g.min=Math.min(g.min,y);g.max=Math.max(g.max,y);n++;studies.add(k);
 }
 const q=(v,f)=>{const p=(v.length-1)*f,i=Math.floor(p);return v[i]+(v[Math.ceil(p)]-v[i])*(p-i);};
 const x=[],y=[],c=[],lo=[],hi=[],hover=[];
 const keys=data.temporal?Array.from({length:Math.max(0,last-first+1)},(_,i)=>first+i):groups.keys();
 for(const key of keys){
  const g=groups.get(key);
  if(data.temporal&&(!g||g.values.length<5)){x.push(key);y.push(null);lo.push(null);hi.push(null);hover.push('Insufficient observations');continue;}
  g.values.sort((a,b)=>a-b);const median=q(g.values,.5);
  const parts=[g.values.length+' observations',g.studies.size+' studies',g.min+'–'+g.max,
               'Median '+median.toPrecision(4)+' '+data.units[setting],
               'IQR '+q(g.values,.25).toPrecision(3)+' to '+q(g.values,.75).toPrecision(3),
               'P90 '+q(g.values,.90).toPrecision(3),[...g.methods].join(', ')];
  if(data.temporal){x.push(key);y.push(median);lo.push(q(g.values,.25));hi.push(q(g.values,.75));}
  else{x.push((key%72+.5)*5-180);y.push(Math.asin((Math.floor(key/72)+.5)/12-1)*180/Math.PI);
       c.push(metric==='Median concentration'?Math.log10(1+median):metric==='Study count'?g.studies.size:g.values.length);}
  hover.push(parts.join('<br>'));
 }
 byId('summary').textContent=n.toLocaleString()+' observations from '+studies.size+' accession studies · '+data.units[setting];
 const layout={margin:{t:55,l:95,r:70,b:70},height:560,paper_bgcolor:'#fff',plot_bgcolor:'#fff',
               title:{text:setting+' · '+(ocean==='All'?'All oceans':ocean)}};
 const series={x,y,text:hover,hovertemplate:'%{text}<extra></extra>',name:'Median'};
 if(data.temporal){
  layout.xaxis={title:{text:'Year'},dtick:last-first<12?1:5,automargin:true};
  layout.yaxis={title:{text:data.units[setting]},rangemode:'nonnegative',automargin:true};
  const bands=[];
  for(let start=0;start<x.length;){
   if(y[start]===null){start++;continue;}
   let end=start+1;
   while(end<x.length&&y[end]!==null)end++;
   const years=x.slice(start,end), lower=lo.slice(start,end), upper=hi.slice(start,end);
   bands.push({x:years,y:lower,mode:'lines',line:{width:0},showlegend:false,hoverinfo:'skip'},
    {x:years,y:upper,mode:'lines',line:{width:0},fill:'tonexty',fillcolor:'rgba(0,114,178,.16)',
     name:'Middle 50%',legendgroup:'spread',showlegend:bands.length===0,hoverinfo:'skip'});
   start=end;
  }
  Plotly.react('chart',[...bands,{...series,mode:'lines+markers',connectgaps:false,
   line:{color:'#0072b2'}}],layout,{responsive:true});
 }else{
  layout.xaxis={title:{text:'Longitude (°)'},range:[-180,180],automargin:true};
  layout.yaxis={title:{text:'Latitude (°)'},range:[-90,90],automargin:true};
  Plotly.react('chart',[{x:data.x,y:data.y,mode:'lines',line:{color:'#abb8be',width:1},hoverinfo:'skip',showlegend:false},
   {...series,mode:'markers',showlegend:false,marker:{symbol:'square',size:9,color:c,colorscale:'Cividis',showscale:true,
      colorbar:{title:{text:metric==='Median concentration'?'log₁₀(1 + median)':metric}}}}],layout,{responsive:true});
 }
}
for(const id of ['ocean','method','first','last','metric'])byId(id).onchange=draw;
byId('setting').onchange=filters;filters();
</script></html>"""
    rendered = template.replace("__TITLE__", escape(title)).replace("__PLOTLY__", get_plotlyjs()).replace("__DATA__", payload)
    Path(path).write_text(rendered, encoding="utf-8")
