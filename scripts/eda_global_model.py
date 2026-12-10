"""Exploratory within-protocol regression and explicit support diagnostics."""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from scripts.eda_global import STUDY, VALUE


def fit_within_study(water):
    keys = [STUDY, "ocean", "sampling_method"]
    required = keys + [VALUE, "coast_km", "mesh_size_mm", "water_sample_depth_m",
                       "sample_year", "sample_month", "latitude", "longitude"]
    complete = water.dropna(subset=required).copy()
    group_size = complete.groupby(keys)[VALUE].transform("size")
    complete = complete.loc[group_size.ge(10)].copy()
    counts = complete[STUDY].value_counts()
    n, clusters = len(complete), len(counts)
    diagnostics = [("date-eligible input", len(water)), ("analysis rows", n),
                   ("excluded missing fields or small groups", len(water) - n),
                   ("distinct accession clusters", clusters),
                   ("dominant accession share", counts.iloc[0]/n if n else np.nan),
                   ("response", "log10(1 + concentration / 0.001 pieces/m³)"),
                   ("estimand", "within accession × ocean × method, cluster at accession"),
                   ("ocean and method effect", "absorbed by fixed groups; separate basin effect not identified")]
    columns = ["term", "coefficient", "ci_low", "ci_high", "varying_accessions", "vif"]
    missing = water[required].isna().sum()
    diagnostics.extend((f"missing {field}", int(count)) for field,count in missing.items())
    if n < 300 or clusters < 15:
        diagnostics.append(("fit status", "insufficient clustered complete-case support"))
        return pd.DataFrame(columns=columns), pd.DataFrame(diagnostics,columns=["diagnostic","value"])

    complete["response"] = np.log10(1 + complete[VALUE] / .001)
    complete["coast"] = np.log10(1 + complete.coast_km)
    complete["sample_depth"] = np.log10(1 + complete.water_sample_depth_m)
    complete["mesh"] = np.log10(complete.mesh_size_mm)
    complete["year_per_decade"] = complete.sample_year / 10
    complete["latitude_per_10deg"] = complete.latitude / 10
    radians = np.radians(complete.longitude)
    complete["longitude_sin"], complete["longitude_cos"] = np.sin(radians), np.cos(radians)
    phase = 2*np.pi*((complete.sample_month-1) + 6*complete.latitude.lt(0))/12
    complete["annual_cycle_sin"], complete["annual_cycle_cos"] = np.sin(phase), np.cos(phase)
    terms = ["coast","sample_depth","mesh","year_per_decade","latitude_per_10deg",
             "longitude_sin","longitude_cos","annual_cycle_sin","annual_cycle_cos"]
    within = complete[terms + ["response"]] - complete.groupby(keys)[terms + ["response"]].transform("mean")
    varying = {term: int(complete.loc[within[term].abs().gt(1e-8),STUDY].nunique()) for term in terms}
    keep = [term for term in terms if varying[term] >= 10]
    diagnostics.extend((f"{term} varying accessions", count) for term,count in varying.items())
    diagnostics.append(("excluded terms", ", ".join(t for t in terms if t not in keep) or "none"))
    x = within[keep]
    if not keep or np.linalg.matrix_rank(x.to_numpy()) != len(keep):
        diagnostics.append(("fit status","insufficient within-group variation or rank"))
        return pd.DataFrame(columns=columns), pd.DataFrame(diagnostics,columns=["diagnostic","value"])
    fitted = sm.OLS(within.response, x).fit(cov_type="cluster", cov_kwds={"groups":complete[STUDY]}, use_t=True)
    interval = fitted.conf_int()
    vif = {}
    for term in keep:
        others = x.drop(columns=term)
        r2 = sm.OLS(x[term],others).fit().rsquared if len(others.columns) else 0
        vif[term] = 1 / max(1-r2,1e-12)
    largest = counts.index[0]
    drop = complete[STUDY].ne(largest)
    sensitivity = sm.OLS(within.loc[drop,"response"], x.loc[drop]).fit()
    coefficients = pd.DataFrame({"term":keep,"coefficient":fitted.params.to_numpy(),
        "ci_low":interval[0].to_numpy(),"ci_high":interval[1].to_numpy(),
        "varying_accessions":[varying[t] for t in keep],"vif":[vif[t] for t in keep],
        "coefficient_without_largest_accession":sensitivity.params.to_numpy()})
    diagnostics.extend([("fit status","exploratory association"),
        ("within-group uncentered R²",fitted.rsquared),
        ("standardized design condition number",np.linalg.cond(x/x.std())),
        ("residual skew",fitted.resid.skew()),("residual excess kurtosis",fitted.resid.kurt()),
        ("median residual abs",fitted.resid.abs().median()),
        ("residual abs vs fitted rank association",fitted.resid.abs().corr(fitted.fittedvalues,method="spearman")),
        ("removed accession in sensitivity",largest),
        ("interpretation","period, route, place and instrument can still co-vary within a study; cluster intervals are descriptive")])
    return coefficients, pd.DataFrame(diagnostics,columns=["diagnostic","value"])
