"""Build the technical cleaning report from saved evidence, without cleaning data."""
from pathlib import Path
from collections import Counter
import os, sys, json, re, hashlib, textwrap, html, math, ast

# report-only packages are isolated from the project's Python dependencies
package_folder = Path(os.environ['TEMP']) / 'microplastics_report_packages'
sys.path.insert(0, str(package_folder))
import pandas as pd
import numpy as np
import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPORTS = ROOT / 'reports'
ASSETS = REPORTS / 'assets'
ASSETS.mkdir(parents=True, exist_ok=True)
read = lambda name: pd.read_csv(ROOT / name, dtype='string', keep_default_na=False)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
protected = {str(p.relative_to(ROOT)): digest(p) for folder in ['data', 'audit', 'documentation', 'reference_data', 'evidence', 'scripts'] for p in (ROOT / folder).rglob('*') if p.is_file()}
protected.update({name: digest(ROOT / name) for name in ['Ocean_Microplastics_Cleaning.ipynb', 'Ocean_Microplastics_Cleaning_Simple.ipynb', 'README.md', 'requirements.txt']})
raw = read('data/original_data.csv')
master = read('data/ocean_microplastics_cleaned.csv').set_index('sample_id', drop=False)
visual = read('data/visualization_data.csv')
support = read('data/visualization_support.csv')
notebook = nbformat.read(ROOT / 'Ocean_Microplastics_Cleaning_Simple.ipynb', 4)
main_notebook = nbformat.read(ROOT / 'Ocean_Microplastics_Cleaning.ipynb', 4)
header = read('documentation/header_mapping.csv')
renames = {name: re.sub('[^a-z0-9]+', '_', name.lower()).strip('_') for name in raw}
special = {'unique_id': 'sample_id', 'latitude_degree': 'latitude', 'longitude_degree': 'longitude', 'objectid': 'object_id', 'globalid': 'global_id'}
renames = {name: special.get(new, new) for name, new in renames.items()}
source = raw.rename(columns=renames).set_index('sample_id', drop=False)
geo = ['ocean', 'region', 'subregion', 'country', 'state', 'beach_location']
num = ['latitude', 'longitude', 'ocean_bottom_depth_m', 'water_sample_depth_m', 'sediment_sample_depth_m', 'mesh_size_mm', 'transect_number', 'sampling_point_on_beach', 'volunteers_number', 'collecting_time_min', 'standardized_nurdle_amount', 'microplastics_measurement']
flag_count = lambda field: int(master[field].eq('True').sum())
cell = lambda number: notebook.cells[number - 1].source

# Reuse the independent auditor's read-only calculations, stopping before report writing.
auditor = ROOT / 'scripts/audit_readiness.py'
audit_code = auditor.read_text(encoding='utf-8').split('text = [', 1)[0]
assert 'output.write_text' not in audit_code and '.to_csv(' not in audit_code
context = {'__file__': str(auditor), '__name__': 'report_read_only_checks'}
exec(compile(audit_code, str(auditor), 'exec'), context)
checks = context['checks']
assert not any(item['status'] == 'FAIL' for item in checks), checks
assert [c.source for c in notebook.cells] == [c.source for c in main_notebook.cells]
checks.append({'check': 'Main/simple implementation equality', 'status': 'PASS', 'evidence': 'Every saved cell source is identical; saved code execution counts and errors checked separately.'})
(ASSETS / 'read_only_checks.json').write_text(json.dumps(checks, indent=2), encoding='utf-8')

invalid = read('audit/invalid_value_corrections.csv')
corrections = read('audit/classification_corrections.csv')
repairs = read('audit/reviewed_text_corrections.csv')
fills_log = read('audit/geographic_fill_log.csv')
fills = fills_log.loc[fills_log.status.eq('exact_coordinate_fill')]
donors = read('audit/geographic_donors.csv')
categories = read('audit/category_changes.csv')
impute = read('documentation/imputation_evaluation.csv')
impute_targets = read('documentation/imputation_target_coverage.csv')
outlier_groups = read('audit/outlier_group_report.csv')
periods = read('documentation/source_study_periods.csv').set_index('ncei_accession_number')
dictionary = read('documentation/data_dictionary.csv')
schema = json.loads((ROOT / 'documentation/csv_schema.json').read_text())
saved_checks = read('documentation/validation_results.csv')
repro = json.loads((ROOT / 'documentation/reproducibility.json').read_text())

facts = {
    'dimensions': {name: list(frame.shape) for name, frame in [('raw', raw), ('master', master), ('visualization', visual), ('support', support)]},
    'flags': {name: flag_count(name) for name in master if name.endswith('_flag') or name.endswith('_eligible')},
    'date_status': master.date_validation_status.value_counts().to_dict(),
    'unknown_geography_cells': int(master[geo].eq('Unkown').sum().sum()),
    'unknown_geography_rows': int(master[geo].eq('Unkown').any(axis=1).sum()),
    'class_boundary_and_unit_overlap': int((master.classification_boundary_ambiguous_flag.eq('True') & master.measurement_unit_review_flag.eq('True')).sum()),
    'all_flagged_rows_union': int(master[[c for c in master if c.endswith('_review_flag') or c == 'possible_replicate_flag']].eq('True').any(axis=1).sum()),
    'source_missing_cells': int(raw.eq('').sum().sum()),
    'source_exact_duplicate_rows': int(raw.duplicated().sum()),
    'source_duplicate_sample_ids': int(raw['Unique ID'].duplicated().sum()),
    'source_empty_columns': raw.columns[raw.eq('').all()].tolist(),
    'source_constant_columns': raw.columns[raw.nunique(dropna=False).le(1)].tolist(),
    'retained_rows': len(master), 'excluded_rows': len(read('audit/excluded_records.csv')),
    'text_references_repaired': int(repairs.affected_records.astype(int).sum()),
    'geographic_fill_cells': len(fills), 'geographic_fill_rows': fills.sample_id.nunique(),
    'geographic_donor_links': len(donors), 'methods': master.sampling_method.nunique(),
    'source_cells_audited_as_changed': len(read('audit/cell_change_audit.csv')),
    'outlier_groups': len(outlier_groups), 'outlier_group_status': outlier_groups.status.value_counts().to_dict(),
    'saved_summary_checks': len(saved_checks), 'fresh_report_checks': len(checks),
    'report_check_status': dict(Counter(item['status'] for item in checks)),
    'raw_sha256': digest(ROOT / 'data/original_data.csv'),
}
(ASSETS / 'computed_facts.json').write_text(json.dumps(facts, indent=2), encoding='utf-8')
print(json.dumps(facts, indent=2), flush=True)

# A single structured source drives both the editable Markdown and the PDF.
nodes = []
evidence_index = []
operations = []
def heading(title, level=1, new_page=None):
    if new_page is None: new_page = level == 1
    nodes.append({'kind': 'heading', 'title': title, 'level': level, 'new_page': new_page})
def paragraph(text): nodes.append({'kind': 'paragraph', 'text': text})
def table(title, frame, source_paths):
    frame = frame.copy().fillna('missing')
    nodes.append({'kind': 'table', 'title': title, 'columns': list(frame.columns), 'rows': frame.astype(str).values.tolist(), 'sources': source_paths})
def rows_table(title, columns, rows, paths): table(title, pd.DataFrame(rows, columns=columns), paths)
def excerpt(number, start, end=None):
    source_code = cell(number)
    first = source_code.index(start)
    last = source_code.index(end, first) if end else len(source_code)
    text = source_code[first:last].strip()
    assert text in source_code
    first_line = source_code[:first].count('\n') + 1
    return {'text': text, 'cell': number, 'lines': [first_line, first_line + len(text.splitlines()) - 1], 'execution': notebook.cells[number - 1].execution_count}
def operation(title, extent, example, code, explanation, rationale, limitation, paths, count_method, extra_code=None):
    number = len(operations) + 1
    heading(f'3.{number} {title}', 2)
    paragraph(extent)
    table('Before and after: ' + title.lower(), example, paths)
    nodes.append({'kind': 'evidence', 'title': title, 'code': code, 'example': example.astype(str).to_dict('records'), 'columns': list(example.columns), 'paths': paths, 'number': number})
    paragraph('Implementation. ' + explanation)
    nodes.append({'kind': 'code', **code})
    if extra_code:
        nodes.append({'kind': 'code', **extra_code})
    paragraph('Decision and alternatives. ' + rationale)
    paragraph('Count calculation. ' + count_method)
    paragraph('Remaining limitations. ' + limitation)
    nodes.append({'kind': 'references', 'text': '; '.join(paths) + f'; Ocean_Microplastics_Cleaning_Simple.ipynb, cell {code["cell"]}, lines {code["lines"][0]}-{code["lines"][1]}, saved execution {code["execution"]}.'})
    operations.append({'section': f'3.{number}', 'operation': title, 'sources': paths, 'cell': code['cell'], 'lines': code['lines']})

heading('1. Project overview')
paragraph('This report documents implemented cleaning and the existing visualization-column selection. It uses the complete current raw CSV, typed cleaned exports, both saved executed notebooks, reviewed decisions and cached source evidence. Report preparation performs read-only verification only: it does not rerun the cleaning notebooks, insert estimates, revise decisions, or perform data reduction. The preparation date is 5 December 2026.')
paragraph('The records describe marine microplastic observations from NOAA NCEI accession datasets and their cited studies, including volunteer Nurdle Patrol observations. These are heterogeneous archive records, not a designed unbiased global pollution sample. The canonical input is data/original_data.csv; source accession links, references and DOI metadata remain in the master.')
rows_table('Files and roles', ['Output', 'Rows', 'Columns', 'Purpose'], [
    ['Original CSV', len(raw), len(raw.columns), 'Read-only source values and export metadata'],
    ['Cleaned master', len(master), len(master.columns), 'Complete retained records, statuses, source and safe analysis fields'],
    ['Visualization data', len(visual), len(visual.columns), 'Agreed selected columns, not an aggregated or sampled dataset'],
    ['Visualization support', len(support), len(support.columns), 'Omitted fields joined one-to-one by sample_id'],
], ['data/original_data.csv', 'data/ocean_microplastics_cleaned.csv', 'data/visualization_data.csv', 'data/visualization_support.csv'])
system_rows = []
for setting, group in master.groupby('marine_setting', sort=True):
    measure = 'standardized_nurdle_amount' if setting == 'Nurdle Patrol' else 'microplastics_measurement'
    system_rows.append([setting, len(group), group.unit.iloc[0], measure, int(group.numeric_summary_eligible.eq('True').sum())])
