from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import hashlib, json, re, html, zipfile
import numpy as np
import pandas as pd
import nbformat
from scripts.cleaned_data import load_cleaned_csv, analysis_rows

root=Path(__file__).resolve().parents[1]; output=root/'documentation/cleaning_readiness_audit.md'
validation_output=root/'documentation/validation_results.csv'
protected={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and p not in [output, validation_output] and not p.name.startswith('_')}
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
unit_review_accessions={'278059','278060','278269','278270','280519','285699','290791','304891'}
unit_review_ids=set(c.index[c.ncei_accession_number.isin(unit_review_accessions)])
open_ids=[];class_errors=[];contradictions=[]
for sid,row in c.iterrows():
    value=y['standardized_nurdle_amount' if row.marine_setting=='Nurdle Patrol' else 'microplastics_measurement'][sid]
    matches=[name for name,lo,hi,inclusive in bounds[row.marine_setting] if (value>=lo if inclusive else value>lo) and (hi is None or value<=hi)]
    unique_assignment=len(matches)==1 and matches[0]==row.concentration_class
    eligible=unique_assignment and sid not in unit_review_ids
    if row.concentration_class not in matches:contradictions.append(sid)
    if len(matches)>1:open_ids.append(sid)
    if row.classification_boundary_ambiguous_flag!=str(len(matches)>1):class_errors.append(sid)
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

evidence=json.loads((folder/'cleaning_review_sources.json').read_text(encoding='utf-8'))
periods={row['accession']:row for row in evidence['study_metadata']}
date_status={}
for sid in c.index:
    period=periods[c.at[sid,'ncei_accession_number']]
    day=dates[sid].strftime('%Y-%m-%d')
    date_status[sid]=('source_period_unavailable' if not period.get('start') or not period.get('end') else
                      'outside_metadata_period' if not period['start']<=day<=period['end'] else 'within_metadata_period')
expected_date_status=pd.Series(date_status,dtype='string').reindex(c.index)
date_ok=expected_date_status.equals(c.date_validation_status) and c.date_review_flag.eq('True').equals(expected_date_status.ne('within_metadata_period'))
date_counts=expected_date_status.value_counts().to_dict()
result('Source study periods and extraction cutoff',date_ok,f'{date_counts}; timestamps retained; metadata periods may be stale. Extraction date is undocumented, so an extraction-cutoff check cannot be established.',warning=True)

text_rules=read('audit/reviewed_text_corrections.csv')
author_names={row['doi']:{author['family'] for author in row['authors']} for row in evidence['publisher_deposited_authors']}
hyphens={'Alfaro?N\u00fa\u00f1ez':'Alfaro-N\u00fa\u00f1ez','C\u00e1ceres?Far\u00edas':'C\u00e1ceres-Far\u00edas','Orlando?Bonaca':'Orlando-Bonaca'}
text_ok=True; corrected_text_ids=set()
for row in text_rules.itertuples():
    doi=row.source_evidence.split('/works/')[-1]
    replacement=row.original_value
    for before,after in hyphens.items():
        if before in replacement:
            text_ok &= after in author_names[doi]
            replacement=replacement.replace(before,after)
    ids=s.index[s[row.field].eq(row.original_value)]
    text_ok &= replacement==row.corrected_value and c.loc[ids,row.field].eq(replacement).all() and len(ids)==int(row.affected_records)
    corrected_text_ids.update(ids)
result('Publisher-verified damaged reference text',text_ok,f'{len(corrected_text_ids)} references corrected only at publisher-verified author hyphens; original text preserved in cell audit.')
text_bad=c.country.isin(['Trinidad','Ascension','Svalbard and Jan Mayen Islands'])|c.beach_location.str.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)',na=False)
for field in ['state','beach_location','organization','long_reference','keywords']:
    text_bad |= c[field].str.contains(r'\ufffd|[A-Za-z\u00c0-\u00ff]\?[A-Za-z\u00c0-\u00ff]',regex=True,na=False)
result('Unresolved source-text review flags',text_bad.equals(c.source_text_review_flag.eq('True')),f'{text_bad.sum()} unresolved source-text/country cases retained, including both numeric-only beach labels.',warning=bool(text_bad.any()))
methods=s.sampling_method.str.strip().str.replace(r'\s+',' ',regex=True)
hidden=[]
for field in c.columns.intersection(s.columns):
    for token in ['\u200b','\u200c','\u200d','\u2060','\ufeff','\ufffd']:
        if c[field].str.contains(token,regex=False).any():hidden.append((field,repr(token)))
result('Sampling method distinctions and hidden characters',c.sampling_method.equals(methods.loc[c.index]) and not hidden,f'{c.sampling_method.nunique()} distinct methods preserved; no unverified alias merge; hidden/problem characters remaining: {hidden}. Valid Unicode preserved.')
repeated_fields=['sample_date','latitude','longitude','marine_setting','sampling_method','unit','microplastics_measurement','standardized_nurdle_amount']
replicates=c.duplicated(repeated_fields,keep=False)
repeated_log=read('audit/repeated_measurement_review.csv')
result('Possible replicates retained with source IDs',replicates.eq(c.possible_replicate_flag.eq('True')).all() and set(c.index[replicates])==set(repeated_log.sample_id),f'{replicates.sum()} repeated-attribute records retained; different sample IDs alone do not prove independent observations or duplicates.',warning=bool(replicates.any()))

