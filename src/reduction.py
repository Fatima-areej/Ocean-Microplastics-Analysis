"""Reduce and transform the cleaned dataset.

Selects columns, splits the four marine settings, engineers features,
fits a PCA on ocean water and exports the analytical files.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import RobustScaler, StandardScaler

from src.cleaned_data import load_cleaned_csv

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
CLEANED_PATH = DATA_DIR / "ocean_microplastics_cleaned.csv"
SCHEMA_PATH = ROOT / "data" / "reference" / "csv_schema.json"
DICTIONARY_PATH = ROOT / "docs" / "analytical_data_dictionary.csv"

# Attribute / Feature Reduction (Schema Pruning)
COLUMN_GROUPS: dict[str, tuple[str, str, list[str]]] = {
    "identifier": (
        "KEEP_ALL",
        "Unique record key and study/accession identifiers for grouping and joins",
        ["sample_id", "ncei_accession_number", "short_reference"],
    ),
    "spatial_core": (
        "KEEP_ALL",
        "Core coordinates and macro-geography retained across settings",
        ["latitude", "longitude", "ocean", "region", "country"],
    ),
    "spatial_coastal": (
        "KEEP_COASTAL",
        "Retained for Beach and Nurdle Patrol, >99.7% unresolved/inapplicable in Ocean water",
        ["state", "beach_location"],
    ),
    "spatial_sparse_drop": (
        "DROP",
        "93.7% unresolved (Unkown) overall; too sparse for reliable analytical grouping",
        ["subregion"],
    ),
    "temporal_core": (
        "KEEP_ALL",
        "Full timestamp and calendar year/month for temporal transformation",
        ["sample_date", "sample_year", "sample_month"],
    ),
    "temporal_redundant_drop": (
        "DROP",
        "Redundant finer timestamp components when sample_date/year/month are retained",
        ["sample_day", "sample_time"],
    ),
    "setting_protocol_core": (
        "KEEP_ALL",
        "Measurement system, unit, and collection method",
        ["marine_setting", "unit", "sampling_method"],
    ),
    "protocol_mesh": (
        "KEEP_NON_NURDLE",
        "Sampling mesh size in mm, 100% NA in Nurdle Patrol",
        ["mesh_size_mm"],
    ),
    "protocol_water_depth": (
        "KEEP_WATER_ONLY",
        "Water sampling depth in m, 100% NA outside Ocean water",
        ["water_sample_depth_m"],
    ),
    "protocol_sediment_depth": (
        "KEEP_SEDIMENT_BEACH",
        "Sediment/sand sampling depth in m, 100% NA in Ocean water and Nurdle Patrol",
        ["sediment_sample_depth_m"],
    ),
    "protocol_bottom_depth": (
        "KEEP_SEDIMENT_ONLY",
        "Seafloor depth in m; 49.5% present in Ocean sediment, >=99.7% NA elsewhere",
        ["ocean_bottom_depth_m"],
    ),
    "protocol_effort": (
        "KEEP_NURDLE_ONLY",
        "Nurdle Patrol effort metrics, 100% NA outside Nurdle Patrol",
        ["volunteers_number", "collecting_time_min"],
    ),
    "protocol_id_sparse_drop": (
        "DROP",
        "Intra-study positional IDs (>=98% NA) not valid as continuous analytical features",
        ["transect_number", "sampling_point_on_beach"],
    ),
    "target_concentration": (
        "KEEP_NON_NURDLE",
        "Reported concentration, 100% NA in Nurdle Patrol",
        ["microplastics_measurement"],
    ),
    "target_nurdle": (
        "KEEP_NURDLE_ONLY",
        "Standardized nurdle count per 10 min, 100% NA outside Nurdle Patrol",
        ["standardized_nurdle_amount"],
    ),
    "target_class_safe": (
        "KEEP_ALL",
        "Verified, ambiguity-masked analysis class label",
        ["class_for_analysis"],
    ),
    "target_class_range_drop": (
        "DROP",
        "Redundant string range representation of class_for_analysis",
        ["class_range_for_analysis"],
    ),
    "eligibility_core": (
        "KEEP_ALL",
        "Guardrail flags governing numeric and class analytical eligibility",
        ["numeric_summary_eligible", "class_summary_eligible"],
    ),
    "eligibility_coastal": (
        "KEEP_COASTAL",
        "Named-beach eligibility flag; relevant to Beach and Nurdle Patrol",
        ["named_beach_summary_eligible"],
    ),
    "eligibility_effort": (
        "KEEP_NURDLE_ONLY",
        "Effort eligibility flag; relevant only to Nurdle Patrol",
        ["effort_summary_eligible"],
    ),
    "sensitivity_flags": (
        "KEEP_ALL",
        "Retained sensitivity flags for replicate, date-window, and outlier checks",
        ["possible_replicate_flag", "date_review_flag", "outlier_review_flag"],
    ),
    "provenance_text_drop": (
        "DROP",
        "Bibliographic/portal metadata text not used in numerical or statistical analysis",
        ["long_reference", "doi", "organization", "keywords", "ncei_accession_link"],
    ),
    "unsafe_class_drop": (
        "DROP",
        "Unmasked/raw source class fields superseded by class_for_analysis",
        [
            "concentration_class",
            "concentration_class_range",
            "source_concentration_class",
            "source_concentration_class_range",
            "classification_corrected_flag",
            "classification_status",
            "classification_review_flag",
            "classification_boundary_ambiguous_flag",
        ],
    ),
    "audit_status_drop": (
        "DROP",
        "Cleaning-provenance status columns (14) not needed for analysis",
        [
            "ocean_status",
            "region_status",
            "subregion_status",
            "country_status",
            "state_status",
            "beach_location_status",
            "collecting_time_min_status",
            "mesh_size_mm_status",
            "water_sample_depth_m_status",
            "sediment_sample_depth_m_status",
            "ocean_bottom_depth_m_status",
            "volunteers_number_status",
            "microplastics_measurement_status",
            "standardized_nurdle_amount_status",
        ],
    ),
    "audit_process_flags_drop": (
        "DROP",
        "Cleaning-process diagnostic flags superseded by eligibility flags",
        [
            "geography_inferred_flag",
            "geography_unknown_flag",
            "numeric_imputed_flag",
            "invalid_value_flag",
            "depth_review_flag",
            "outlier_assessment",
            "source_text_review_flag",
            "date_validation_status",
            "measurement_unit_review_flag",
            "numerical_source_review_flag",
        ],
    ),
}

SETTING_RULES: dict[str, set[str]] = {
    "master": {
        "KEEP_ALL",
        "KEEP_NON_NURDLE",
        "KEEP_NURDLE_ONLY",
        "KEEP_WATER_ONLY",
        "KEEP_SEDIMENT_BEACH",
        "KEEP_COASTAL",
    },
    "Ocean water": {"KEEP_ALL", "KEEP_NON_NURDLE", "KEEP_WATER_ONLY"},
    "Nurdle Patrol": {"KEEP_ALL", "KEEP_NURDLE_ONLY", "KEEP_COASTAL"},
    "Ocean sediment": {"KEEP_ALL", "KEEP_NON_NURDLE", "KEEP_SEDIMENT_BEACH", "KEEP_SEDIMENT_ONLY"},
    "Beach": {"KEEP_ALL", "KEEP_NON_NURDLE", "KEEP_SEDIMENT_BEACH", "KEEP_COASTAL"},
}


def build_column_decisions(all_columns: list[str]) -> pd.DataFrame:
    """Validate that all 75 cleaned columns are classified and return decision table."""
    col_to_meta: dict[str, tuple[str, str, str]] = {}
    for group_name, (action, rationale, cols) in COLUMN_GROUPS.items():
        for col in cols:
            if col in col_to_meta:
                raise ValueError(f"Duplicate column classification: {col}")
            col_to_meta[col] = (group_name, action, rationale)

    missing = set(all_columns) - set(col_to_meta)
    extra = set(col_to_meta) - set(all_columns)
    if missing or extra:
        raise ValueError(f"Column mismatch! missing={missing}, extra={extra}")

    rows = []
    for col in all_columns:
        group_name, action, rationale = col_to_meta[col]
        rows.append(
            {
                "column": col,
                "group": group_name,
                "action": action,
                "in_master_analytical": action in SETTING_RULES["master"],
                "in_ocean_water": action in SETTING_RULES["Ocean water"],
                "in_nurdle_patrol": action in SETTING_RULES["Nurdle Patrol"],
                "in_ocean_sediment": action in SETTING_RULES["Ocean sediment"],
                "in_beach": action in SETTING_RULES["Beach"],
                "rationale": rationale,
            }
        )
    return pd.DataFrame(rows)


def select_columns_for_scope(df: pd.DataFrame, scope: str) -> pd.DataFrame:
    """Return a copy of `df` pruned to columns approved for `scope`."""
    if scope not in SETTING_RULES:
        raise ValueError(f"Unknown scope: {scope}")
    allowed_actions = SETTING_RULES[scope]
    keep_cols: list[str] = []
    col_action = {
        col: action
        for _, (action, _, cols) in COLUMN_GROUPS.items()
        for col in cols
    }
    for col in df.columns:
        if col_action[col] in allowed_actions:
            keep_cols.append(col)
    return df[keep_cols].copy()


def choose_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return the keep or drop decision for every cleaned column."""
    return build_column_decisions(df.columns.tolist())