rows_table('Distinct measurement systems', ['Setting', 'Rows', 'Export unit', 'Measurement field', 'Numeric eligible'], system_rows, ['data/ocean_microplastics_cleaned.csv'])
paragraph('Retaining a row preserves the observation and its provenance; it does not make every field suitable for every analysis. A record can retain a valid number while its classification is unresolved, or retain a source-reported number while its unit conversion remains unverified. Eligibility flags are specific to numeric, class, named-beach or effort summaries. Even eligible water and Beach values cannot be pooled merely because the export uses the same unit label.')

heading('2. Initial data-quality assessment')
paragraph(f'The original file has {len(raw):,} rows, {len(raw.columns)} columns and {facts["source_missing_cells"]:,} empty cells ({raw.eq("").to_numpy().mean()*100:.2f}% of source cells). Every column is populated somewhere; none is constant. Empty source cells are initially literal empty strings. Structural meaning is assigned later using the actual setting/method rules, not inferred from missingness alone.')
missing_rows = []
for field in ['ocean', 'region', 'subregion', 'country', 'state', 'beach_location'] + [name for name in num if name not in ['latitude', 'longitude']]:
    status = master[field + '_status'] if field + '_status' in master else pd.Series('', index=master.index)
    missing_rows.append([field, int(source[field].eq('').sum()), f'{source[field].eq("").mean()*100:.2f}', int(master[field].eq('').sum()), int(status.eq('structural_not_applicable').sum()), int(master[field].eq('Unkown').sum()) if field in geo else '-'])
rows_table('Selected field missingness; blank and unknown-marker counts are distinct', ['Field', 'Raw blanks', 'Raw %', 'Master blanks', 'Structural blanks', 'Unkown cells'], missing_rows, ['data/original_data.csv', 'data/ocean_microplastics_cleaned.csv', 'documentation/missing_value_decisions.csv'])
paragraph('The complementary pollution fields are intentionally sparse: Nurdle Patrol uses standardized_nurdle_amount; other settings use microplastics_measurement. Their blanks are not zero pollution. Collection duration outside Nurdle Patrol is retained as unknown when unreported; the implemented status rules do not universally declare it structurally inapplicable.')

heading('2.1 Confirmed errors, warnings and overlapping flags', 2)
flag_rows = [[field, flag_count(field), 'Review only; retained values' if field not in ['invalid_value_flag','classification_corrected_flag'] else 'Documented correction'] for field in ['invalid_value_flag','classification_corrected_flag','classification_boundary_ambiguous_flag','measurement_unit_review_flag','classification_review_flag','source_text_review_flag','date_review_flag','possible_replicate_flag','outlier_review_flag','numerical_source_review_flag','depth_review_flag']]
rows_table('Current issue flags count rows independently; do not sum this table', ['Flag', 'Rows', 'Interpretation'], flag_rows, ['data/ocean_microplastics_cleaned.csv'])
paragraph(f'The class boundary and unit-review sets overlap in {facts["class_boundary_and_unit_overlap"]} rows, so their union is {flag_count("classification_review_flag"):,}. Other flags overlap: the union of all columns ending _review_flag plus possible_replicate_flag is {facts["all_flagged_rows_union"]:,} distinct records. This union excludes broad geography_unknown_flag and correction flags. Issue counts are not a count of independent erroneous observations.')
paragraph(f'Confirmed numeric corrections are restricted to {len(invalid)} zero durations. The {flag_count("outlier_review_flag"):,} statistical outliers are retained, not confirmed errors. The {flag_count("date_review_flag")} date warnings do not establish incorrect dates. The {flag_count("source_text_review_flag")} source-text warnings include numeric-only beach labels and ambiguous country scope; verified author repairs are no longer counted as unresolved damaged text. Source and current sample IDs are complete and unique; {int(source.sample_id.str.startswith("0").sum()):,} source sample IDs start with zero.')
paragraph('The numerical_source_review_flag combines conservative protocol-review screens: mesh below 0.01 mm, duration at least 240 minutes, at least 50 volunteers, suspicious water/bottom-depth relationships, and the unit-review set. Tiny meshes can represent filtration pores; long durations and large teams are not automatically invalid. The current depth relationship screen flags zero records. These thresholds identify review candidates, not correction rules.')

# Each operation has real saved examples, an actual implementation excerpt and explicit limitations.
heading('3. Detailed before-and-after transformations')
paragraph('The following 18 operations separate actual corrections, formatting, inference, retained review cases and purpose-specific exclusions. All tables compare current saved raw/master or documented output representations; examples of no numerical change are explicitly labelled retained. Notebook cell positions refer to the current simple notebook, not an old conversation or historical cell numbering.')
changed_headers = [(old, new) for old, new in renames.items() if old != new]
example = pd.DataFrame([['Unique ID', 'sample_id'], ['Latitude (degree)', 'latitude'], ['Standardized Nurdle  Amount', 'standardized_nurdle_amount'], ['GlobalID', 'global_id (then archived)']], columns=['Before: raw heading', 'After: standardized field'])
operation('Column-name standardization', f'{len(changed_headers)} of {len(renames)} source headings are renamed to snake_case. x and y keep their existing short names before archival. This changes the schema, not scientific observations.', example,
    excerpt(7, 'column_names =', 'source ='),
    'The regular expression replaces punctuation/spacing with underscores. An explicit override gives Unique ID the meaningful name sample_id and handles degree headings and GIS IDs.',
    'Readable stable names avoid fragile code using punctuation. A generic conversion alone would produce unique_id rather than the reviewed record-key name.',
    'Name standardization does not validate a field\'s scientific meaning. Four export fields are archived later, and new derived/status fields are documented separately.',
    ['documentation/header_mapping.csv', 'data/original_data.csv'], 'Count original != standardized name for all 36 source headings; examples are original headings, not invented sample-level edits.')

white_example = []
for sid in ['0259486-0009367', '0259486-0009370']:
    white_example.append([sid, repr(source.at[sid, 'beach_location']), repr(master.at[sid, 'beach_location'])])
missing_token_counts = source.apply(lambda s: s.str.strip().str.casefold().isin(['na','n/a','null','nan','none','unknown','not recorded','unkown'])).sum()
hidden = read('audit/hidden_text_review.csv')
operation('Whitespace, hidden characters and missing tokens', f'The hidden-character evidence records two beach labels with nonbreaking spaces, both removed by existing normalization. Source beach labels also contain {int(source.beach_location.str.contains(chr(10),regex=False).sum())} line-feed records and {int(source.beach_location.str.contains(chr(9),regex=False).sum())} tab records. Nonblank explicit missing tokens found in the source: {int(missing_token_counts.sum())}.',
    pd.DataFrame(white_example, columns=['sample_id', 'Before: raw repr', 'After: master repr']),
    excerpt(7, 'missing_tokens =', 'aliases ='),
    'Identifier columns are skipped. Other text gets consistent line endings and trimmed edges; category whitespace collapses and recognized tokens become missing. The displayed \\xa0 is Python\'s representation of a source nonbreaking space.',
    'Field-specific normalization avoids rewriting valid Unicode, IDs or scientific prose. Not Applicable is not in the missing-token dictionary and remains distinct. No unknown damaged character is guessed.',
    'This is formatting, not recovery. The token-handling branch is implemented even where current data contain no nonblank matching tokens. Remaining hidden-character counts are checked against saved evidence.',
    ['data/original_data.csv', 'data/ocean_microplastics_cleaned.csv', 'audit/hidden_text_review.csv', 'audit/cell_change_audit.csv'], 'Use literal character membership on every raw beach label; token count excludes original blanks. Compare same IDs in master.')

alias_pairs = [('country','USA'),('country','Columbia'),('country','Guatamala'),('country','Saudia Arabia'),('country','Cayman Island'),('region','Eastern China Sea'),('region','Barentsz Sea'),('unit','pieces kg-1 d.w.'),('unit','pieces/10 mins')]
alias_examples = []
for field, old in alias_pairs:
    ids = source.index[source[field].str.strip().eq(old)]
    if len(ids): alias_examples.append([ids[0], field, source.at[ids[0], field], master.at[ids[0], field], len(ids)])
alias_tree=ast.parse(cell(7))
alias_dict=next(ast.literal_eval(node.value) for node in alias_tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='aliases' for t in node.targets))
alias_total=sum(int(source[field].str.strip().str.replace(r'\s+',' ',regex=True).isin(mapping).sum()) for field,mapping in alias_dict.items())
operation('Reviewed category aliases and unit-label standardization', f'The explicit reviewed dictionaries affect {alias_total:,} category/unit cells. These counts exclude missing-marker assignment and unrelated whitespace edits. The table shows selected observed aliases from the complete mappings. All {facts["methods"]} sampling-method labels remain distinct; the method-correction dictionary is empty.',
    pd.DataFrame(alias_examples,columns=['Example ID','Field','Before','After','Rows']), excerpt(7, 'aliases =', 'text_corrections ='),
    'Explicit dictionaries standardize only reviewed country, region and unit variants. Sampling labels are passed through an explicit empty mapping. No numeric factor is applied by a label replacement.',
    'Known spelling variants and existing vocabulary counterparts are consolidated. Different nets, grabs, pumps, metal tools and mesh protocols are not merged merely because they sound similar. Physical unit conversions are a separate unresolved issue.',
    'Trinidad, Ascension and Svalbard and Jan Mayen Islands are retained for scope review. A standardized unit string is not proof that the underlying study conversion is verified.',
    ['audit/category_changes.csv','audit/sampling_method_review.csv','data/original_data.csv','data/ocean_microplastics_cleaned.csv'], 'Select each original label after edge trimming, count matching source rows, and inspect its corresponding saved master label. Full raw strings remain in the cell audit.')

