"""Explicit CSV schema and guarded row selection; no data reduction."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

UNITS = {'Ocean water': 'pieces/m3', 'Beach': 'pieces/m3',
         'Ocean sediment': 'pieces/kg dry weight', 'Nurdle Patrol': 'pieces/10 min'}
PROTOCOL_FIELDS = ['mesh_size_mm', 'water_sample_depth_m', 'sediment_sample_depth_m']

def save_schema(frame, path):
    columns = []
    for name in frame:
        dtype = frame[name].dtype
        kind = ('datetime64[ns]' if name == 'sample_date' else
                'boolean' if pd.api.types.is_bool_dtype(dtype) else
                'Int64' if pd.api.types.is_integer_dtype(dtype) else
                'Float64' if pd.api.types.is_float_dtype(dtype) else 'string')
        columns.append({'name': name, 'dtype': kind})
    schema = {'unknown_geography_marker': 'Unkown', 'timestamp_format': '%Y-%m-%d %H:%M:%S',
              'timezone': None, 'numeric_missing': '', 'columns': columns}
    Path(path).write_text(json.dumps(schema, indent=2), encoding='utf-8')

def load_cleaned_csv(path, schema_path, *, allow_subset=False):
    schema = json.loads(Path(schema_path).read_text(encoding='utf-8'))
    frame = pd.read_csv(path, dtype='string', keep_default_na=False)
    expected = [item['name'] for item in schema['columns']]
    valid_columns = (frame.columns.tolist() == expected if not allow_subset else
                     'sample_id' in frame and set(frame.columns).issubset(expected))
    if not valid_columns or any(c.startswith('Unnamed:') for c in frame):
        raise ValueError('CSV columns do not match the declared schema')
    for item in schema['columns']:
        name, dtype = item['name'], item['dtype']
        if name not in frame:
            continue
        values = frame[name]
        if dtype == 'datetime64[ns]':
            frame[name] = pd.to_datetime(values, format=schema['timestamp_format'], errors='raise')
            if frame[name].dt.tz is not None:
                raise ValueError('Source timestamps must remain timezone-naive')
        elif dtype == 'boolean':
            if not values.isin(['True', 'False']).all():
                raise ValueError(f'Invalid boolean token in {name}')
            frame[name] = values.map({'True': True, 'False': False}).astype('boolean')
        elif dtype in ['Float64', 'Int64']:
            if dtype == 'Float64':
                parsed = values.map(lambda v: float(v) if v else np.nan)
                if not np.isfinite(parsed.dropna()).all():
                    raise ValueError(f'Nonfinite value in {name}')
                frame[name] = parsed.astype(dtype)
            else:
                frame[name] = pd.to_numeric(values.mask(values.eq('')), errors='raise').astype(dtype)
        elif name not in ['sample_id', 'ncei_accession_number']:
            frame[name] = values.mask(values.eq('')).astype('string')
    if not frame.sample_id.is_unique or frame.sample_id.isna().any() or frame.sample_id.eq('').any():
        raise ValueError('sample_id must be complete and unique')
    if {'unit', 'marine_setting'}.issubset(frame) and not frame.unit.eq(frame.marine_setting.map(UNITS)).all():
        raise ValueError('Setting and measurement unit disagree')
    if {'measurement_unit_review_flag', 'numeric_summary_eligible', 'class_summary_eligible'}.issubset(frame):
        flagged = frame.measurement_unit_review_flag
        if frame.loc[flagged, ['numeric_summary_eligible', 'class_summary_eligible']].any().any():
            raise ValueError('Unverified source-unit conversions cannot be summary-eligible')
    if {'classification_review_flag', 'class_for_analysis'}.issubset(frame):
        if frame.loc[frame.classification_review_flag, 'class_for_analysis'].notna().any():
            raise ValueError('Unresolved classifications must be withheld from analysis')
    return frame

def analysis_rows(frame, *, marine_setting, unit, sampling_method,
                  accession_number, short_reference, purpose, protocol):
    """Select eligible rows for one explicit setting/study/protocol; never aggregate."""
    if UNITS.get(marine_setting) != unit:
        raise ValueError('Select the unit belonging to the requested setting')
    if set(protocol) != set(PROTOCOL_FIELDS):
        raise ValueError('Specify mesh, water depth and sediment depth; None selects unreported/inapplicable')
    filters = {'marine_setting': marine_setting, 'unit': unit, 'sampling_method': sampling_method,
               'ncei_accession_number': str(accession_number), 'short_reference': short_reference}
    mask = pd.Series(True, index=frame.index)
    for field, value in filters.items():
        mask &= frame[field].eq(value).fillna(False)
    for field, value in protocol.items():
        mask &= frame[field].isna() if value is None else frame[field].eq(value).fillna(False)
    flags = {'numeric': 'numeric_summary_eligible', 'class': 'class_summary_eligible',
             'named_beach': 'named_beach_summary_eligible', 'effort': 'effort_summary_eligible'}
    if purpose not in flags:
        raise ValueError('purpose must be numeric, class, named_beach or effort')
    mask &= frame[flags[purpose]].fillna(False)
    return frame.loc[mask].copy()
