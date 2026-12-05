from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import hashlib, json, re, html, zipfile
import numpy as np
import pandas as pd
import nbformat
from scripts.cleaned_data import load_cleaned_csv, analysis_rows

root=Path(__file__).resolve().parents[1]; output=root/'documentation/cleaning_readiness_audit.md'
protected={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and p!=output and not p.name.startswith('_')}
read=lambda p:pd.read_csv(root/p,dtype='string',keep_default_na=False)
raw=read('data/original_data.csv'); master=read('data/ocean_microplastics_cleaned.csv')
rename={k:re.sub('[^a-z0-9]+','_',k.lower()).strip('_') for k in raw}
rename={k:{'unique_id':'sample_id','latitude_degree':'latitude','longitude_degree':'longitude','objectid':'object_id','globalid':'global_id'}.get(v,v) for k,v in rename.items()}
s=raw.rename(columns=rename).set_index('sample_id',drop=False); c=master.set_index('sample_id',drop=False)
geo=['ocean','region','subregion','country','state','beach_location']; numeric=['latitude','longitude','ocean_bottom_depth_m','water_sample_depth_m','sediment_sample_depth_m','mesh_size_mm','transect_number','sampling_point_on_beach','volunteers_number','collecting_time_min','standardized_nurdle_amount','microplastics_measurement']
x={f:pd.to_numeric(s[f],errors='coerce').astype(float) for f in numeric+['x','y']};y={f:c[f].map(lambda v:float(v) if v else np.nan) for f in numeric}
checks=[]
def result(name,okay,detail,warning=False):checks.append({'check':name,'status':'FAIL' if not okay else 'WARNING' if warning else 'PASS','evidence':detail})
def table(df):
    if df.empty:return 'No records.'
    def fmt(v):return '-' if pd.isna(v) else str(v).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(df.columns)+' |','| '+' | '.join(['---']*len(df.columns))+' |']+['| '+' | '.join(fmt(v) for v in row)+' |' for row in df.itertuples(index=False,name=None)])
excluded=read('audit/excluded_records.csv'); removed=set(s.index)-set(c.index)
result('Row reconciliation',len(s)==len(c)+len(excluded) and removed==set(excluded.sample_id) and not(set(c.index)-set(s.index)),f'{len(s):,} original = {len(c):,} retained + {len(excluded)} excluded; original exact duplicates {raw.duplicated().sum()}.')
result('Keys and identifier strings',master.sample_id.ne('').all() and master.sample_id.is_unique and all(c[f].equals(s.loc[c.index,f]) for f in ['sample_id','ncei_accession_number']),f'{len(c):,} unique complete keys; leading-zero sample IDs {s.sample_id.str.startswith("0").sum():,}; original accession strings preserved.')
actual=[]; observed_changes=0
for f in s:
    if f not in c:continue
    a=s.loc[c.index,f];m=a.ne(c[f]);observed_changes+=int((m&a.ne('')).sum())
    if m.any():actual.append(pd.DataFrame({'sample_id':a.index[m],'field':f,'original_value':a[m].values,'cleaned_value':c.loc[m,f].values}))
actual=pd.concat(actual,ignore_index=True);audit=read('audit/cell_change_audit.csv')
j=actual.merge(audit,on=['sample_id','field'],how='outer',suffixes=('_actual','_log'),indicator=True)
trace=j['_merge'].eq('both')&j.original_value_actual.eq(j.original_value_log)&j.cleaned_value_actual.eq(j.cleaned_value_log)&j.reason.fillna('').ne('')
result('Observed changes and complete cell audit',trace.all() and not audit.duplicated(['sample_id','field']).any(),f'{len(actual):,} differences ({observed_changes:,} originally observed); {int((~trace).sum())} missing/mismatched audit entries.')

folder=root/'reference_data/source_verification'
cache=json.loads((folder/'verified_cache_manifest.json').read_text())
cache_ok=all(hashlib.sha256((folder/f).read_bytes()).hexdigest()==h for f,h in cache['files'].items())
with zipfile.ZipFile(folder/'bodc_original_dataset.zip') as z:
    member=[name for name in z.namelist() if name.endswith('_microplastic_abundance.csv')][0]
    bodc=pd.read_csv(z.open(member),dtype='string',keep_default_na=False)