# Row Reduction & Coherent Subsetting
SETTINGS_ORDER = ["Ocean water", "Nurdle Patrol", "Ocean sediment", "Beach"]


def build_coherent_subsets(df: pd.DataFrame) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    """Filter eligible rows, split by marine_setting, and build study-month summary."""
    eligible_mask = df["numeric_summary_eligible"].fillna(False)
    master_reduced = select_columns_for_scope(df.loc[eligible_mask], "master")

    subsets: dict[str, pd.DataFrame] = {"master": master_reduced}
    reconciliation_rows: list[dict] = [
        {
            "scope": "master_analytical",
            "raw_rows": len(df),
            "excluded_rows": int((~eligible_mask).sum()),
            "exclusion_reason": "numeric_summary_eligible == False (487 unverified Beach unit conversions)",
            "retained_rows": len(master_reduced),
            "columns": master_reduced.shape[1],
            "class_eligible_rows": int(master_reduced["class_summary_eligible"].sum()),
            "effort_eligible_rows": int(master_reduced["effort_summary_eligible"].sum()),
            "possible_replicate_rows": int(master_reduced["possible_replicate_flag"].sum()),
            "date_review_rows": int(master_reduced["date_review_flag"].sum()),
            "outlier_review_rows": int(master_reduced["outlier_review_flag"].sum()),
        }
    ]

    for setting in SETTINGS_ORDER:
        in_setting = df["marine_setting"].eq(setting)
        raw_count = int(in_setting.sum())
        keep_mask = in_setting & eligible_mask
        sub_df = select_columns_for_scope(df.loc[keep_mask], setting)
        subsets[setting] = sub_df
        excluded = raw_count - len(sub_df)
        reason = (
            "numeric_summary_eligible == False (unverified source-to-portal unit conversion)"
            if excluded > 0
            else "None"
        )
        reconciliation_rows.append(
            {
                "scope": setting,
                "raw_rows": raw_count,
                "excluded_rows": excluded,
                "exclusion_reason": reason,
                "retained_rows": len(sub_df),
                "columns": sub_df.shape[1],
                "class_eligible_rows": int(sub_df["class_summary_eligible"].sum()),
                "effort_eligible_rows": (
                    int(sub_df["effort_summary_eligible"].sum())
                    if "effort_summary_eligible" in sub_df
                    else 0
                ),
                "possible_replicate_rows": int(sub_df["possible_replicate_flag"].sum()),
                "date_review_rows": int(sub_df["date_review_flag"].sum()),
                "outlier_review_rows": int(sub_df["outlier_review_flag"].sum()),
            }
        )

    # Study / Method / Year-Month aggregated summary to mitigate study-clustering bias
    agg_frames = []
    for setting in SETTINGS_ORDER:
        sub = subsets[setting].copy()
        target_col = "standardized_nurdle_amount" if setting == "Nurdle Patrol" else "microplastics_measurement"
        sub["_val"] = sub[target_col].astype(float)
        group_cols = [
            "marine_setting",
            "unit",
            "ncei_accession_number",
            "short_reference",
            "sampling_method",
            "sample_year",
            "sample_month",
        ]
        grouped = (
            sub.groupby(group_cols, dropna=False)
            .agg(
                n_obs=("sample_id", "count"),
                median_value=("_val", "median"),
                mean_value=("_val", "mean"),
                q25_value=("_val", lambda s: float(s.quantile(0.25))),
                q75_value=("_val", lambda s: float(s.quantile(0.75))),
                zero_count=("_val", lambda s: int((s == 0).sum())),
                median_latitude=("latitude", "median"),
                median_longitude=("longitude", "median"),
            )
            .reset_index()
        )
        grouped["iqr_value"] = grouped["q75_value"] - grouped["q25_value"]
        agg_frames.append(grouped)

    study_monthly_summary = pd.concat(agg_frames, ignore_index=True)
    reconciliation_df = pd.DataFrame(reconciliation_rows)
    return subsets, study_monthly_summary, reconciliation_df