sid = master.index[0]
typed_counts = Counter(item['dtype'] for item in schema['columns'])
operation('Identifier strings and numeric type conversion', f'The loader declares {dict(typed_counts)} across the current master. The implementation converts 12 coordinate/measurement/count fields to nullable numeric values, later making three count fields Int64. Identifiers remain strings, with no artificial zero-padding. All {len(master):,} sample IDs match source strings.',
    pd.DataFrame([[sid,'sample_id',source.at[sid,'sample_id'],master.at[sid,'sample_id']], [sid,'ncei_accession_number',source.at[sid,'ncei_accession_number'],master.at[sid,'ncei_accession_number']], [sid,'latitude',source.at[sid,'latitude'],master.at[sid,'latitude']]], columns=['sample_id','Field','Before: string','After: saved value']),
    excerpt(11, 'numeric_columns =', 'archived ='),
    'String-first CSV import preserves identifiers. pd.to_numeric(errors="raise") converts actual numeric fields and Float64 keeps missingness; integer counts are checked for whole-valued validity before Int64 conversion. CSV reload uses the explicit schema.',
    'Automatic ID inference could drop leading zeros. Type conversion is separated from invalid-value correction; numeric serialization such as 0 versus 0.0 is not a changed measurement.',
    'CSV alone does not encode nullable types. Opening a file with an arbitrary spreadsheet importer may infer different types unless IDs are explicitly imported as text.',
    ['data/original_data.csv','documentation/csv_schema.json','scripts/cleaned_data.py'], 'Count schema dtypes; compare each ID/accession string by sample_id; independently compare parsed scientific numbers with exact equality, allowing only logged invalid-duration exceptions.')

status_fields = ['collecting_time_min','mesh_size_mm','water_sample_depth_m','sediment_sample_depth_m','ocean_bottom_depth_m','volunteers_number','microplastics_measurement','standardized_nurdle_amount']
structural_cells = sum(int(master[f+'_status'].eq('structural_not_applicable').sum()) for f in status_fields)
npid = master.index[master.marine_setting.eq('Nurdle Patrol')][0]
waterid = master.index[master.marine_setting.eq('Ocean water')][0]
operation('Numerical missingness and structural inapplicability', f'{structural_cells:,} missing cells across eight status-tracked fields are marked structural_not_applicable. No numerical estimates are inserted. Meaningful zeros remain measured values, not missingness tokens.',
    pd.DataFrame([[npid,'microplastics_measurement',repr(source.at[npid,'microplastics_measurement']), 'blank; '+master.at[npid,'microplastics_measurement_status']], [waterid,'standardized_nurdle_amount',repr(source.at[waterid,'standardized_nurdle_amount']), 'blank; '+master.at[waterid,'standardized_nurdle_amount_status']], [npid,'collecting_time_min',source.at[npid,'collecting_time_min'],master.at[npid,'collecting_time_min']+'; '+master.at[npid,'collecting_time_min_status']]], columns=['sample_id','Field','Before','After']),
    excerpt(13, 'structural =', 'assert pd.read_csv'),
    'Setting and method define structural masks. Status fields distinguish observed, unknown, structural_not_applicable and later invalid_cleared values. A structural status is applied only where the value is actually missing.',
    'A hand-picked sample has no mesh; the Nurdle field is not a substitute for concentration. Filling missing concentrations with zero would invent clean observations, while broad means or medians would mix incompatible protocols.',
    'Structural rules are the project\'s documented interpretation, not proof that all unreported effort metadata are inapplicable. Sparse but scientifically relevant columns are retained.',
    ['documentation/missing_value_decisions.csv','documentation/imputation_target_coverage.csv','audit/imputation_log.csv','data/ocean_microplastics_cleaned.csv'], 'Sum structural_not_applicable independently over the eight *_status columns; inspect paired raw blanks/master blanks. Zero numeric_imputed_flag records and an empty imputation log confirm no insertion.')

duration_example = []
for item in invalid.itertuples():
    duration_example.append([item.sample_id,source.at[item.sample_id,item.field], 'blank; '+master.at[item.sample_id,item.field+'_status'], master.at[item.sample_id,'standardized_nurdle_amount']])
operation('Invalid zero-minute collection durations', f'{len(invalid)} source durations equal zero minutes and are cleared, exactly matching the saved invalid-value audit. These six source values are preserved in the raw CSV and invalid_value_corrections.csv. No later duration imputation is applied.',
    pd.DataFrame(duration_example,columns=['sample_id','Before: minutes','After: duration/status','Nurdle amount retained']),
    excerpt(15, 'for field in numeric_columns:', 'invalid_log ='),
    'The validity loop checks finite values, positivity where required, nonnegative measurements/depths and integer counts. Invalid cells become missing with an invalid flag/status. The resulting set must equal the recorded invalid-cell log.',
    'A zero duration is not a valid elapsed time for an effort-normalized survey. A recommended ten-minute protocol does not prove actual duration, so ten minutes is not inserted. Reported standardized nurdle amounts remain unchanged because their calculation is not verified.',
    'The source reason for the zero is unknown. Effort eligibility is false; retention of a reported amount does not reconstruct its calculation.',
    ['audit/invalid_value_corrections.csv','data/original_data.csv','data/ocean_microplastics_cleaned.csv','https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486'], 'Compare all source and master durations by ID: the only meaning-changing numeric cells are these six observed zeros becoming blank. Count flags and invalid_cleared statuses separately.')

geo_example = []
for item in fills.groupby('field',sort=False).head(1).itertuples():
    geo_example.append([item.sample_id,item.field,repr(source.at[item.sample_id,item.field]),item.filled_value,item.donor_support_count])
unknownid = master.index[master.country.eq('Unkown')][0]
geo_example.append([unknownid,'country',repr(source.at[unknownid,'country']),'Unkown (still unresolved)','0'])
operation('Supported geographic recovery and Unkown markers', f'{len(fills)} cells on {fills.sample_id.nunique()} records are recovered by exact coordinates: {fills.field.value_counts().to_dict()}, supported by {len(donors)} donor links. There are {facts["unknown_geography_cells"]:,} remaining Unkown cells across six fields, affecting {facts["unknown_geography_rows"]:,} rows. No external boundary or proximity candidate is applied as a fill.',
    pd.DataFrame(geo_example,columns=['sample_id','Field','Before','After','Donors']),
    excerpt(19, 'for row in fills.itertuples():', 'for field in geography:\n    clean[field]'),
    'Original recorded geography is snapshotted before fills. Decimal coordinate-pair equality preserves supplied precision; each field requires agreeing original donors, identical marine setting and compatible known parent fields. Inferred labels are never donors. Remaining blanks become the exact project marker Unkown.',
    'No rounded or nearest-point copying is used. Modern generalized land boundaries cannot resolve offshore origin or historical jurisdiction. Cached Natural Earth v5.1.1 polygon results remain review candidates; marine/administrative/gazetteer alternatives did not yield responsible verified fills.',
    'Unkown is the requested spelling for Unknown, not a recovered location or United Kingdom. A geography_unknown_flag row has at least one of six unresolved labels, not necessarily an unknown country or invalid coordinates. Explicit Not Applicable remains separate. Recorded conflicts are not overwritten; named-beach evidence needs coastal context.',
    ['audit/geographic_fill_log.csv','audit/geographic_donors.csv','audit/geographic_conflicts.csv','audit/geographic_candidates.csv','documentation/geographic_holdout_summary.csv','reference_data/reference_sources.md'], 'Select exact_coordinate_fill log rows; count donor link rows and unknown marker cells. These agree with the independently checked master values and original donors. Saved holdout evaluations are not rerun for this report.')
holdout=read('documentation/geographic_holdout_summary.csv')
selected_holdout=holdout.loc[(holdout.field.eq('ocean') & holdout.marine_setting.eq('Ocean water')) | (holdout.field.eq('state') & holdout.marine_setting.eq('Nurdle Patrol')) | (holdout.field.eq('beach_location') & holdout.marine_setting.eq('Nurdle Patrol'))]
rows_table('Saved geographic holdout evidence illustrating accepted and rejected fill contexts', ['Field / setting','Predictions / hidden','Coverage (%)','Accuracy (%)','Auto-fill gate'], [[r.field+' / '+r.marine_setting,r.predictions+' / '+r.holdout_records,f'{float(r.coverage)*100:.2f}',f'{float(r.accuracy)*100:.2f}' if r.accuracy else 'not estimable',r.auto_fill_allowed] for r in selected_holdout.itertuples()], ['documentation/geographic_holdout_summary.csv'])
conflict_methods=read('audit/geographic_conflicts.csv').method.value_counts().to_dict()
paragraph(f'The saved conflict log contains {conflict_methods.get("identical_coordinate",0)} identical-coordinate field groups and {conflict_methods.get("recorded_vs_modern_land_boundary",0)} recorded-versus-modern-land review disagreements; these are evidence-group rows, not necessarily distinct erroneous samples. Holdout labels are the evaluation baseline and may themselves be wrong. The saved high-accuracy ocean/state contexts support the reviewed fills; the Nurdle named-beach context fails the gate. These original holdout results were inspected, not newly fitted for the report.')

name_example = pd.DataFrame([['Alfaro?Núñez; Cáceres?Farías','Alfaro-Núñez; Cáceres-Farías', int(repairs.affected_records.iloc[0])], ['Orlando?Bonaca','Orlando-Bonaca',int(repairs.affected_records.iloc[1])]],columns=['Before: raw surnames','After: verified surnames','References'])
operation('Evidence-backed damaged author-name repairs', f'{facts["text_references_repaired"]} long-reference cells are changed by two reviewed full-label mappings. Publisher-deposited Crossref author metadata verifies three damaged surname hyphens. The original question marks and accented letters are shown exactly in the examples.', name_example,
    excerpt(7, 'text_corrections ='),
    'The explicit reviewed table supplies original and corrected reference strings. The code requires the expected affected count and source evidence before replacement, keeping all other reference wording intact.',
    'Verified author metadata supports these precise repairs. Global replacement of every question mark or Unicode normalization to ASCII would damage valid text and was not applied.',
    'These are bibliographic corrections, not measurement changes. Other ambiguous source labels remain flagged; a corrected surname does not verify every word of a citation.',
    ['audit/reviewed_text_corrections.csv','audit/cell_change_audit.csv','reference_data/source_verification/cleaning_review_sources.json','https://api.crossref.org/works/10.1038/s41598-021-85939-3','https://api.crossref.org/works/10.1007/s11270-021-05323-9'], 'Sum affected_records across the two reviewed text mappings and independently match corrected surnames to the cached publisher-deposited family names. The mappings affect 40 and 19 reference rows.')

class_rows = []
for sid, group in corrections.groupby('sample_id',sort=False):
    class_rows.append([sid, source.at[sid,'concentration_class']+' / '+source.at[sid,'concentration_class_range'], master.at[sid,'concentration_class']+' / '+master.at[sid,'concentration_class_range']])