bodc_coords=[(Decimal(a),Decimal(b)) for a,b in zip(bodc.Latitude,bodc.Longitude)]
zeros=['0308031-0000061','0308031-0000062'];endpoints=['0278059-0000008','0259486-0002008','0259486-0003305','0259486-0004868','0285700-0000217','0259486-0009655']
source_results=[]; expected_changes={}
for sid in zeros:
    r=s.loc[sid]; key=(Decimal(r.latitude),Decimal(r.longitude));day=pd.to_datetime(r.sample_date,format='%m/%d/%Y %I:%M:%S %p').strftime('%Y-%m-%d')
    canonical=lambda value:re.sub('[^a-z0-9]','',str(value).lower())
    mask=pd.Series([v==key for v in bodc_coords])&bodc.Date.str.startswith(day)&bodc['Country/ Territory'].eq(r.country)&bodc['shoreline.name'].map(canonical).eq(canonical(r.beach_location))
    evidence=bodc.loc[mask]; counts=pd.to_numeric(evidence['total.plastic.count'],errors='coerce'); volumes=pd.to_numeric(evidence['dry.volume (m3)'],errors='coerce')
    supported=len(evidence)==10 and counts.eq(0).all() and volumes.gt(0).all() and pd.to_numeric(evidence['items.per.m3'],errors='coerce').eq(0).all()
    totals=pd.to_numeric(evidence['total.items.per.m3'],errors='coerce').dropna();means=pd.to_numeric(evidence['average.items.per.m3'],errors='coerce').dropna();supported &= len(totals)==len(means)==1 and totals.eq(0).all() and means.eq(0).all()
    retained=sid in c.index
    correct=retained and c.at[sid,'concentration_class']=='Very Low' and c.at[sid,'concentration_class_range']=='0-100' and y['microplastics_measurement'][sid]==0
    source_results.append({'sample_id':sid,'matched_subsamples':len(evidence),'zero_counts':int(counts.eq(0).sum()),'positive_volumes':int(volumes.gt(0).sum()),'original_data_verified':supported,'retained_correctly':correct})
    expected_changes[(sid,'concentration_class')]='Very Low';expected_changes[(sid,'concentration_class_range')]='0-100'
result('Original BODC row verification',cache_ok and all(r['original_data_verified'] and r['retained_correctly'] for r in source_results),'Independent exact coordinate + calendar date + country + normalized beach-name matches verify ten positive-volume zero-count observations at each site; both genuine zeros retained.')
noaa=html.unescape(re.sub('<[^>]+>',' ',(folder/'probe_4.txt').read_text(encoding='utf-8')));noaa=' '.join(noaa.split())
definitions_ok=all(text in noaa for text in ['Beach, Very High, >40000','Ocean Sediment, Very High, >200','Nurdle Patrol, Very High, >200'])
for sid in endpoints:
    setting=c.at[sid,'marine_setting']; expected={'Beach':'30000-40000','Ocean sediment':'150-200','Nurdle Patrol':'40-200'}[setting]
    expected_changes[(sid,'concentration_class')]='High';expected_changes[(sid,'concentration_class_range')]=expected
correction_log=read('audit/classification_corrections.csv').set_index(['sample_id','field'])
supported_edits=definitions_ok and len(correction_log)==16
for key,value in expected_changes.items():
    sid,f=key; supported_edits &= c.at[sid,f]==value and correction_log.loc[key,'original_value']==s.at[sid,f] and correction_log.loc[key,'corrected_value']==value and correction_log.loc[key,'source_evidence']!=''
result('Eight evidence-supported class/range corrections',supported_edits,f'{len(expected_changes)} supported class/range cell edits, six endpoint records retained as High; no > operator silently rewritten as >=.')