def build_subsets(df: pd.DataFrame) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    """Split eligible rows by setting and save the monthly summary of each study."""
    subsets, monthly, reconciliation = build_coherent_subsets(df)
    monthly.to_csv(DATA_DIR / "analytical_study_monthly_summary.csv", index=False)
    return subsets, monthly, reconciliation


# Data Transformation & Feature Engineering
CLASS_ORDINAL_MAP = {
    "Very Low": 1,
    "Low": 2,
    "Medium": 3,
    "High": 4,
    "Very High": 5,
}


def _assign_depth_zone(depth: pd.Series) -> pd.Series:
    zones = pd.Series(pd.NA, index=depth.index, dtype="string")
    valid = depth.notna()
    d = depth.loc[valid].astype(float)
    z = np.where(d == 0.0, "surface", np.where(d <= 200.0, "epipelagic", "mesopelagic_or_deeper"))
    zones.loc[valid] = z
    return zones


def transform_common_features(df: pd.DataFrame) -> pd.DataFrame:
    """Apply non-pooling domain, temporal, ordinal, and log1p transformations."""
    out = df.copy()

    # Validate and ordinal-encode safe analysis class
    observed_classes = set(out["class_for_analysis"].dropna().unique())
    unmapped = observed_classes - set(CLASS_ORDINAL_MAP)
    if unmapped:
        raise ValueError(f"Unmapped class_for_analysis labels: {unmapped}")
    out["class_ordinal"] = out["class_for_analysis"].map(CLASS_ORDINAL_MAP).astype("Int64")

    # Cyclical month encoding and decade bin
    month_float = out["sample_month"].astype(float)
    out["sample_month_sin"] = np.sin(2.0 * np.pi * month_float / 12.0)
    out["sample_month_cos"] = np.cos(2.0 * np.pi * month_float / 12.0)
    out["sample_decade"] = ((out["sample_year"] // 10) * 10).astype("Int64")

    # Explicit geography resolution flags (never treat 'Unkown' as valid)
    out["ocean_known"] = out["ocean"].notna() & out["ocean"].ne("Unkown")
    out["country_known"] = out["country"].notna() & out["country"].ne("Unkown")

    # Log1p transforms for skewed non-negative numeric measurements & protocols
    if "microplastics_measurement" in out:
        vals = out["microplastics_measurement"].astype(float)
        out["log1p_microplastics_measurement"] = np.log1p(vals)
        out["is_zero_measurement"] = vals.eq(0.0).astype("boolean")
    if "standardized_nurdle_amount" in out:
        nvals = out["standardized_nurdle_amount"].astype(float)
        out["log1p_standardized_nurdle_amount"] = np.log1p(nvals)
        if "is_zero_measurement" not in out:
            out["is_zero_measurement"] = nvals.eq(0.0).astype("boolean")
        else:
            nurdle_mask = out["marine_setting"].eq("Nurdle Patrol")
            out.loc[nurdle_mask, "is_zero_measurement"] = nvals.loc[nurdle_mask].eq(0.0).astype("boolean")

    for proto_col in ["mesh_size_mm", "water_sample_depth_m", "sediment_sample_depth_m"]:
        if proto_col in out:
            out[f"log1p_{proto_col}"] = np.log1p(out[proto_col].astype(float))

    if "water_sample_depth_m" in out:
        out["depth_zone"] = _assign_depth_zone(out["water_sample_depth_m"])

    # Nurdle Patrol effort-normalized rate (strictly guarded by effort_summary_eligible)
    if {"standardized_nurdle_amount", "volunteers_number", "collecting_time_min", "effort_summary_eligible"}.issubset(out):
        eff_mask = out["effort_summary_eligible"].fillna(False)
        rate = pd.Series(np.nan, index=out.index, dtype="float64")
        denom = out.loc[eff_mask, "volunteers_number"].astype(float) * out.loc[eff_mask, "collecting_time_min"].astype(float)
        rate.loc[eff_mask] = out.loc[eff_mask, "standardized_nurdle_amount"].astype(float) / denom
        out["nurdles_per_volunteer_min"] = rate.astype("Float64")
        out["log1p_nurdles_per_volunteer_min"] = np.log1p(rate).astype("Float64")

    return out


def apply_within_setting_scaling(
    subsets: dict[str, pd.DataFrame],
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """Transform all scopes and fit StandardScaler/RobustScaler within each setting only."""
    transformed: dict[str, pd.DataFrame] = {"master": transform_common_features(subsets["master"])}
    scaling_rows: list[dict] = []

    for setting in SETTINGS_ORDER:
        sub = transform_common_features(subsets[setting])
        raw_col = "standardized_nurdle_amount" if setting == "Nurdle Patrol" else "microplastics_measurement"
        log_col = f"log1p_{raw_col}"

        valid = sub[log_col].notna()
        x = sub.loc[valid, [log_col]].astype(float).to_numpy()

        std_scaler = StandardScaler()
        rob_scaler = RobustScaler()
        z_vals = std_scaler.fit_transform(x).ravel()
        r_vals = rob_scaler.fit_transform(x).ravel()

        sub[f"z_{log_col}"] = pd.Series(np.nan, index=sub.index, dtype="Float64")
        sub[f"robust_{log_col}"] = pd.Series(np.nan, index=sub.index, dtype="Float64")
        sub.loc[valid, f"z_{log_col}"] = z_vals
        sub.loc[valid, f"robust_{log_col}"] = r_vals
        transformed[setting] = sub

        raw_series = sub.loc[valid, raw_col].astype(float)
        log_series = sub.loc[valid, log_col].astype(float)
        scaling_rows.append(
            {
                "setting": setting,
                "target_column": raw_col,
                "log_column": log_col,
                "n_scaled": int(valid.sum()),
                "raw_skew": round(float(raw_series.skew()), 4),
                "log1p_skew": round(float(log_series.skew()), 4),
                "std_mean": round(float(std_scaler.mean_[0]), 6),
                "std_scale": round(float(std_scaler.scale_[0]), 6),
                "robust_median": round(float(rob_scaler.center_[0]), 6),
                "robust_iqr": round(float(rob_scaler.scale_[0]), 6),
            }
        )

    return transformed, pd.DataFrame(scaling_rows)


# Coherent Dimensionality Reduction (Subset PCA on Ocean water)
OCEAN_WATER_PCA_FEATURES = [
    "latitude",
    "longitude",
    "log1p_mesh_size_mm",
    "log1p_water_sample_depth_m",
    "sample_year",
    "sample_month_sin",
    "sample_month_cos",
    "log1p_microplastics_measurement",
]


def run_ocean_water_pca(
    ocean_water_df: pd.DataFrame,
    n_attach: int = 3,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Fit PCA on complete-case, standardized Ocean water features and attach PC1..PC3."""
    out = ocean_water_df.copy()
    complete_mask = out[OCEAN_WATER_PCA_FEATURES].notna().all(axis=1)
    x_raw = out.loc[complete_mask, OCEAN_WATER_PCA_FEATURES].astype(float).to_numpy()

    if np.any(np.std(x_raw, axis=0) == 0):
        raise ValueError("PCA input contains a constant feature")

    scaler = StandardScaler()
    x_scaled = scaler.fit_transform(x_raw)

    pca = PCA(n_components=len(OCEAN_WATER_PCA_FEATURES), random_state=42)
    scores = pca.fit_transform(x_scaled)

    for idx in range(1, n_attach + 1):
        col = f"pca_pc{idx}"
        out[col] = pd.Series(np.nan, index=out.index, dtype="Float64")
        out.loc[complete_mask, col] = scores[:, idx - 1]
    out["pca_included"] = complete_mask.astype("boolean")

    variance_df = pd.DataFrame(
        {
            "component": [f"PC{i}" for i in range(1, len(OCEAN_WATER_PCA_FEATURES) + 1)],
            "n_complete_cases": int(complete_mask.sum()),
            "eigenvalue": np.round(pca.explained_variance_, 6),
            "explained_variance_ratio": np.round(pca.explained_variance_ratio_, 6),
            "cumulative_variance_ratio": np.round(np.cumsum(pca.explained_variance_ratio_), 6),
        }
    )

    loadings_df = pd.DataFrame(
        pca.components_.T,
        index=OCEAN_WATER_PCA_FEATURES,
        columns=[f"PC{i}" for i in range(1, len(OCEAN_WATER_PCA_FEATURES) + 1)],
    ).reset_index(names="feature")

    return out, variance_df, loadings_df


def plot_pca(variance_df: pd.DataFrame, loadings_df: pd.DataFrame) -> plt.Figure:
    """Show the variance of each component and the loadings of the first two."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    share = variance_df["explained_variance_ratio"] * 100
    bars = axes[0].bar(variance_df["component"], share, color=["#0072B2"] * 3 + ["#AAAAAA"] * (len(share) - 3))
    axes[0].bar_label(bars, [f"{v:.1f}%" for v in share], padding=2)
    axes[0].set(ylabel="Variance explained (%)", title="The first three components are kept")
    y = np.arange(len(loadings_df))
    axes[1].barh(y + 0.18, loadings_df["PC1"], height=0.36, color="#0072B2", label="PC1")
    axes[1].barh(y - 0.18, loadings_df["PC2"], height=0.36, color="#E69F00", label="PC2")
    axes[1].set_yticks(y, loadings_df["feature"].str.replace("log1p_", "log ").str.replace("_", " "))
    axes[1].axvline(0, color="black", linewidth=0.8)
    axes[1].set(xlabel="Loading", title="What each component is made of")
    axes[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


# Export, Automated Validation, Data Dictionary & Visual Evidence
ANALYTICAL_FILENAMES: dict[str, str] = {
    "master": "ocean_microplastics_analytical.csv",
    "Ocean water": "analytical_ocean_water.csv",
    "Nurdle Patrol": "analytical_nurdle_patrol.csv",
    "Ocean sediment": "analytical_ocean_sediment.csv",
    "Beach": "analytical_beach.csv",
}

EXPECTED_UNITS: dict[str, str] = {
    "Ocean water": "pieces/m3",
    "Nurdle Patrol": "pieces/10 min",
    "Ocean sediment": "pieces/kg dry weight",
    "Beach": "pieces/m3",
}


def plot_skewness(scaling_df: pd.DataFrame) -> plt.Figure:
    """Compare skewness before and after the log transform."""
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(scaling_df))
    for offset, column, color, label in [(-0.2, "raw_skew", "#E69F00", "Before the log transform"),
                                         (0.2, "log1p_skew", "#0072B2", "After the log transform")]:
        bars = ax.bar(x + offset, scaling_df[column], width=0.4, color=color, label=label)
        ax.bar_label(bars, [f"{v:.1f}".replace("-", "\u2212") for v in scaling_df[column]], padding=3)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x, scaling_df["setting"])
    ax.set(ylabel="Skewness (0 means balanced)", title="The log transform removes most of the skew")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def build_analytical_data_dictionary(
    subsets: dict[str, pd.DataFrame],
    decisions_df: pd.DataFrame,
) -> pd.DataFrame:
    """Document every column present in the analytical outputs."""
    base_cols = set(decisions_df["column"])
    all_cols: list[str] = []
    for key in ["master", *SETTINGS_ORDER]:
        for c in subsets[key].columns:
            if c not in all_cols:
                all_cols.append(c)

    engineered_notes = {
        "class_ordinal": "Ordinal integer encoding of class_for_analysis (1=Very Low .. 5=Very High; <NA> if ineligible)",
        "sample_month_sin": "Cyclical sine transform of sample_month: sin(2*pi*month/12)",
        "sample_month_cos": "Cyclical cosine transform of sample_month: cos(2*pi*month/12)",
        "sample_decade": "Calendar decade bin: (sample_year // 10) * 10",
        "ocean_known": "Boolean: True when ocean is resolved (not NA and not 'Unkown')",
        "country_known": "Boolean: True when country is resolved (not NA and not 'Unkown')",
        "log1p_microplastics_measurement": "log(1 + microplastics_measurement)",
        "log1p_standardized_nurdle_amount": "log(1 + standardized_nurdle_amount)",
        "is_zero_measurement": "Boolean: True when target measurement equals 0.0",
        "log1p_mesh_size_mm": "log(1 + mesh_size_mm)",
        "log1p_water_sample_depth_m": "log(1 + water_sample_depth_m)",
        "log1p_sediment_sample_depth_m": "log(1 + sediment_sample_depth_m)",
        "depth_zone": "Ocean water depth band: surface (0 m), epipelagic (<=200 m), mesopelagic_or_deeper (>200 m)",
        "nurdles_per_volunteer_min": "standardized_nurdle_amount / (volunteers_number * collecting_time_min) where effort_summary_eligible",
        "log1p_nurdles_per_volunteer_min": "log(1 + nurdles_per_volunteer_min)",
        "z_log1p_microplastics_measurement": "Within-setting StandardScaler z-score of log1p_microplastics_measurement",
        "robust_log1p_microplastics_measurement": "Within-setting RobustScaler score of log1p_microplastics_measurement",
        "z_log1p_standardized_nurdle_amount": "Within-setting StandardScaler z-score of log1p_standardized_nurdle_amount",
        "robust_log1p_standardized_nurdle_amount": "Within-setting RobustScaler score of log1p_standardized_nurdle_amount",
        "pca_pc1": "First principal component score (Ocean water complete-case subset)",
        "pca_pc2": "Second principal component score (Ocean water complete-case subset)",
        "pca_pc3": "Third principal component score (Ocean water complete-case subset)",
        "pca_included": "Boolean: True for the 16,934 complete-case Ocean water rows included in PCA",
    }

    rows = []
    for col in all_cols:
        origin = "retained_from_cleaned" if col in base_cols else "engineered_or_transformed"
        dtype_str = str(
            next(subsets[k][col].dtype for k in ["master", *SETTINGS_ORDER] if col in subsets[k])
        )
        rows.append(
            {
                "column": col,
                "origin": origin,
                "dtype": dtype_str,
                "in_master": col in subsets["master"],
                "in_ocean_water": col in subsets["Ocean water"],
                "in_nurdle_patrol": col in subsets["Nurdle Patrol"],
                "in_ocean_sediment": col in subsets["Ocean sediment"],
                "in_beach": col in subsets["Beach"],
                "description": engineered_notes.get(col, "Retained cleaned column (see data_dictionary.csv)"),
            }
        )
    return pd.DataFrame(rows)


def validate_analytical_outputs(
    subsets: dict[str, pd.DataFrame],
    data_dir: Path = DATA_DIR,
) -> pd.DataFrame:
    """Run deterministic integrity & safeguard checks on exported analytical CSVs."""
    checks: list[dict] = []

    def add_check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    master_disk = pd.read_csv(data_dir / ANALYTICAL_FILENAMES["master"], dtype={"sample_id": "string", "ncei_accession_number": "string"})
    setting_sum = 0
    for setting in SETTINGS_ORDER:
        sub_disk = pd.read_csv(
            data_dir / ANALYTICAL_FILENAMES[setting],
            dtype={"sample_id": "string", "ncei_accession_number": "string"},
        )
        setting_sum += len(sub_disk)
        add_check(
            f"{setting}: single setting & unit",
            sub_disk["marine_setting"].nunique() == 1
            and sub_disk["marine_setting"].iloc[0] == setting
            and sub_disk["unit"].nunique() == 1
            and sub_disk["unit"].iloc[0] == EXPECTED_UNITS[setting],
            f"rows={len(sub_disk)}, unit={sub_disk['unit'].iloc[0]}",
        )
        add_check(
            f"{setting}: unique non-null sample_id",
            bool(sub_disk["sample_id"].is_unique and sub_disk["sample_id"].notna().all()),
            f"unique={sub_disk['sample_id'].nunique()}",
        )
        add_check(
            f"{setting}: all rows numeric_summary_eligible",
            bool(sub_disk["numeric_summary_eligible"].eq(True).all()),
            f"eligible={int(sub_disk['numeric_summary_eligible'].sum())}/{len(sub_disk)}",
        )
        # Check no Inf/-Inf in numeric columns
        num_cols = sub_disk.select_dtypes(include=[np.number]).columns
        has_inf = bool(np.isinf(sub_disk[num_cols].to_numpy(dtype=float, na_value=0.0)).any())
        add_check(f"{setting}: zero Inf/-Inf in numeric columns", not has_inf, f"numeric_cols={len(num_cols)}")

    add_check(
        "Row reconciliation: sum(settings) == master == 28,588",
        setting_sum == len(master_disk) == 28588,
        f"sum_settings={setting_sum}, master={len(master_disk)}",
    )
    add_check(
        "Class masking: class_for_analysis is NA when class_summary_eligible == False",
        bool(master_disk.loc[~master_disk["class_summary_eligible"], "class_for_analysis"].isna().all()),
        f"ineligible_rows={int((~master_disk['class_summary_eligible']).sum())}",
    )

    np_disk = pd.read_csv(data_dir / ANALYTICAL_FILENAMES["Nurdle Patrol"], dtype={"sample_id": "string"})
    eff_false = np_disk.loc[~np_disk["effort_summary_eligible"], "nurdles_per_volunteer_min"]
    add_check(
        "Nurdle Patrol effort guard: invalid-duration rows have NA rate",
        bool(eff_false.isna().all()),
        f"guarded_rows={len(eff_false)}",
    )

    ow_disk = pd.read_csv(data_dir / ANALYTICAL_FILENAMES["Ocean water"], dtype={"sample_id": "string"})
    pca_ok = bool(ow_disk.loc[ow_disk["pca_included"], ["pca_pc1", "pca_pc2", "pca_pc3"]].notna().all().all())
    add_check(
        "Ocean water PCA: zero NA in PC1..PC3 for pca_included == True",
        pca_ok,
        f"pca_included={int(ow_disk['pca_included'].sum())}",
    )

    res = pd.DataFrame(checks)
    if (res["status"] != "PASS").any():
        failed = res.loc[res["status"] != "PASS"]
        raise AssertionError(f"Analytical validation failed:\n{failed}")
    return res


def export_datasets(
    subsets: dict[str, pd.DataFrame], decisions_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Save the analytical files and their dictionary, then validate them from disk."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for scope, filename in ANALYTICAL_FILENAMES.items():
        subsets[scope].to_csv(DATA_DIR / filename, index=False)
    dictionary = build_analytical_data_dictionary(subsets, decisions_df)
    dictionary.to_csv(DICTIONARY_PATH, index=False)
    return dictionary, validate_analytical_outputs(subsets, DATA_DIR)
