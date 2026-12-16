"""Load the cleaned dataset with explicit types and safety checks."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

UNITS = {'Ocean water': 'pieces/m3', 'Beach': 'pieces/m3',
         'Ocean sediment': 'pieces/kg dry weight', 'Nurdle Patrol': 'pieces/10 min'}


def load_cleaned_csv(path, schema_path, *, allow_subset=False):
    """Read a cleaned CSV, apply the declared types and reject inconsistent rows."""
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