operation('Source-backed classification corrections', f'{corrections.sample_id.nunique()} records have supported class/range corrections, totaling {len(corrections)} changed cells. Two genuine zero-concentration Beach records are retained as Very Low; six exact upper endpoints become High under the archived strict Very High thresholds. No concentration is changed.',
    pd.DataFrame(class_rows,columns=['sample_id','Before: source class/range','After: reviewed class/range']),
    excerpt(17, 'corrections =', 'verified ='),
    'Each edit must match the original raw cell and carry evidence. The separate BODC verification has ten zero-count positive-volume subsamples per questioned zero record, matched on coordinates, date, country and normalized beach. The independent report checks re-open that cached original data.',
    'A zero was not assumed to mean missing. The strict >40000 Beach and >200 sediment/Nurdle top classes exclude the reviewed equality endpoints, while the printed High intervals contain them. No blanket > to >= rewrite is made.',
    'A supported portal class correction does not remove other independent warnings. One corrected Beach endpoint also belongs to a study with unverified source-to-volume conversion and is therefore still withheld from safe summaries.',
    ['audit/classification_corrections.csv','audit/source_verification_results.csv','audit/source_verification_matches.csv','reference_data/source_verification/bodc_original_dataset.zip','https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3','https://www.ncei.noaa.gov/products/microplastics/help'], 'Count the 16 correction-log rows and eight distinct IDs; independently verify each original/corrected cell. Read the cached BODC subsamples and archived NOAA definition text; no new online source retrieval is claimed.')

sid='0308031-0000061';ambid=master.index[master.classification_boundary_ambiguous_flag.eq('True')][0]
operation('Original, reviewed and analysis classifications', f'Two original-class columns preserve {2*len(master):,} source strings: source_concentration_class and source_concentration_class_range. Reviewed classification fields retain supported edits; analysis fields are separately masked for {flag_count("classification_review_flag"):,} ineligible records.',
    pd.DataFrame([[sid,'Original source', source.at[sid,'concentration_class'],master.at[sid,'source_concentration_class']], [sid,'Reviewed class',source.at[sid,'concentration_class'],master.at[sid,'concentration_class']], [ambid,'Analysis class',source.at[ambid,'concentration_class'],'blank; source label retained']],columns=['sample_id','Representation','Before','After']),
    excerpt(17, "clean['source_concentration_class']", 'corrections ='),
    'The raw source labels are copied before applying corrections. class_for_analysis and class_range_for_analysis contain values only where class_summary_eligible is true; unit-review restrictions are applied later in cell 25.',
    'Keeping all three roles prevents corrected labels from erasing what the source said, and prevents a raw label from being mistaken for an unambiguous analysis assignment.',
    'Source preservation is provenance, not validation of the source classification. classification_corrected_flag and classification_review_flag can both be true for different reasons.',
    ['data/original_data.csv','data/ocean_microplastics_cleaned.csv','documentation/data_dictionary.csv'], 'Compare both source_* fields against the raw strings for all retained IDs; count analysis blanks using current eligibility. Masking code is copied below.', extra_code=excerpt(25, "clean['classification_review_flag']", 'numerical_review_masks ='))

ambrow=master.loc[ambid]
operation('Ambiguous class boundaries and class exclusions', f'{flag_count("classification_boundary_ambiguous_flag"):,} records match multiple printed class intervals and remain unresolved. Example {ambid}: amount {ambrow.microplastics_measurement or ambrow.standardized_nurdle_amount} {ambrow.unit}; source class {ambrow.concentration_class}. No records are dropped for ambiguity.',
    pd.DataFrame([[ambid,'concentration_class',source.at[ambid,'concentration_class'],ambrow.concentration_class], [ambid,'class_for_analysis','not present in raw CSV','blank (missing)'], [ambid,'class_summary_eligible','not present in raw CSV',ambrow.class_summary_eligible]],columns=['sample_id','Field','Before','After']),
    excerpt(17, 'for rule in policy.itertuples', "clean['classification_review_flag']"),
    'Each setting-specific policy row contributes a match according to the saved lower/upper inclusivity and measurement system. Multiple matches become boundary_ambiguous; a single matching class must also agree with the reviewed label to be eligible.',
    'Printed adjacent ranges overlap at endpoints. Choosing a side by convenience, imposing one scale on all settings, or changing comparison operators without evidence would manufacture a convention.',
    'The policy is the archived definition interpretation for this export\'s four settings, not a claim that the live portal never changes. Final class exclusions also include unit review, bringing the total withheld to the union reported in section 2.1.',
    ['documentation/classification_policy.csv','audit/classification_decisions.csv','reference_data/source_verification/probe_4.txt','data/ocean_microplastics_cleaned.csv'], 'Count classification_boundary_ambiguous_flag and independently rebuild literal membership from archived setting ranges; inspect safe class blanks and eligibility for every ID.')

unitids=master.index[master.measurement_unit_review_flag.eq('True')]
sid=unitids[0]
operation('Measurement-unit uncertainty and analysis eligibility', f'{len(unitids)} Beach records in {master.loc[unitids,"ncei_accession_number"].nunique()} studies have source area/dry-mass units versus a portal pieces/m3 label, without a verified conversion. Both numeric and class summary eligibility are false, but values and labels remain retained.',
    pd.DataFrame([[sid,'microplastics_measurement',source.at[sid,'microplastics_measurement'],master.at[sid,'microplastics_measurement']+' (retained)'],[sid,'unit',source.at[sid,'unit'],master.at[sid,'unit']+' (retained; conversion unverified)'],[sid,'numeric / class eligible','not present in raw CSV',master.at[sid,'numeric_summary_eligible']+' / '+master.at[sid,'class_summary_eligible']]],columns=['sample_id','Field','Before','After']),
    excerpt(25, 'unit_review_accessions =', 'numerical_review_masks ='),
    'A reviewed accession list identifies the affected studies. The code adds a unit-review flag and withholds both summary purposes, then recalculates the analysis-class masks. Source labels and pollution numbers are untouched.',
    'A mass-to-volume or area-to-volume conversion requires appropriate density, depth or source calculations, not a matching text label. The uncertainty is not proof that every number is wrong; no guessed numerical conversion is introduced.',
    'The unresolved conversion must be verified before these 487 observations enter the affected summaries. Classification correction alone cannot overcome a unit uncertainty. Source studies and protocols remain necessary partitions for all settings.',
    ['audit/measurement_unit_review.csv','reference_data/source_verification/cleaning_review_sources.json','data/ocean_microplastics_cleaned.csv','https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0278059','https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519'], 'Count the actual reviewed accession membership, cross-check source description units, and assert both eligibility fields false for the exact saved ID set. Boundary/unit overlap is calculated independently, not assumed.')

dateid=master.index[master.date_validation_status.eq('outside_metadata_period')][0]
operation('Dates, convenience components and study-period review', f'All {len(master):,} source timestamps parse at whole-second precision using the observed month/day/year 12-hour clock. {flag_count("date_review_flag")} review records comprise {facts["date_status"].get("outside_metadata_period",0)} outside documented periods and {facts["date_status"].get("source_period_unavailable",0)} with unavailable metadata. Timestamps remain timezone-naive.',
    pd.DataFrame([[source.index[0],source.iloc[0].sample_date,master.iloc[0].sample_date,master.iloc[0].sample_time,'within source period'],[dateid,source.at[dateid,'sample_date'],master.at[dateid,'sample_date'],master.at[dateid,'sample_time'],master.at[dateid,'date_validation_status']]],columns=['sample_id','Before: source timestamp','After: full timestamp','sample_time','Review status']),
    excerpt(23, "clean['sample_date']", 'display(clean'),
    'An explicit source format parses the full timestamp. Nullable year/month/day and HH:MM:SS time are derived, then recombined and asserted equal. Calendar-day comparison with accession periods adds review status without changing timestamps.',
    'Clock time is not collecting_time_min. Strong 05:00/06:00 concentrations may be an export/source convention, but do not justify inventing a timezone or collection hour. A stale metadata period can cause a warning, so discrepancies are not automatically redated.',
    'The extraction date is not documented and no cutoff can be invented. Period metadata were unavailable for one accession. Neither case establishes an invalid measurement date; date-sensitive work needs separate review. Clock times are 05:00:00 in '+str(master.sample_time.eq('05:00:00').sum())+' records and 06:00:00 in '+str(master.sample_time.eq('06:00:00').sum())+'; this concentration alone does not establish collection-clock semantics.',
    ['documentation/source_study_periods.csv','documentation/clock_time_frequencies.csv','audit/date_parse_failures.csv','data/original_data.csv','data/ocean_microplastics_cleaned.csv'], 'Parse every raw timestamp, reconstruct all four parts, compare day against source period bounds, and count each date_validation_status. Source-period logic is copied below.', extra_code=excerpt(23, 'period_start =', '# the input does not'))

repids=['0211007-0000218','0211007-0000219']
operation('Duplicate investigation and possible-replicate retention', f'Source exact duplicate rows: {raw.duplicated().sum()}; repeated sample-ID rows: {raw["Unique ID"].duplicated().sum()}; excluded records: {facts["excluded_rows"]}. {flag_count("possible_replicate_flag"):,} records share the reviewed scientific attributes and are retained as possible replicates, not asserted duplicates or independently proven samples.',
    pd.DataFrame([[sid,source.at[sid,'microplastics_measurement'],master.at[sid,'microplastics_measurement'],master.at[sid,'possible_replicate_flag']] for sid in repids],columns=['sample_id','Before: pieces/m3','After: pieces/m3','Review flag']),
    excerpt(9, 'duplicate_mask ='),
    'The pipeline removes only fully identical raw rows or explicitly reviewed exclusions and asserts key completeness. A distinct repeated_fields comparison adds a possible-replicate flag; equal date/location/method/measurement alone never triggers deletion.',
    'The example IDs share 1991-10-23 05:00:00, coordinates 24.07/-58.13, Neuston net and 0.0108 pieces/m3. These may represent replicates. Removing one without source proof could discard scientific observations.',
    'Distinct identifiers do not establish independence either. Later study/site-aware designs need to consider clustering. There is no genuine removal example to fabricate: both duplicate and exclusion logs are empty.',
    ['audit/repeated_measurement_review.csv','audit/duplicate_records.csv','audit/excluded_records.csv','data/original_data.csv'], 'Recalculate raw.duplicated, ID duplication, raw/master ID set differences and the exact repeated_fields rule; check every retained replicate ID against the review table.')