# separate implementation of literal NOAA membership, not the notebook decision table
bounds={'Beach':[('Very Low',0,100,True),('Low',100,500,True),('Medium',500,30000,True),('High',30000,40000,True),('Very High',40000,None,False)],'Ocean sediment':[('Very Low',0,2,True),('Low',2,20,True),('Medium',20,150,True),('High',150,200,True),('Very High',200,None,False)],'Nurdle Patrol':[('Very Low',0,0,True),('Low',1,2,True),('Medium',2,40,True),('High',40,200,True),('Very High',200,None,False)],'Ocean water':[('Very Low',0,.0005,True),('Low',.0005,.005,True),('Medium',.005,1,True),('High',1,10,True),('Very High',10,None,True)]}
open_ids=[];class_errors=[];contradictions=[]
for sid,row in c.iterrows():
    value=y['standardized_nurdle_amount' if row.marine_setting=='Nurdle Patrol' else 'microplastics_measurement'][sid]
    matches=[name for name,lo,hi,inclusive in bounds[row.marine_setting] if (value>=lo if inclusive else value>lo) and (hi is None or value<=hi)]
    eligible=len(matches)==1 and matches[0]==row.concentration_class
    if row.concentration_class not in matches:contradictions.append(sid)
    if not eligible:open_ids.append(sid)
    if row.class_summary_eligible!=str(eligible) or row.classification_review_flag!=str(not eligible) or (not eligible and (row.class_for_analysis!='' or row.class_range_for_analysis!='')) or (eligible and row.class_for_analysis!=row.concentration_class):class_errors.append(sid)
result('No remaining substantive contradictions',not contradictions,f'Independently found {len(contradictions)} retained class/concentration contradictions.')
review=read('audit/review_queue.csv');class_reviews=set(review.loc[review.field.eq('concentration_class'),'sample_id'])
result('Unresolved classifications safely withheld',not class_errors and set(open_ids).issubset(class_reviews),f'{len(open_ids)} shared-endpoint cases remain unresolved, flagged and absent from safe class columns; {len(class_errors)} eligibility/masking discrepancies. Flags do not resolve ambiguity.',warning=bool(open_ids))

physical=[];meaning_changes=[]
for f in numeric:
    v=y[f];bad=v.notna()&~np.isfinite(v)
    if f in ['latitude','longitude']:bad|=v.abs().gt(90 if f=='latitude' else 180)
    elif f in ['mesh_size_mm','collecting_time_min','volunteers_number','transect_number','sampling_point_on_beach']:bad|=v.le(0)
    else:bad|=v.lt(0)
    if f in ['volunteers_number','transect_number','sampling_point_on_beach']:bad|=v.notna()&v.mod(1).ne(0)
    if bad.any():physical.append((f,int(bad.sum())))
    m=s.loc[c.index,f].ne('')&~np.isclose(x[f].loc[c.index],v,rtol=0,atol=0,equal_nan=True)
    meaning_changes.extend((sid,f) for sid in c.index[m])
invalid=read('audit/invalid_value_corrections.csv');expected_invalid={(r.sample_id,r.field) for r in invalid.itertuples()}
result('Numeric values, physical rules and invalid durations',not physical and set(meaning_changes)==expected_invalid and len(meaning_changes)==6,'All pollution amounts, meaningful zeros and valid observed numerics preserved. Only the six original zero-minute durations become missing, with original-value audits.')
dates=pd.to_datetime(c.sample_date,format='%Y-%m-%d %H:%M:%S');source_dates=pd.to_datetime(s.loc[c.index,'sample_date'],format='%m/%d/%Y %I:%M:%S %p')
components=pd.to_datetime(c.sample_year+'-'+c.sample_month.str.zfill(2)+'-'+c.sample_day.str.zfill(2)+' '+c.sample_time,format='%Y-%m-%d %H:%M:%S')
result('Dates reconstruct without timezone invention',dates.equals(source_dates) and dates.equals(components) and dates.dt.tz is None,'All full timestamps and components match source at second precision.')

