from pathlib import Path
import json,hashlib,nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parents[1]
hash_source=hashlib.sha256((root/'data/original_data.csv').read_bytes()).hexdigest()
results=[]
for run in [1,2]:
    print(f'Fresh fixed-pipeline run {run}',flush=True)
    n=nbformat.read(root/'Ocean_Microplastics_Cleaning_Simple.ipynb',as_version=4)
    for cell in n.cells:
        if cell.cell_type=='code':cell.outputs=[];cell.execution_count=None
    try:
        NotebookClient(n,timeout=1200,resources={'metadata':{'path':str(root)}}).execute()
    except Exception:
        nbformat.write(n,root/'Ocean_Microplastics_Cleaning_Simple.ipynb');raise
    nbformat.write(n,root/'Ocean_Microplastics_Cleaning_Simple.ipynb')
    nbformat.write(n,root/'Ocean_Microplastics_Cleaning.ipynb')
    files=sorted(p for folder in ['audit','documentation','data','reference_data','evidence/before_after_tables'] for p in (root/folder).glob('*.csv'))
    results.append({str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    print(f'Run {run}: {len(files)} reproducibility hashes',flush=True)
assert results[0]==results[1]
assert hashlib.sha256((root/'data/original_data.csv').read_bytes()).hexdigest()==hash_source
(root/'documentation/reproducibility.json').write_text(json.dumps({'fresh_kernel_runs':2,'identical_csv_artifacts':True,'source_unchanged':True,'all_code_cells_executed':True,'source_sha256':hash_source,'csv_sha256':results[-1]},indent=2))
print('Reproducibility and source preservation verified.',flush=True)