sid=master.index[master.outlier_review_flag.eq('True')][0]
field='standardized_nurdle_amount' if master.at[sid,'marine_setting']=='Nurdle Patrol' else 'microplastics_measurement'
operation('Outlier screening and retention', f'{flag_count("outlier_review_flag"):,} upper extreme records are flagged within {len(outlier_groups)} setting/unit/method/accession groups. {facts["outlier_group_status"].get("assessed",0)} groups are assessed and {facts["outlier_group_status"].get("unassessed",0)} are small or zero-IQR and left unassessed. No outlier is deleted, capped or winsorized.',
    pd.DataFrame([[sid,field,source.at[sid,field],master.at[sid,field],master.at[sid,'outlier_review_flag']]],columns=['sample_id','Measurement field','Before','After: retained','Review flag']),
    excerpt(21, 'for group_key, group', '    outlier_groups.append'),
    'For at least 20 original observed values and positive IQR, log1p concentration is screened above Q3 + 1.5 IQR. The two measurement fields are selected by setting. Zero is valid under log1p; imputed values are absent.',
    'Within-study/protocol-aware groups avoid mixing incompatible units and skewed populations. Only an upper-tail review rule is used; small or constant groups are not forced to produce outliers. No statistical fence alone is evidence of a wrong concentration.',
    'The grouping includes method and accession but does not explicitly partition every mesh/depth protocol within a study. Method/study confounding and unassessed groups remain limitations; thresholds are diagnostic, not universal physical limits.',
    ['audit/outlier_group_report.csv','audit/review_queue.csv','data/original_data.csv','data/ocean_microplastics_cleaned.csv'], 'Independently recalculate each original-observation group, log quartiles, thresholds and flagged ID sets; compare stored fences and verify every extreme retains its numeric value.')

archive=read('audit/removed_columns_provenance.csv').set_index('sample_id')
projection=read('audit/projection_verification.csv')
max_error=max(pd.to_numeric(projection.x_error_m).max(),pd.to_numeric(projection.y_error_m).max())
sid=source.index[0]
operation('Archived redundant GIS/export attributes', f'ObjectId, GlobalID, x and y are removed from the master and preserved in {len(archive):,} sample-keyed archive rows. {int(source.x.ne("").sum()):,} x/y pairs are available; seven source pairs are missing. Maximum recorded reconstruction error is {max_error:.12g} metres against a 0.001 m tolerance.',
    pd.DataFrame([[sid,name,source.at[sid,name],archive.at[sid,name], 'absent from master'] for name in ['object_id','global_id','x','y']],columns=['sample_id','Field','Before: source','After: archive value','Master']),
    excerpt(11, 'radius ='),
    'The projection check reconstructs spherical Web Mercator coordinates with radius 6,378,137 m: x = R radians(longitude), y = R log(tan(pi/4 + radians(latitude)/2)). Original removed strings and missing polar projected values are archived.',
    'The complete unique sample key makes extra GIS IDs unnecessary for the master, while retaining provenance. x/y are removed only after their relationship is verified. Concentration classes/ranges, scientific references, DOI, accession and intentional date components remain.',
    'A modern projection does not establish country or historical jurisdiction. Seven absent x/y values are not invented, and class fields are not called fully derivable because endpoints and source-unit issues remain unresolved.',
    ['audit/removed_columns_provenance.csv','audit/projection_verification.csv','documentation/column_decisions.csv'], 'Verify all four archived strings against raw values; independently reconstruct x/y for valid pairs. No empty or constant source columns are removed because none exist.')

operation('Visualization and support column selection', f'The agreed visualization copy has {len(visual.columns)} columns and support has {len(support.columns)}. They share only sample_id; {len(visual.columns)} + {len(support.columns)} - 1 = {len(master.columns)} master columns. All {len(master):,} IDs are retained in each; no sampling or aggregation occurs.',
    pd.DataFrame([['subregion','source/master field','omitted','retained'],['sample_date','full timestamp','omitted','retained'],['sample_year/month/day/time','derived from timestamp','retained','not duplicated'],['sample_id','unique original key','retained','retained join key']],columns=['Field','Before / master','After: visualization','After: support']),
    excerpt(25, 'support_columns ='),
    'Visualization columns are explicitly listed in the implementation. Support contains sample_id plus every omitted master field. Assertions ensure full timestamps/subregion stay available and the visualization date parts reconstruct the retained timestamp.',
    'This is column selection for a compact export, not feature reduction or a scientific analysis. Keeping the source timestamp in support prevents losing time information while respecting the agreed visualization selection.',
    'Review details such as date_review_flag and measurement_unit_review_flag require a support join. The compact file alone is not the full provenance record. Full selected-column lists appear in the appendix.',
    ['data/visualization_data.csv','data/visualization_support.csv','documentation/csv_schema.json'], 'Compare exact column sets, verify the sole overlap sample_id, and perform a typed one-to-one join matching every master value. These read-only checks were rerun for the report.')

beachid='0259486-0008357';invalidid=invalid.sample_id.iloc[0]
operation('Eligibility flags and unresolved source labels', f'Current eligibility counts are numeric {flag_count("numeric_summary_eligible"):,}, class {flag_count("class_summary_eligible"):,}, named beach {flag_count("named_beach_summary_eligible"):,} and effort {flag_count("effort_summary_eligible"):,}. {flag_count("source_text_review_flag")} text/scope review rows retain their source values, including two numeric-only beach labels.',
    pd.DataFrame([[beachid,'beach_location',source.at[beachid,'beach_location'],master.at[beachid,'beach_location'],'named_beach_summary_eligible=False'],[invalidid,'collecting_time_min',source.at[invalidid,'collecting_time_min'],'blank','effort_summary_eligible=False']],columns=['sample_id','Field','Before','After','Analysis status']),
    excerpt(25, "clean['numeric_summary_eligible']", 'expected_units ='),
    'Each purpose has its own filter. Numeric uses the setting-specific amount with unit-review exclusions; class additionally needs a single valid assignment. Named beaches exclude Unkown/Not Applicable and the two numeric-only source labels; effort needs Nurdle Patrol with positive duration and volunteers.',
    'A review flag is not a correction or deletion. The country labels Trinidad, Ascension and Svalbard and Jan Mayen Islands are preserved for scope review; no nearby land/country inference replaces them. Named-beach eligibility is not gazetteer certification of every name.',
    'Eligibility does not guarantee global comparability, unbiased sampling or reliable source text. Date and country-scope reviews must also be considered for relevant analyses. The later unit restrictions are shown in section 3.12.',
    ['audit/geographic_label_review.csv','audit/review_queue.csv','documentation/analysis_eligibility_counts.csv','scripts/cleaned_data.py'], 'Count True for each purpose separately; explicitly inspect the numeric-only beach IDs and invalid-duration IDs. Do not sum purpose counts or interpret ineligibility as row removal.')

heading('4. Numerical imputation evaluation')
paragraph('The project evaluated numerical prediction methods earlier and retained their full diagnostics. The current streamlined notebooks deliberately reuse the reviewed rejection and apply no estimates. This report reads the saved evaluation artifacts and the historical executable implementation; it does not repeat holdout selection, refit group statistics, or insert predictions.')
rows_table('Evaluated methods and original-donor requirements', ['Method', 'Group', 'Statistic', 'Minimum donors'], [
    ['setting_method_median', 'marine setting + sampling method', 'median baseline', 20],
    ['study_protocol_median', 'setting + method + accession + short reference', 'median', 5],
    ['study_protocol_mean', 'same study/protocol group', 'mean', 5],
    ['exact_location_median', 'same study/protocol + exact coordinate key', 'median', 5],
], ['documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18'])
paragraph('Observed finite donors were separated from structural gaps. Non-depth donors had to be positive; depth could be zero; volunteer counts had to be integers. The fixed random generator used 2026 + field index. Random-value holdouts selected up to 500 values (about 20% where smaller); whole-location holdouts selected about 20% of unique exact locations. Holdouts were removed before group statistics. The saved split audit records donor/holdout separation, and the historical code asserts no location overlap for location holdouts. These are cleaning evaluations, not a new sampling stage performed for this report.')
historical = nbformat.read(ROOT / 'documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb', 4)
history_source = historical.cells[19].source
start = history_source.index("        matched['eligible'] =")
end = history_source.index("        matched['reason']", start)
history_snippet = history_source[start:end].strip()
nodes.append({'kind': 'code', 'text': history_snippet, 'cell': 20, 'lines': [history_source[:start].count('\n')+1, history_source[:end].count('\n')], 'execution': historical.cells[19].execution_count, 'notebook': 'documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb'})
paragraph('Application gates required at least five original donors, group range and worst evaluated MAE within a conservative field-specific tolerance, at least 20 evaluated predictions, and an actually missing source value. Exact-location median was considered before study/protocol median. Broad setting/method baselines and means were evaluation comparators, not fallback estimates automatically inserted into the master. No depth bands or UK/Unkown geographic grouping were introduced.')
duration_eval = impute.loc[impute.field.eq('collecting_time_min')].copy()
fmt=lambda value,places=3: f'{float(value):.{places}f}' if value else 'not estimable'
rows_table('Saved collection-duration holdout errors; predictions are candidates only', ['Split','Method','Predicted / heldout','Coverage (%)','MAE (min)','Median AE (min)'], [[r.split.replace('_',' '),r.method.replace('_',' '),r.predictions+' / '+r.eligible_cases,fmt(str(float(r.coverage)*100),1),fmt(r.mae),fmt(r.median_absolute_error)] for r in duration_eval.itertuples()], ['documentation/imputation_evaluation.csv'])
rows_table('Collection-duration donor support and range', ['Split','Method','Median donors','Median range (min)'], [[r.split.replace('_',' '),r.method.replace('_',' '),fmt(r.median_donor_support,0),fmt(r.median_group_spread,1)] for r in duration_eval.itertuples()], ['documentation/imputation_evaluation.csv'])
paragraph('The zero median absolute errors coexist with substantial MAE because many observed durations share common values while long-duration errors matter. Whole-location exact-location coverage is zero by design once those locations are withheld, revealing that apparent local success cannot generalize to new locations. Group ranges of 839 minutes are incompatible with the one-minute application tolerance. Even the 100% coverage study median has about 9.216-minute MAE for held-out locations and is rejected.')

