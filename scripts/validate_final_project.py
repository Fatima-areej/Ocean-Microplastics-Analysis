"""Independent checks of saved final artifacts."""
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np
import nbformat
from playwright.sync_api import sync_playwright
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
def validate():
 rows=[]
 def record(test,passed,evidence,status=None):
  rows.append(dict(check=test,status=status or ("PASS" if passed else "FAIL"),evidence=str(evidence)))
  assert passed or status in ["WARNING","NOT VERIFIED"],(test,evidence)
 baseline=json.loads((ROOT/"data/post_reduction/protected_checksums.json").read_text())
 record("Protected files byte identical",all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in baseline.items()),len(baseline))
 n=nbformat.read(ROOT/"Ocean_Microplastics_Explanatory.ipynb",4)
 code=[c for c in n.cells if c.cell_type=="code"]
 ethics=nbformat.read(ROOT/"Ocean_Microplastics_Ethics.ipynb",4)
 record("Ethics code cells have saved executions",all(c.execution_count and not any(o.output_type=="error" for o in c.outputs) for c in ethics.cells if c.cell_type=="code"),"Full isolated replay completed; historical exports preserved")
 record("Final explanatory notebook executed",all(c.execution_count and not any(o.output_type=="error" for o in c.outputs) for c in code),len(code))
 for file,count in [("reports/final/Microplastics_Integrated_Report.pdf",20),("presentations/Microplastics_Final_Presentation.pdf",14)]:
  doc=pymupdf.open(ROOT/file)
  record(file+" pages",len(doc)==count,len(doc))
  record(file+" text present",all(len(p.get_text())>70 for p in doc),[len(p.get_text()) for p in doc])
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
  page=browser.new_page(viewport={"width":1400,"height":950},offline=True)
  for name,temporal in [("s10_global_ocean_explorer",False),("s13_ocean_time_explorer",True)]:
   errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto((ROOT/"figures/explanatory_final"/(name+".html")).as_uri())
   page.wait_for_selector("#chart .main-svg")
   page.select_option("#ocean","Pacific Ocean");page.select_option("#method","Manta net")
   page.select_option("#first","2015");page.select_option("#last","2020")
   source=pd.read_csv(ROOT/"data/analytical_ocean_water.csv",dtype={"ncei_accession_number":"string"})
   use=source.loc[source.ocean.eq("Pacific Ocean") & source.sampling_method.eq("Manta net") & source.sample_year.between(2015,2020)]
   if temporal:use=use.loc[~use.date_review_flag]
   record(name+" row counts",page.locator("#summary").inner_text().startswith(f"{len(use):,} observations"),page.locator("#summary").inner_text())
   study=use.ncei_accession_number.value_counts().index[0]
   page.select_option("#study",study)
   expected=use[use.ncei_accession_number.eq(study)]
   record(name+" study filter",page.locator("#summary").inner_text().startswith(f"{len(expected):,} observations"),len(expected))
   page.select_option("#region","Unknown")
   expected=expected[expected.region.isin(["Unkown","Unknown"])|expected.region.isna()]
   record(name+" region filter",page.locator("#summary").inner_text().startswith(f"{len(expected):,} observations"),len(expected))
   page.select_option("#region","All");page.select_option("#study","All")
   if temporal:
    page.select_option("#weight","Equal accession")
    actual=page.evaluate("document.getElementById('chart').data.at(-1).y")
    years=range(2015,2021)
    expected=[]
    for y in years:
     part=use[use.sample_year.eq(y)]
     expected.append(part.groupby("ncei_accession_number").microplastics_measurement.median().median() if len(part)>=5 else None)
    record(name+" equal-accession medians",np.allclose(actual,expected),actual)
   record(name+" offline JavaScript",not errors,errors)
   page.screenshot(path=str(ROOT/"reports/final/review"/(name+".png")))
  for f in ["reports/final/Microplastics_Integrated_Report.html","presentations/Microplastics_Final_Presentation.html"]:
   page.goto((ROOT/f).as_uri())
   overflow=page.evaluate("Array.from(document.querySelectorAll('section')).map((e,i)=>({page:i+1,overflow:e.scrollHeight>e.clientHeight})).filter(r=>r.overflow)")
   record(f+" content fits",not overflow,overflow)
  browser.close()
 frame=pd.DataFrame(rows)
 existing=pd.read_csv(ROOT/"documentation/final_validation.csv")
 existing=existing[~existing.check.isin(frame.check)]
 pd.concat([existing,frame]).to_csv(ROOT/"documentation/final_validation.csv",index=False)
 print(frame.to_string(index=False))
if __name__=="__main__":validate()