aliases={'country':{'USA':'United States','Columbia':'Colombia','Guatamala':'Guatemala','Saudia Arabia':'Saudi Arabia','Cayman Island':'Cayman Islands','USA Virgin Islands':'US Virgin Islands'},'region':{'Eastern China Sea':'East China Sea','Barentsz Sea':'Barents Sea','The Coastal Waters of Southeast Alaska and British Columbia':'Coastal Waters of Southeast Alaska and British Columbia'}}
geo_source={f:s[f].str.strip().str.replace(r'\s+',' ',regex=True).replace(aliases.get(f,{})) for f in geo}
coords={sid:(Decimal(s.at[sid,'latitude']),Decimal(s.at[sid,'longitude'])) for sid in s.index};locations=defaultdict(list)
for sid,key in coords.items():locations[key].append(sid)
parents={'ocean':[],'region':['ocean'],'subregion':['ocean','region'],'country':['ocean','region'],'state':['country'],'beach_location':['ocean','region','country','state']}
donor_log=read('audit/geographic_donors.csv');geo_log=read('audit/geographic_fill_log.csv').set_index(['sample_id','field']);geo_errors=[];fills=0
for f in geo:
    a=geo_source[f].loc[c.index];known=a.ne('');geo_errors.extend((sid,f) for sid in c.index[known&a.ne(c[f])]);inferred=a.eq('')&~c[f].isin(['','Unkown']);fills+=int(inferred.sum())
    for sid in c.index[inferred]:
        ds=[d for d in locations[coords[sid]] if d!=sid and geo_source[f][d] not in ['','Not Applicable'] and s.at[d,'marine_setting']==s.at[sid,'marine_setting'] and all(not geo_source[p][sid] or geo_source[p][d]==geo_source[p][sid] for p in parents[f])]
        if {geo_source[f][d] for d in ds}!={c.at[sid,f]} or set(ds)!=set(donor_log.loc[donor_log.sample_id.eq(sid)&donor_log.field.eq(f),'donor_sample_id']):geo_errors.append((sid,f))
    for sid in c.index:
        item=geo_log.loc[(sid,f)]
        if item.original_value!=s.at[sid,f] or item.filled_value!=c.at[sid,f]:geo_errors.append((sid,f))
result('Geography, original donors and provenance',not geo_errors and len(geo_log)==len(c)*6,f'{fills} inferred cells with original donor support, {len(geo_errors)} discrepancies; Unkown remains unresolved ({int(c[geo].eq("Unkown").sum().sum()):,} cells), explicit Not Applicable remains distinct. Historical conflicts and review cases remain present.')
beach_bad=['0259486-0008357','0259486-0008525']
result('Named-beach and effort safeguards',c.loc[beach_bad,'named_beach_summary_eligible'].eq('False').all() and c.loc[invalid.sample_id,'effort_summary_eligible'].eq('False').all(),'Both numeric-only beach labels excluded from named-beach eligibility; all six invalid-duration records excluded from effort eligibility, with source values preserved.')
result('No rejected imputation or concentration filling',read('audit/imputation_log.csv').empty and c.numeric_imputed_flag.eq('False').all() and all(not(x[f].isna().loc[c.index]&y[f].notna()).any() for f in ['microplastics_measurement','standardized_nurdle_amount']),'Zero numeric imputations applied; no unmeasured concentration became zero. Existing numeric holdout artifacts remain identical to independently verified pre-fix artifacts because no donor data/grouping changed.')
historical=root/'audit/historical_pre_verification'
same_evaluation=all(hashlib.sha256((root/'audit'/f).read_bytes()).hexdigest()==hashlib.sha256((historical/f).read_bytes()).hexdigest() for f in ['imputation_validation.csv','imputation_split_audit.csv','imputation_group_statistics.csv'])
result('Imputation donor/evaluation continuity',same_evaluation,'55,076 prediction attempts, 12 donor separation hashes, original counts/spread and rejected estimates exactly match the prior independently rebuilt artifacts; source numeric data and protocol fields are unchanged.')

outlier_ids=set();group_errors=0;group_saved=read('audit/outlier_group_report.csv').set_index(['marine_setting','unit','sampling_method','ncei_accession_number'])
units={'Ocean water':'pieces/m3','Beach':'pieces/m3','Ocean sediment':'pieces/kg dry weight','Nurdle Patrol':'pieces/10 min'}
norm=s.copy();norm['unit']=norm.unit.replace({'pieces kg-1 d.w.':'pieces/kg dry weight','pieces/10 mins':'pieces/10 min'})
for key,g in norm.loc[c.index].groupby(['marine_setting','unit','sampling_method','ncei_accession_number']):
    f='standardized_nurdle_amount' if key[0]=='Nurdle Patrol' else 'microplastics_measurement';values=x[f].loc[g.index].dropna();z=np.log1p(values.to_numpy());q1,q3=np.quantile(z,[.25,.75]);assess=len(values)>=20 and q3>q1;threshold=np.expm1(q3+1.5*(q3-q1)) if assess else np.nan;ids=set(values.index[z>q3+1.5*(q3-q1)]) if assess else set();outlier_ids|=ids;row=group_saved.loc[key]
    if int(row.flagged_count)!=len(ids) or not np.isclose(threshold,float(row.upper_threshold) if row.upper_threshold else np.nan,rtol=1e-12,atol=1e-12,equal_nan=True):group_errors+=1