heading('4.1 Why no numerical estimates were applied', 2)
target_display = impute_targets.rename(columns={'field':'Field','original_valid_observations':'Observed valid','unknown_or_invalid_targets':'Unknown/invalid targets','targets_with_study_donors':'Targets with study donors','structural_missing':'Structural gaps','estimates_applied':'Applied'})
table('Actual missing-target support and applied estimates', target_display, ['documentation/imputation_target_coverage.csv'])
history_tree=ast.parse(historical.cells[17].source)
tolerances=next(ast.literal_eval(node.value) for node in history_tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='tolerances' for t in node.targets))
units_for_tolerance={'collecting_time_min':'minutes','mesh_size_mm':'mm','water_sample_depth_m':'m','sediment_sample_depth_m':'m','ocean_bottom_depth_m':'m','volunteers_number':'people'}
rows_table('Recorded design-parameter error/spread tolerances', ['Field','Tolerance','Units'], [[name,value,units_for_tolerance[name]] for name,value in tolerances.items()], ['documentation/historical_pre_verification/Ocean_Microplastics_Cleaning.ipynb: cell 18'])
mesh_eval = impute.loc[impute.field.eq('mesh_size_mm') & impute.marine_setting.eq('Beach') & impute.split.eq('heldout_locations') & impute.method.isin(['study_protocol_median','setting_method_median'])]
rows_table('Beach mesh, held-out locations: observed prediction performance is not target support', ['Method','Predictions','Coverage (%)','MAE (mm)','Median AE (mm)'], [[r.method.replace('_',' '),r.predictions,fmt(str(float(r.coverage)*100),2),fmt(r.mae,6),fmt(r.median_absolute_error,6)] for r in mesh_eval.itertuples()], ['documentation/imputation_evaluation.csv'])
paragraph('Some mesh/depth groups predict observed values accurately because the protocol is fixed. That does not justify estimates for the actual missing target groups: the saved target-support table shows no study donors for missing mesh, depth or volunteer targets. The six invalid duration targets have broad study donors but no acceptable source-supported duration. The collection-duration target count also includes 18,460 unreported effort values outside the volunteer setting; the status rules retain these as unknown rather than declaring all of them known structural gaps.')
prediction_rows = read('audit/imputation_validation.csv')
candidate_rows = read('audit/imputation_candidates.csv')
paragraph(f'Saved diagnostics contain {len(prediction_rows):,} validation attempt rows and {len(candidate_rows):,} candidate-review rows; these are repeated field/method/split attempts, not that many observations filled. audit/imputation_log.csv contains {len(read("audit/imputation_log.csv"))} applied rows and numeric_imputed_flag is true for {flag_count("numeric_imputed_flag")} retained records. The report verified that saved imputation artifacts still match their independently checked historical counterparts. It did not independently retrain those original evaluations.')
paragraph('Pollution concentration gaps were never filled with zero, and microplastics_measurement and standardized_nurdle_amount were never used as interchangeable predictors of each other. Their units, collection designs and physical meanings differ. Missing references and sparse sampling metadata remain missing where source recovery is unsupported. Candidate values remain review evidence, not measurements.')
nodes.append({'kind':'references','text':'Evidence: documentation/imputation_evaluation.csv; imputation_baseline_comparison.csv; imputation_target_coverage.csv; audit/imputation_validation.csv; imputation_candidates.csv; imputation_split_audit.csv; imputation_log.csv; historical notebook cells 18 and 20. Original study-level thresholds are project design-parameter tolerances, not universal scientific accuracy standards.'})

heading('5. Validation and reproducibility')
paragraph(f'The saved notebooks contain {sum(c.cell_type=="code" for c in notebook.cells)} executed code cells apiece and no saved error output. documentation/validation_results.csv records {len(saved_checks)} passing summary checks. documentation/reproducibility.json records two prior fresh-kernel cleaning executions with identical CSV artifacts and a preserved source hash. This report checks the current saved hashes; it does not claim that the cleaning notebooks were executed again during report preparation.')
paragraph(f'For this report, {len(checks)} read-only verification checks were actually rerun against current saved inputs, using the independent auditor calculations before its writing stage plus a full main/simple cell-source comparison. Results: {sum(c["status"]=="PASS" for c in checks)} PASS, {sum(c["status"]=="WARNING" for c in checks)} WARNING and {sum(c["status"]=="FAIL" for c in checks)} FAIL. The original auditor script was not invoked in its report-writing mode, so existing project reports and approved files were not modified.')
rows_table('Saved evidence versus checks performed for this report', ['Evidence', 'Status', 'What was actually established'], [
    ['Notebook execution', 'saved only', 'Execution counts and error outputs inspected; no cleaning rerun'],
    ['Two-run reproducibility', 'saved + hash verification', f'{len(repro["csv_sha256"])} saved CSV artifact hashes checked against current files'],
    ['Numeric preservation, class rules, dates, donors, outliers', 'rerun read-only', 'Recomputed from raw and master, with original-reference evidence'],
    ['Imputation evaluation', 'saved + continuity check', 'Original numeric inputs and historical artifact continuity; no new holdout/model fitting'],
    ['Source documentation', 'cached evidence inspected', 'Original BODC data, archived NOAA text and deposited author metadata; no new source downloads'],
], ['reports/assets/read_only_checks.json','documentation/reproducibility.json','documentation/validation_results.csv'])
for i in range(0,len(checks),10):
    table('Read-only verification results' + (f' (part {i//10+1})' if len(checks)>10 else ''), pd.DataFrame(checks[i:i+10])[['check','status','evidence']], ['reports/assets/read_only_checks.json'])
paragraph('The numeric comparison independently parses original strings and permits only the logged six zero-duration-to-missing changes. It also checks the full source-to-master cell audit, so representation-only numeric/date differences are not mistaken for scientific corrections. Archived removed strings and the coordinate projection are checked separately. Classification membership is recalculated independently of the notebook policy loader, and original BODC subsamples verify the genuine zeros.')

heading('5.1 Typed CSV reload and export joins', 2, new_page=True)
loader_source=(ROOT/'scripts/cleaned_data.py').read_text(encoding='utf-8')
loader_start=loader_source.index('def load_cleaned_csv')
loader_end=loader_source.index('    for item in schema',loader_start)
nodes.append({'kind':'code','text':loader_source[loader_start:loader_end].strip(),'cell':'loader','lines':[loader_source[:loader_start].count('\n')+1,loader_source[:loader_end].count('\n')],'execution':'read-only called during report checks','notebook':'scripts/cleaned_data.py'})
paragraph('The loader first reads literal strings. It rejects unexpected columns, restores schema-declared nullable integers/floats/booleans, parses the explicit full timestamp without a timezone, checks complete unique keys and valid export setting/unit combinations, and blocks inappropriate analysis eligibility for unit-review records. Boolean tokens must be exactly True or False; a missing or arbitrary boolean token is not silently accepted. allow_subset=True supports both existing selected exports.')
paragraph('The report loaded master, visualization and support with that schema and joined the latter two with validate="one_to_one". Every reconstructed value, type and retained ID matches the full master. The only common column is sample_id; the selection conserves all 75 master fields as 34 + 42 - 1. Source-class columns equal the raw strings, while analysis-class blanks agree with current eligibility. Full timestamps match raw parsing and exact reconstruction of year/month/day/time for all records.')

heading('6. Remaining limitations and readiness')
remaining_rows = [
 ['Unkown geography',facts['unknown_geography_cells'],'cells across six fields', 'Unresolved marker, not a recovered location'],
 ['Shared class endpoints',flag_count('classification_boundary_ambiguous_flag'),'records','Source classes retained; class analysis withheld'],
 ['Unverified unit conversions',flag_count('measurement_unit_review_flag'),'records','Numeric and class summaries withheld'],
 ['Outside source period',facts['date_status'].get('outside_metadata_period',0),'records','Timestamp retained; source metadata may be stale'],
 ['Period unavailable',facts['date_status'].get('source_period_unavailable',0),'records','No invented period/extraction cutoff'],
 ['Source text/country scope',flag_count('source_text_review_flag'),'records','Preserve labels, review scope; two beaches withheld'],
 ['Possible replicates',flag_count('possible_replicate_flag'),'records','Retain; independence/duplication not established'],
 ['Plausible upper extremes',flag_count('outlier_review_flag'),'records','Retained; thresholds are screening only'],
]
rows_table('Unresolved counts and the distinction between warnings and confirmed errors', ['Issue','Count','Unit of count','Treatment'],remaining_rows,['data/ocean_microplastics_cleaned.csv','audit/review_queue.csv'])
paragraph('READY WITH CONDITIONS applies to coherent eligible subsets, not to every possible analysis of every retained row. Numeric summaries must use numeric_summary_eligible and compatible setting/unit/study/method/mesh/depth protocols. Class summaries must use the safe analysis columns and class_summary_eligible, explicitly reporting withheld cases. Named-beach work must exclude numeric-only labels and must not equate a recorded source label with independent geographic verification. Effort summaries need positive reported effort; standardized nurdle calculations are not independently reconstructed.')
paragraph('Date-dependent analysis requires source-period review; country-specific interpretation needs review of ambiguous geographic scope. Unkown cannot define a shared physical site, and Not Applicable has a different meaning. Possible replicates and clustered study/site coverage prevent claiming an unbiased independent global sample. Statistical outliers must not be silently removed. Pooled global PCA is not justified; any future coherent subset would need scientifically meaningful nonconstant features, a missing-data plan, transformations and scaling. No new sampling, aggregation of scientific measurements, dimensionality reduction or modelling was performed for this report.')
paragraph('Evidence limits: authority checks rely on locally cached sources and the saved reviewed mappings. The report independently verified current values, constraints and source matches, but did not refresh all live accession sources, re-establish historical jurisdiction, rerun geographic holdout fitting or recreate numerical imputation experiments. One source period remains unavailable and the raw export extraction date remains undocumented. Those limits remain visible as warnings, not marked resolved.')