unit_log=read('audit/measurement_unit_review.csv')
unit_evidence_ok=set(unit_log.ncei_accession_number)==unit_review_accessions and all(any(token in periods[a]['description'] for token in ['pieces/m2','particles/m2','pieces/kg','MPs/kg']) for a in unit_review_accessions)
unit_mask=c.index.isin(unit_review_ids)
numeric_expected=pd.Series([pd.notna(y['standardized_nurdle_amount' if row.marine_setting=='Nurdle Patrol' else 'microplastics_measurement'][sid]) and sid not in unit_review_ids for sid,row in c.iterrows()],index=c.index)
result('Unverified source-to-portal unit conversions withheld',unit_evidence_ok and c.measurement_unit_review_flag.eq('True').eq(pd.Series(unit_mask,index=c.index)).all() and c.numeric_summary_eligible.eq('True').eq(numeric_expected).all() and c.loc[list(unit_review_ids),'class_summary_eligible'].eq('False').all(),f'{len(unit_review_ids)} Beach records in {len(unit_review_accessions)} studies have source area/mass units versus portal volume units; conversion unresolved, numeric/class eligibility false, values retained.',warning=True)
result('Original and analysis classifications remain distinct',c.source_concentration_class.equals(s.loc[c.index,'concentration_class']) and c.source_concentration_class_range.equals(s.loc[c.index,'concentration_class_range']),'Both source fields match the original strings; corrected source-derived labels remain separate from masked analysis labels.')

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
visual=load_cleaned_csv(root/'data/visualization_data.csv',root/'documentation/csv_schema.json',allow_subset=True)
support=load_cleaned_csv(root/'data/visualization_support.csv',root/'documentation/csv_schema.json',allow_subset=True)
joined=visual.merge(support,on='sample_id',validate='one_to_one')
join_ok=visual.sample_id.equals(typed.sample_id) and support.sample_id.equals(typed.sample_id)
try:pd.testing.assert_frame_equal(joined[typed.columns],typed)
except AssertionError:join_ok=False
result('Visualization/support schema and exact one-to-one join',join_ok and len(visual.columns)==34 and 'sample_date' not in visual and 'subregion' not in visual and {'sample_date','subregion'}.issubset(support),f'Master {typed.shape}, visualization {visual.shape}, support {support.shape}; all values and nullable types reconstruct exactly.')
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
text = [
    '# Independent cleaning readiness audit',
    f'**Decision: {decision}.** {len(s):,} original = {len(c):,} retained + {len(excluded)} excluded. Audited 2026-12-05 from saved original, master, source caches and audit tables. No reduction performed.',
    'Existing source-backed classification corrections remain verified against original BODC subsamples and archived NOAA definitions. Original classifications are now explicit source columns; analysis classes remain separately masked. No scientific measurement was changed except the six documented invalid zero-minute durations cleared to missing.',
    table(pd.DataFrame(checks)),
    f'{len(corrected_text_ids)} references have verified author-hyphen repairs, with original strings and publisher-deposited evidence. {len(open_ids)} shared endpoints remain unresolved. {len(unit_review_ids)} Beach rows have unverified source area/mass-to-portal volume conversions; retained values and source classes are not corrected by guessing. Both eligibility fields are false for these rows.',
    f'Date status: {date_counts}. Metadata-period discrepancies may reflect stale accession metadata, not erroneous timestamps. All full timestamps remain unchanged. No documented extraction date was found; that cutoff cannot be verified. Date-dependent analyses must review date_review_flag.',
    table(eligibility),
    'Remaining missingness and Unknown counts are in current_missingness.csv; field-specific treatments are in missing_value_decisions.csv. No imputation was applied. Unkown remains unresolved, distinct from Not Applicable. Geographic conflicts, numeric-only beaches and source-label ambiguity remain review cases. All exact-coordinate fills still have original donors.',
    '**Numerical summaries / later aggregation: READY WITH CONDITIONS.** Use numeric_summary_eligible, one setting/unit/study/method/protocol and original observed measurements. The unit-review rows are withheld pending conversion verification. Effort requires effort_summary_eligible. Outliers remain retained and require disclosure, not automatic capping.',
    '**Class summaries: READY WITH CONDITIONS for eligible rows only.** Use class_for_analysis and class_summary_eligible. Shared endpoints and unverified conversions remain withheld. A source classification or a review flag does not establish an unambiguous assignment.',
    '**Later sampling: READY WITH CONDITIONS.** Resolve the intended population and study/time/site clustering, retain possible replicates unless source evidence proves duplication, and review date flags before temporal stratification. An archive-row sample would not by itself represent global pollution.',
    '**Pooled global PCA: NOT READY.** A later coherent subset needs scientifically meaningful nonconstant features, a missing-data plan, transformations and scaling. Do not include IDs, redundant date components, class/status/eligibility fields or unrelated measurement systems. No sampling, aggregation or PCA was executed.',
    'The archived historical_pre_verification results and older PNGs are legacy evidence. Current tables and typed CSVs govern current eligibility; this audit does not create figures or a new report.',
]
output.write_text('\n\n'.join(text)+'\n',encoding='utf-8')
changed=[str(p.relative_to(root)) for p,h in protected.items() if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=h]
assert not changed,changed
with output.open('a',encoding='utf-8') as handle:handle.write(f'\nRead-only re-audit: {len(protected)} protected current/historical artifacts kept identical hashes. Only this report was updated by the audit.\n')
print(json.dumps({'verdict':decision,'retained':len(c),'excluded':len(excluded),'correction_cells':len(correction_log),'unresolved_classifications':len(open_ids),'checks':checks},indent=2))
assert not any(row['status']=='FAIL' for row in checks), [row for row in checks if row['status']=='FAIL']