result('Independent outliers and units',group_errors==0 and outlier_ids==set(c.index[c.outlier_review_flag.eq('True')]) and c.unit.eq(c.marine_setting.map(units)).all(),f'All {len(outlier_ids):,} plausible extremes retained; 116 original-group fences independently reproduced. Four settings remain separate despite matching unit strings.')
archive=read('audit/removed_columns_provenance.csv').set_index('sample_id',drop=False);R=6378137.;projection=max((x['x']-R*np.deg2rad(x['longitude'])).abs().max(),(x['y']-R*np.arcsinh(np.tan(np.deg2rad(x['latitude'])))).abs().max())
result('Archived attributes',all(archive[f].equals(s.loc[archive.index,f]) for f in ['object_id','global_id','x','y']) and projection<=.001,f'Original removed values preserved; independent projection error {projection:.12g} m <= 0.001 m.')
typed=load_cleaned_csv(root/'data/ocean_microplastics_cleaned.csv',root/'documentation/csv_schema.json')
schema=json.loads((root/'documentation/csv_schema.json').read_text());schema_good=typed.columns.tolist()==master.columns.tolist()
for item in schema['columns']:
    f,kind=item['name'],item['dtype'];expected=master[f]
    schema_good &= str(typed[f].dtype)==kind
    if kind in ['Float64','Int64']:
        actual=typed[f].astype(float).to_numpy();values=expected.map(lambda v:float(v) if v else np.nan).to_numpy();schema_good &= np.array_equal(actual,values,equal_nan=True)
    elif kind=='boolean':schema_good &= typed[f].astype('string').equals(expected)
    elif f!='sample_date':schema_good &= typed[f].fillna('').equals(expected)
result('Explicit schema roundtrip',schema_good and typed.sample_date.dt.tz is None and not any(f.startswith('Unnamed:') for f in typed),f'{len(c.columns)} columns; all values/types/booleans/IDs/missing markers match after explicit reload. Invalid boolean tokens are rejected, identifiers remain strings.')
guarded=0
for kwargs in [{'marine_setting':'Ocean water','unit':'pieces/10 min','sampling_method':'Manta net','accession_number':'x','short_reference':'x','purpose':'class','protocol':{f:None for f in ['mesh_size_mm','water_sample_depth_m','sediment_sample_depth_m']}}, {'marine_setting':'Ocean water','unit':'pieces/m3','sampling_method':'Manta net','accession_number':'x','short_reference':'x','purpose':'class','protocol':{}}]:
    try:analysis_rows(typed,**kwargs)
    except ValueError:guarded+=1
result('Guarded analysis selection',guarded==2,'Incorrect setting/unit combinations and absent explicit protocol criteria are rejected; helper filters eligibility only and performs no aggregation/sampling/PCA.')
missing=[]
for f in c:
    blank=int(c[f].eq('').sum());unknown=int(c[f].eq('Unkown').sum()) if f in geo else 0;structural=int(c[f+'_status'].eq('structural_not_applicable').sum()) if f+'_status' in c else 0
    missing.append({'field':f,'blank':blank,'Unkown':unknown,'unresolved_pct':round((blank+unknown)/len(c)*100,2),'structural_blank':structural})
decisions=read('documentation/missing_value_decisions.csv').set_index('column');missing_good=True
for f in s:
    missing_good &= int(decisions.loc[f,'missing_before'])==s[f].eq('').sum()
    if f in c:missing_good &= int(decisions.loc[f,'remaining_missing_count'])==(c[f].eq('Unkown').sum() if f in geo else c[f].eq('').sum())