heading('Appendix A. Compact grouped data dictionary')
paragraph('Types are the explicit reload types from documentation/csv_schema.json, not spreadsheet guesses. Blank denotes numeric/metadata missingness; geography additionally uses Unkown. Not Applicable is an explicit retained source label. Flags are nonmissing booleans. Source class strings, reviewed classes and safe analysis classes have distinct purposes.')
groups = {
 'Scientific variables and sampling context': num + ['marine_setting','sampling_method','unit','transect_number','sampling_point_on_beach'],
 'Identifiers': ['sample_id','ncei_accession_number'],
 'Source and temporal/geographic metadata': ['sample_date','sample_year','sample_month','sample_day','sample_time']+geo+['short_reference','long_reference','doi','organization','keywords','ncei_accession_link','concentration_class','concentration_class_range','source_concentration_class','source_concentration_class_range','class_for_analysis','class_range_for_analysis'],
 'Statuses and quality-review flags': [name for name in master if name.endswith('_status') or name.endswith('_flag') or name=='outlier_assessment'],
 'Analysis eligibility': [name for name in master if name.endswith('_eligible')],
}
seen=set()
for group, names in groups.items():
    names=[name for name in dict.fromkeys(names) if name in master and name not in seen]
    seen.update(names)
    heading(group,2)
    data=dictionary.set_index('column').loc[names,['dtype','definition']].reset_index().rename(columns={'column':'Field','dtype':'Reload type','definition':'Meaning'})
    table('Dictionary: '+group.lower(),data,['documentation/data_dictionary.csv','documentation/csv_schema.json'])
assert seen==set(master.columns), set(master.columns)-seen

heading('Appendix B. Affected columns and complete export selection')
rows_table('Transformation and affected-field summary',['Section','Operation','Implementation cell'],[[item['section'],item['operation'],item['cell']] for item in operations],['Ocean_Microplastics_Cleaning_Simple.ipynb'])
rows_table('Complete visualization column selection in saved order',['Position','Visualization field','In support too?'],[[i+1,name,'join key only' if name=='sample_id' else 'no'] for i,name in enumerate(visual.columns)],['data/visualization_data.csv'])
rows_table('Complete support column selection in saved order',['Position','Support field'],[[i+1,name] for i,name in enumerate(support.columns)],['data/visualization_support.csv'])
missing_all=[]
for old,field in renames.items():
    after='archived' if field not in master else str(master[field].eq('').sum())
    unknown=str(master[field].eq('Unkown').sum()) if field in geo else '-'
    missing_all.append([field,int(source[field].eq('').sum()),f'{source[field].eq("").mean()*100:.2f}',after,unknown])
rows_table('All source-column missing counts; no marker is counted as recovered information',['Source field after rename','Raw blanks','Raw %','Master blanks','Unkown'],missing_all,['data/original_data.csv','data/ocean_microplastics_cleaned.csv'])

heading('Appendix C. Evidence index')
paragraph('Each transformation image is a tightly rendered excerpt of actual implementation code plus a read-only comparison from saved source/output files. It is labelled Rendered code/output excerpt and is not a screenshot of a newly executed cleaning cell. Selectable code is printed alongside it. Physical notebook cell references use one-based positions in the current saved notebook; execution numbers are recorded separately. Display-only line wrapping does not change the stored code excerpt.')
# The numbered index is filled after figures/tables are assigned by the renderer below.
nodes.append({'kind':'evidence_index'})

heading('Appendix D. Sources and provenance')
paragraph('Repository evidence is primary for the implemented decisions and current counts. Authoritative source links below identify the cached documentation behind those decisions. They are not a claim that every linked live page was freshly downloaded for this report.')
references = [
 ('NOAA NCEI Marine Microplastics collection', 'https://www.ncei.noaa.gov/products/microplastics', 'Dataset context; accession-specific citations remain in master metadata.'),
 ('NOAA setting-dependent classification help', 'https://www.ncei.noaa.gov/products/microplastics/help', 'Archived definition text in reference_data/source_verification/probe_4.txt; modern interface vocabulary may differ.'),
 ('Botterell original beach dataset, BODC version 1', 'https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3', 'Cached original subsample ZIP and metadata; UK Open Government Licence v3 recorded in the source manifest.'),
 ('Alfaro-Núñez et al. publisher-deposited authors', 'https://api.crossref.org/works/10.1038/s41598-021-85939-3', 'Cached author-family metadata verifies two damaged surname hyphens.'),
 ('Mistri et al. publisher-deposited authors', 'https://api.crossref.org/works/10.1007/s11270-021-05323-9', 'Cached metadata verifies Orlando-Bonaca.'),
 ('Nurdle Patrol accession 0259486', 'https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486', 'Recommended protocol is not a measurement of actual elapsed duration.'),
 ('NCEI accession-period and study-unit metadata', 'https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0280519', 'All accession URLs and retrieved periods are in source_study_periods.csv; relevant source descriptions are cached in cleaning_review_sources.json.'),
 ('Natural Earth admin-0 countries', 'https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/', 'v5.1.1 reference is public-domain review evidence only. No boundary fill is applied.'),
 ('Original geographic reference inventory', 'reference_data/reference_sources.md', 'Documents coastline generalization, boundary/dispute/antimeridian limitations and unused marine/administrative/gazetteer options.'),
]
for title,url,note in references:
    paragraph(title+'. '+note)
    nodes.append({'kind':'references','text':url})
paragraph('Raw-file SHA256: '+facts['raw_sha256']+'. A report-only input hash manifest is stored in assets/input_sha256.json. All pre-existing protected data, notebooks, decisions, caches, evidence and scripts are checked for byte identity after report generation. New report assets and generation code are confined to reports/.')

