"""Refresh compact authoritative source evidence; normal notebook runs are offline."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
import requests
import pandas as pd
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'reference_data/source_verification/cleaning_review_sources.json'

def inspect_accession(accession):
    url = 'https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:' + accession.zfill(7)
    result = {'accession': accession, 'url': url, 'retrieved': '2026-12-05'}
    try:
        response = requests.get(url, timeout=25)
        response.raise_for_status()
        response.encoding = 'utf-8'
        text = BeautifulSoup(response.text, 'html.parser').get_text(' ', strip=True)
        period = re.search(r'Time Period\s+(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})', text)
        result.update(status='verified_metadata' if period else 'period_not_found',
                      start=period[1] if period else None, end=period[2] if period else None,
                      description=text[text.find('Preview graphic') + 15:text.find('Preview graphic') + 2815])
    except Exception as error:
        result.update(status='unavailable', start=None, end=None, limitation=str(error))
    return result

if __name__ == '__main__':
    raw = pd.read_csv(ROOT / 'data/original_data.csv', dtype='string', keep_default_na=False)
    accessions = sorted(raw['NCEI Accession Number'].unique())
    with ThreadPoolExecutor(max_workers=10) as workers:
        evidence = list(workers.map(inspect_accession, accessions))
    authors = []
    for doi in ['10.1038/s41598-021-85939-3', '10.1007/s11270-021-05323-9']:
        url = 'https://api.crossref.org/works/' + doi
        response = requests.get(url, timeout=25)
        response.raise_for_status()
        work = response.json()['message']
        authors.append({'doi': doi, 'url': url, 'authors': work['author'], 'title': work['title'], 'retrieved': '2026-12-05'})
    CACHE.write_text(json.dumps({'study_metadata': evidence, 'publisher_deposited_authors': authors}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(pd.Series([row['status'] for row in evidence]).value_counts().to_string())