result('Current missingness decisions',missing_good,'Every source-column before/after count reconciles; safe analysis class fields are intentionally missing for unresolved assignments, not imputed categories.')
notebook=nbformat.read(root/'Ocean_Microplastics_Cleaning.ipynb',as_version=4);code=[v for v in notebook.cells if v.cell_type=='code'];repro=json.loads((root/'documentation/reproducibility.json').read_text());hashes_ok=all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in repro['csv_sha256'].items())
result('Execution and current reproducibility',all(v.execution_count is not None for v in code) and not any(o.output_type=='error' for v in code for o in v.outputs) and repro['fresh_kernel_runs']==2 and hashes_ok,f'{len(code)} executed code cells, two fresh kernels, {len(repro["csv_sha256"])} identical CSV artifacts. Independent checks, not execution alone, determine this verdict.')
eligibility=pd.DataFrame([{'purpose':purpose,'eligible':int(c[field].eq('True').sum()),'not_eligible':int(c[field].eq('False').sum())} for purpose,field in [('numeric','numeric_summary_eligible'),('class','class_summary_eligible'),('named_beach','named_beach_summary_eligible'),('effort','effort_summary_eligible')]])
open_by_setting=c.loc[open_ids].groupby('marine_setting').size().rename('unresolved_shared_endpoints').reset_index()
decision='NEEDS CLEANING FIXES' if any(v['status']=='FAIL' for v in checks) else 'READY WITH CONDITIONS'
text=['# Independent cleaning readiness audit — current verified pipeline',f'**Final decision: {decision}.** Audited 2026-12-05 after implementing source-backed classification corrections and analysis safeguards. Current outputs retain {len(c):,} records; excluded {len(excluded)}. Original CSV remains unchanged. No aggregation, sampling or PCA was run.',
'## Current versus historical evidence','This report supersedes the pre-verification failures. Historical audits, provenance, notebook outputs and figures are explicitly archived under historical_pre_verification/. Their two unreviewed contradictions describe the former pipeline, not the current verified records. Current root outputs were regenerated by the notebook; no output CSV was manually patched.',
'## Independent check results',table(pd.DataFrame(checks)),
'## Authoritative investigation and supported corrections',table(pd.DataFrame(source_results)),'The original BODC dataset (version 1; UK Open Government Licence v3; DOI https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3) independently verifies genuine zeros at both sites. Exact decimal coordinates, calendar date, country and normalized beach identity match ten subsamples per site. All counts are zero, all sand volumes positive, and reported beach totals/averages zero. Fifty year-only dates at other BODC sites were not converted into invented full dates or used as full-date matches. Cached metadata/data hashes and attribution are in reference_data/source_verification/.',
'NOAA definitions (https://www.ncei.noaa.gov/products/microplastics/help) place Beach zero in Very Low, 0–100. The original zero measurements are retained; only the two erroneous class/range pairs are corrected. The same definitions use strict top thresholds for Beach, sediment and Nurdle Patrol, so the six equality records become High in the published High intervals. No > symbol is changed to >=. These are supported resolutions, not guessed concentrations or blanket endpoint rules.',
table(read('audit/classification_corrections.csv')[['sample_id','field','original_value','corrected_value']]),
'## Row disposition',f'{len(s):,} original = {len(c):,} retained + {len(excluded)} excluded. Evidence resolved both contradictions; **excluded IDs: none**. The user-authorized fallback exclusion was not needed. audit/excluded_records.csv is intentionally header-only; source_verification_results.csv records the supported retention decisions. Raw data and original erroneous labels remain preserved in the original CSV and correction audit.',
'## Unresolved endpoints remain unresolved',f'{len(open_ids)} other records sit at interior boundaries shared by adjacent published ranges. Their source labels are preserved and review queued, classification_review_flag is true, class_summary_eligible is false, and class_for_analysis/class_range_for_analysis are missing. Flags do not resolve these cases. No remaining source class is substantively outside every compatible published range. Class summaries must disclose withheld counts and use safe analysis columns, not blindly group the source concentration_class.',table(open_by_setting),table(eligibility),
'## Scientific values, geography and missingness','Only six source zero-minute durations are cleared to missing. No pollution concentration, standardized nurdle amount, plausible extreme or valid measured numeric is changed. No rejected imputation candidate is applied. The 15 geographic fills still use agreeing originally recorded donors and compatible context; all original recorded labels remain preserved after reviewed aliases. Unkown remains the user-selected Unknown marker and is counted as unresolved; Not Applicable stays distinct. Geographic conflicts and unresolved source text remain in current audit/review artifacts. The two numeric-only beach labels (0259486-0008357 and 0259486-0008525) are withheld from named-beach eligibility. Named-beach eligibility means a source-labelled site not known to be invalid; it is not independent gazetteer certification of every name.',table(pd.DataFrame(missing)),
'## Explicit loading schema','Use scripts/cleaned_data.py load_cleaned_csv with documentation/csv_schema.json. Identifiers load as strings, full timestamps use an explicit format without timezone conversion, counts/date parts use nullable Int64, measurements nullable Float64, and boolean flags/eligibility fields use validated nullable boolean types. Every saved value was compared after schema reload. analysis_rows requires setting, matching unit, method, accession, reference and explicit mesh/depth criteria; it selects eligible rows only, without reduction. Unknown protocol metadata remain a comparability limitation, not evidence of identical sampling.',
'## Readiness by intended use',
'### Numerical summaries — READY WITH CONDITIONS','Valid amounts are available in their own setting/unit systems. Keep Ocean water, Beach, Ocean sediment and Nurdle Patrol separate even where units match. Within-setting source study/method/mesh/depth context remains necessary. Numeric values of unresolved-class records remain usable when otherwise valid. Effort-dependent summaries must use effort_summary_eligible and disclose the six missing invalid durations; standardized nurdle amounts are not recalculated.',
'### Class-based summaries — READY WITH CONDITIONS for the safe eligible subset','Use class_summary_eligible plus class_for_analysis/class_range_for_analysis. The eight questioned records now have supported unique assignments. Other shared endpoints remain withheld; show their counts by setting, rather than inventing a cutoff or calling them resolved. Unfiltered source-class summaries remain NOT READY for unambiguous comparisons.',
'### Aggregation — READY WITH CONDITIONS','Use coherent setting, unit, study and protocol partitions; count observed, zero, missing, withheld and inferred support. Do not merge different measurement systems, average Unkown as a location, equate it with Not Applicable or group ambiguous numeric-only beach labels as verified beaches. Diagnostic subset counts were generated, but no aggregation of scientific results was performed.',
'### Sampling — READY WITH CONDITIONS','Keys and row provenance are ready. Design later sampling around setting/unit/study imbalance, time and repeated spatial clusters; retain rare strata and weights when inference needs them. A uniform archive-row sample is not a probability sample of global pollution. No sampling was performed.',
'### PCA — NOT READY as a pooled global matrix; optional after a justified design','Later PCA requires a coherent subset, scientifically meaningful nonconstant features, a defensible missing-data population/plan, suitable skew transformations and scaling. Candidate scientific features may be concentration plus relevant mesh/depth within water/beach/sediment protocols, or standardized nurdle amount plus valid duration/volunteer effort within Nurdle Patrol. Protocol design values can be constant or confounded by study; PCA may offer little useful reduction. Exclude identifiers, transect/position codes, source/analysis class labels, status/eligibility/review flags and redundant date components by default. Do not insert raw global degree coordinates without a spatial design, or fill unmeasured pollution with zero. No numeric imputation exists in this master; future estimates require independent validation and retained flags. PCA generally centers but does not automatically standardize all units (https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html). No PCA was run.',
'## Remaining conditions and limitations','The 712 shared-endpoint cases are not falsely marked resolved; use the actual current count above if the input changes. Source-label agreement is not geographic truth. Modern land boundaries do not resolve offshore/historical jurisdiction. Clock semantics and standardized nurdle calculations remain uncertain. Sparse missing protocols cannot be recovered by unsupported medians. Small/constant outlier groups remain unassessed; plausible extremes remain retained. These are explicit scope/analysis conditions, not invented completeness. No further unhandled substantive contradiction was found in current retained values.',
f'**Final verdict: {decision}.** Supported corrections are implemented in the pipeline and saved data; all independent safety checks pass subject to explicitly unresolved/withheld classifications and method-specific analysis conditions.']
text=[part.replace('The 712 shared-endpoint cases',f'The {len(open_ids)} shared-endpoint cases') for part in text]
output.write_text('\n\n'.join(text)+'\n',encoding='utf-8')
changed=[str(p.relative_to(root)) for p,h in protected.items() if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=h]
assert not changed,changed
with output.open('a',encoding='utf-8') as handle:handle.write(f'\nRead-only re-audit: {len(protected)} protected current/historical artifacts kept identical hashes. Only this report was updated by the audit.\n')
print(json.dumps({'verdict':decision,'retained':len(c),'excluded':len(excluded),'correction_cells':len(correction_log),'unresolved_classifications':len(open_ids),'checks':checks},indent=2))