from PIL import Image as PILImage, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token
from reportlab.platypus import SimpleDocTemplate, BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether, XPreformatted, CondPageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONTDIR=Path('C:/Windows/Fonts')
for font,file in [('Body','arial.ttf'),('BodyBold','arialbd.ttf'),('Mono','consola.ttf'),('MonoBold','consolab.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(FONTDIR/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
pdfmetrics.registerFontFamily('Mono',normal='Mono',bold='MonoBold',italic='Mono',boldItalic='MonoBold')
PAGE_W,PAGE_H=A4
MARGIN=43
WIDTH=PAGE_W-2*MARGIN
styles=getSampleStyleSheet()
styles.add(ParagraphStyle('BodyTextReport',fontName='Body',fontSize=9.3,leading=13.2,spaceAfter=7,splitLongWords=True))
styles.add(ParagraphStyle('ReportTitle',fontName='BodyBold',fontSize=25,leading=31,textColor=colors.HexColor('#12394A'),spaceAfter=19))
styles.add(ParagraphStyle('H1Report',fontName='BodyBold',fontSize=18,leading=23,textColor=colors.HexColor('#12394A'),spaceAfter=12,keepWithNext=True))
styles.add(ParagraphStyle('H2Report',fontName='BodyBold',fontSize=13.3,leading=18,textColor=colors.HexColor('#175D73'),spaceAfter=9,keepWithNext=True))
styles.add(ParagraphStyle('TableCellReport',fontName='Body',fontSize=8.0,leading=10.7,spaceAfter=0,splitLongWords=True))
styles.add(ParagraphStyle('TableHeadReport',parent=styles['TableCellReport'],fontName='BodyBold',textColor=colors.white))
styles.add(ParagraphStyle('CaptionReport',fontName='BodyBold',fontSize=8.2,leading=11.0,spaceAfter=5,spaceBefore=6,keepWithNext=True))
styles.add(ParagraphStyle('EvidenceRefReport',fontName='Body',fontSize=7.6,leading=10.5,textColor=colors.HexColor('#48616D'),spaceAfter=8,splitLongWords=True))
styles.add(ParagraphStyle('TableSourceReport',parent=styles['EvidenceRefReport'],spaceAfter=4,keepWithNext=False))
styles.add(ParagraphStyle('TailReport',parent=styles['BodyTextReport'],keepWithNext=True))
styles.add(ParagraphStyle('CodeReport',fontName='Mono',fontSize=8.2,leading=10.8,backColor=colors.HexColor('#F2F5F7'),borderPadding=7,spaceAfter=10))
styles.add(ParagraphStyle('TOCReport',fontName='Body',fontSize=10,leading=16,leftIndent=0,firstLineIndent=0,spaceBefore=5))

def escape(text):
    return html.escape(str(text)).replace('\n','<br/>')
def para(text,style='BodyTextReport'):
    text=str(text)
    pattern=r'https?://[^\s;]+|(?:data|audit|documentation|reference_data|reports)/[\w./-]+\.(?:csv|json|md|py|ipynb|zip|png)'
    parts=[];last=0
    for match in re.finditer(pattern,text):
        parts.append(escape(text[last:match.start()]))
        label=match.group(0).rstrip('.,)')
        tail=match.group(0)[len(label):]
        target=label if label.startswith('http') else (ROOT/label).as_uri()
        parts.append(f'<link href="{html.escape(target,quote=True)}" color="#175D73">{html.escape(label)}</link>'+escape(tail))
        last=match.end()
    parts.append(escape(text[last:]))
    return Paragraph(''.join(parts),styles[style])
def ink(token):
    if token in Token.Keyword: return '#7A2679'
    if token in Token.Literal.String: return '#28683C'
    if token in Token.Comment: return '#6F7C82'
    if token in Token.Literal.Number: return '#A05019'
    if token in Token.Name.Builtin: return '#145F88'
    return '#17262D'
def wrap_code(code,width=91):
    lines=[]
    for line in code.splitlines():
        if len(line)<=width:lines.append(line);continue
        indent=len(line)-len(line.lstrip())
        lines.extend(textwrap.wrap(line,width=width,subsequent_indent=' '*min(indent+4,24),replace_whitespace=False,drop_whitespace=False,break_long_words=True,break_on_hyphens=False))
    return '\n'.join(lines)
def code_flow(code):
    wrapped=wrap_code(code)
    markup=''.join(f'<font color="{ink(token)}">{html.escape(value)}</font>' for token,value in lex(wrapped,PythonLexer(stripnl=False)))
    return XPreformatted(markup,styles['CodeReport'])

figure_no=0;table_no=0
for node in nodes:
    if node['kind']=='table':
        table_no+=1;node['table_number']=table_no
        evidence_index.append({'item':f'Table {table_no}','title':node['title'],'source':'; '.join(node['sources']),'asset':''})
    if node['kind']=='evidence':
        figure_no+=1;node['figure_number']=figure_no
        path=ASSETS/f'figure_{figure_no:02d}_operation_{node["number"]:02d}.png'
        font=ImageFont.truetype(str(FONTDIR/'consola.ttf'),23)
        title_font=ImageFont.truetype(str(FONTDIR/'arialbd.ttf'),25)
        small_font=ImageFont.truetype(str(FONTDIR/'arial.ttf'),21)
        code_lines=wrap_code(node['code']['text'],87).splitlines()
        shown=code_lines[:10]
        rendered_rows=[]
        for record in node['example'][:2]:
            row='; '.join(f'{key}: {value}' for key,value in record.items())
            rendered_rows.extend(textwrap.wrap(row,95,break_long_words=True,break_on_hyphens=False))
        h=115+len(shown)*31+55+len(rendered_rows)*28+38
        canvas=PILImage.new('RGB',(1320,h),'#F6F8FA');draw=ImageDraw.Draw(canvas)
        draw.rectangle((0,0,1320,52),fill='#173F50')
        draw.text((22,12),'Rendered code/output excerpt',font=title_font,fill='white')
        label=f'Actual notebook cell {node["code"]["cell"]}, lines {node["code"]["lines"][0]}-{node["code"]["lines"][1]}; saved execution {node["code"]["execution"]}'
        draw.text((22,67),label,font=small_font,fill='#314E5C')
        y=105
        for line in shown:
            x=22
            for token,value in lex(line,PythonLexer(stripnl=True)):
                value=value.rstrip('\n')
                draw.text((x,y),value,font=font,fill=ink(token));x+=draw.textlength(value,font=font)
            y+=31
        if len(code_lines)>len(shown):
            draw.text((22,y),'[Image crop: complete selected logic is selectable below.]',font=small_font,fill='#48616D');y+=29
        draw.line((22,y+5,1298,y+5),fill='#B9C9D0',width=2);y+=19
        draw.text((22,y),'Saved CSV before/after comparison - read only',font=title_font,fill='#173F50');y+=37
        for line in rendered_rows:
            draw.text((22,y),line,font=small_font,fill='#17262D');y+=28
        # Expand when the optional crop label adds height.
        if y+18>canvas.height:
            expanded=PILImage.new('RGB',(1320,y+22),'#F6F8FA');expanded.paste(canvas,(0,0));canvas=expanded
        canvas.save(path)
        node['asset']=str(path.relative_to(REPORTS))
        evidence_index.append({'item':f'Figure {figure_no}','title':node['title']+' - rendered code/output excerpt','source':'; '.join(node['paths'])+f'; Simple notebook cell {node["code"]["cell"]}','asset':node['asset']})

class ReportDoc(BaseDocTemplate):
    def __init__(self,path):
        super().__init__(str(path),pagesize=A4,leftMargin=MARGIN,rightMargin=MARGIN,topMargin=45,bottomMargin=42,title='Microplastics Data Cleaning Technical Report',author='')
        self.addPageTemplates([PageTemplate(id='normal',frames=[Frame(MARGIN,42,WIDTH,PAGE_H-87,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=self.page_decoration)])
    def page_decoration(self,canvas,doc):
        canvas.saveState();canvas.setFont('Body',8);canvas.setFillColor(colors.HexColor('#48616D'))
        if doc.page>1:canvas.drawString(MARGIN,PAGE_H-26,'MARINE MICROPLASTICS / DATA CLEANING EVIDENCE')
        canvas.setStrokeColor(colors.HexColor('#CBD6DB'));canvas.line(MARGIN,33,PAGE_W-MARGIN,33)
        canvas.drawString(MARGIN,20,'Current saved project evidence - report-only, read-only verification')
        canvas.drawRightString(PAGE_W-MARGIN,20,str(doc.page));canvas.restoreState()
    def afterFlowable(self,flow):
        if isinstance(flow,Paragraph) and hasattr(flow,'_report_heading'):
            level,title,key=flow._report_heading
            self.canv.bookmarkPage(key);self.canv.addOutlineEntry(title,key,level=level,closed=False)
            self.notify('TOCEntry',(level,title,self.page,key))

story=[];md=[]
story += [Spacer(1,80),para('Marine Microplastics\nData Cleaning Technical Report','ReportTitle'),para('Before-and-after transformations, implementation excerpts, saved evidence and read-only verification'),Spacer(1,18)]
story += [para(f'Current saved master: {len(master):,} records and {len(master.columns)} columns. Source records retained: {len(master):,}; excluded records: {facts["excluded_rows"]}.'),para('Prepared 5 December 2026. Project scope: data preparation and cleaning.'),Spacer(1,16),para('Evidence convention','H2Report'),para('Every operation is paired with a real source/output comparison, a clearly labelled rendered code/output image, and selectable implementation code. A retained value with a review flag is shown as retained, not described as corrected.'),para('Verification boundary','H2Report'),para('Saved notebook execution and prior two-run reproducibility are distinguished from the read-only checks actually rerun for this report. No approved data, source file, notebook or cleaning decision is changed.'),PageBreak(),para('Contents','H1Report')]
toc=TableOfContents();toc.levelStyles=[styles['TOCReport'],ParagraphStyle('TOCSub',parent=styles['TOCReport'],leftIndent=13,fontSize=9,leading=12,spaceBefore=2)]
toc.tableStyle=TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0),('VALIGN',(0,0),(-1,-1),'TOP')])
story += [toc,PageBreak()]
md += ['# Marine Microplastics Data Cleaning Technical Report','', 'Prepared 5 December 2026. Editable source generated from current saved evidence.','', '## Contents','']
for node in nodes:
    if node['kind']=='heading':md.append('  '*int(node['level']>1)+f'- {node["title"]}')
md.append('')

def make_table(columns,rows):
    n=len(columns)
    if n==5 and columns[0]=='Source field after rename':widths=[WIDTH*.42]+[WIDTH*.145]*4
    elif n==2:widths=[WIDTH*.12,WIDTH*.88] if columns[0] in ['Position','Item'] else [WIDTH*.34,WIDTH*.66]
    elif n==3 and columns[0]=='Position':widths=[WIDTH*.1,WIDTH*.65,WIDTH*.25]
    elif n==6 and columns[0]=='Split':widths=[WIDTH*.17,WIDTH*.27,WIDTH*.17,WIDTH*.12,WIDTH*.13,WIDTH*.14]
    elif n==3:widths=[WIDTH*.28,WIDTH*.22,WIDTH*.50] if columns[1] in ['Status','Reload type'] else [WIDTH/n]*n
    elif n>=6:widths=[WIDTH*.29]+[WIDTH*.71/(n-1)]*(n-1)
    else:widths=[WIDTH/n]*n
    data=[[para(col,'TableHeadReport') for col in columns]]+[[para(value,'TableCellReport') for value in row] for row in rows]
    result=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    result.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#214F63')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F6F8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#D5DFE4')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    return result

for i,node in enumerate(nodes):
    kind=node['kind']
    if kind=='heading':
        if node['new_page'] and i:story.append(PageBreak())
        if node['level']==2:story.append(CondPageBreak(155))
        title=node['title'];p=para(title,'H1Report' if node['level']==1 else 'H2Report');p._report_heading=(node['level']-1,title,'section_'+str(i));story.append(p)
        md += ['', '#'*(node['level']+1)+' '+title, '']
    elif kind=='paragraph':
        story.append(para(node['text'],'TailReport' if node['text'].startswith(('Count calculation.','Remaining limitations.')) else 'BodyTextReport'))
        md += [node['text'],'']
    elif kind=='references':
        text=node['text'];story.append(para('Evidence reference: '+text,'EvidenceRefReport'));md += ['Evidence reference: '+text,'']
    elif kind=='code':
        location=node.get('notebook','Ocean_Microplastics_Cleaning_Simple.ipynb')
        caption=f'Selectable implementation code - {location}, cell {node["cell"]}, lines {node["lines"][0]}-{node["lines"][1]}'
        story += [para(caption,'CaptionReport'),code_flow(node['text'])]
        md += [caption,'','```python',node['text'],'```','']
    elif kind=='table':
        caption=f'Table {node["table_number"]}. {node["title"]}'
        story += [CondPageBreak(100),para(caption,'CaptionReport'),para('Source: '+'; '.join(node['sources']),'TableSourceReport'),make_table(node['columns'],node['rows']),Spacer(1,8)]
        md += [caption,'','| '+' | '.join(node['columns'])+' |','| '+' | '.join(['---']*len(node['columns']))+' |']
        md += ['| '+' | '.join(str(v).replace('|','\\|').replace('\n','<br>') for v in row)+' |' for row in node['rows']]
        md += ['', 'Source: '+'; '.join(node['sources']),'']
    elif kind=='evidence':
        path=REPORTS/node['asset'];size=PILImage.open(path).size
        w=WIDTH;h=w*size[1]/size[0]
        caption=f'Figure {node["figure_number"]}. Rendered code/output excerpt: {node["title"]}. Actual saved implementation and read-only CSV comparison; not a newly executed cleaning screenshot.'
        story += [KeepTogether([para(caption,'CaptionReport'),Image(str(path),width=w,height=h)]),Spacer(1,7)]
        md += [f'![{caption}]({node["asset"]})','',caption,'']
    elif kind=='evidence_index':
        for offset in range(0,len(evidence_index),12):
            part=evidence_index[offset:offset+12]
            story += [make_table(['Item','Evidence and source'],[[v['item'],v['title']+'\n'+v['source']+ ('\nImage: '+v['asset'] if v['asset'] else '')] for v in part]),Spacer(1,12)]
        md += ['| Item | Evidence and source |','| --- | --- |']
        md += ['| '+v['item']+' | '+v['title']+'; '+v['source']+('; '+v['asset'] if v['asset'] else '')+' |' for v in evidence_index]
        md.append('')

source_path=REPORTS/'Microplastics_Cleaning_Technical_Report.md'
source_path.write_text('\n'.join(md)+'\n',encoding='utf-8')
pd.DataFrame(evidence_index).to_csv(ASSETS/'evidence_index.csv',index=False)
(ASSETS/'report_content.json').write_text(json.dumps([{k:v for k,v in node.items()} for node in nodes],ensure_ascii=False,indent=2),encoding='utf-8')
(ASSETS/'input_sha256.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')
pdf_path=REPORTS/'Microplastics_Cleaning_Technical_Report.pdf'
ReportDoc(pdf_path).multiBuild(story)
changed=[path for path,old in protected.items() if digest(ROOT/path)!=old]
assert not changed, changed
print('Approved project files unchanged:',len(protected),flush=True)
print('PDF:',pdf_path,flush=True)
