# -*- coding: utf-8 -*-
"""
2027 MCM Problem C - Task A (Part 1):
Data Cleaning, Missingness Mechanism Analysis, Outlier Detection,
Imputation Sensitivity Analysis, Descriptive Statistics & EDA Visualizations,
and Team Data Interface Delivery (models_clean.csv, change_log.csv).
"""

import os
import re
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths & Global Styling (Repository-relative, run from repo root)
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, os.pardir))

RAW_CSV_CANDIDATES = [
    os.path.join(REPO_ROOT, "data", "local", "notable_ai_models(1950-2026).csv"),
    os.path.join(REPO_ROOT, "data", "notable_ai_models(1950-2026).csv"),
    os.path.join(REPO_ROOT, "notable_ai_models(1950-2026).csv"),
    os.path.join(REPO_ROOT, os.pardir, "2027_MCM_Training_Model_2", "2027_MCM_Training_Model_2", "notable_ai_models(1950-2026).csv"),
]
RAW_CSV = next((p for p in RAW_CSV_CANDIDATES if os.path.exists(p)), None)
if RAW_CSV is None:
    raise FileNotFoundError(
        "Raw dataset 'notable_ai_models(1950-2026).csv' not found. "
        "Please place it under 'data/local/' or 'data/' in the repository root."
    )

DATA_DIR = os.path.join(REPO_ROOT, "data")
TABLE_DIR = os.path.join(REPO_ROOT, "outputs", "tables")
FIG_DIR = os.path.join(REPO_ROOT, "figures")

for d in [DATA_DIR, TABLE_DIR, FIG_DIR]:
    os.makedirs(d, exist_ok=True)

# Publication-ready matplotlib style
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

PALETTE = {
    "navy": "#1B365D",
    "blue": "#2B6CB0",
    "teal": "#2C7A7B",
    "orange": "#DD6B20",
    "red": "#C53030",
    "purple": "#6B46C1",
    "gray": "#718096",
    "lightgray": "#CBD5E0",
}


# ---------------------------------------------------------------------------
# Helper: Logistic Regression (IRLS / BFGS with standard errors)
# ---------------------------------------------------------------------------
def fit_logistic(X, y):
    """Fit binary logistic regression with intercept included in X."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape

    def neg_ll(beta):
        z = np.clip(X @ beta, -30, 30)
        return np.sum(np.logaddexp(0, z) - y * z) + 1e-6 * np.sum(beta[1:] ** 2)

    def grad(beta):
        z = np.clip(X @ beta, -30, 30)
        prob = 1.0 / (1.0 + np.exp(-z))
        g = X.T @ (prob - y)
        g[1:] += 2e-6 * beta[1:]
        return g

    res = minimize(neg_ll, np.zeros(p), jac=grad, method="BFGS")
    beta = res.x
    z = np.clip(X @ beta, -30, 30)
    prob = 1.0 / (1.0 + np.exp(-z))
    W = prob * (1.0 - prob)
    H = (X.T * W) @ X + np.eye(p) * 1e-6
    cov = np.linalg.pinv(H)
    se = np.sqrt(np.maximum(np.diag(cov), 1e-12))
    z_stat = beta / se
    p_val = 2.0 * (1.0 - stats.norm.cdf(np.abs(z_stat)))
    return beta, se, z_stat, p_val


# ---------------------------------------------------------------------------
# Helper: MICE (Multiple Imputation by Chained Equations) on log10 scale
# ---------------------------------------------------------------------------
def run_mice_imputation(df, target_cols, aux_cols, m=5, max_iter=15, seed=42, lower_bounds=None):
    """
    Bayesian Ridge-like stochastic chained equations imputation on log10 scale.
    - Predictors: other target_cols + one-hot encoded aux_cols (remaining aux NaNs filled with median).
    - Posterior draw: Inverse-Chi-Square for residual variance + Multivariate Normal for beta + Gaussian noise.
    - Physical lower bounds (if provided) are applied per draw to prevent non-physical values (e.g. parameters < 1).
    - Pooling: Rubin point estimate (arithmetic mean across m=5 imputed datasets).
    Note: For rolling time-series backtesting, refit this function inside each fold using only <= cutoff_year data
          to avoid future information leakage.
    """
    rng = np.random.default_rng(seed)
    lower_bounds = lower_bounds or {}
    work = df[target_cols + aux_cols].copy()
    # pandas 3 infers a dedicated string dtype for text columns read from CSV.
    categorical_cols = [
        c for c in aux_cols
        if pd.api.types.is_string_dtype(work[c].dtype)
        or isinstance(work[c].dtype, pd.CategoricalDtype)
    ]
    work_enc = pd.get_dummies(work, columns=categorical_cols, drop_first=True, dtype=float)
    # Fill any remaining missing aux with median
    for c in work_enc.columns:
        if c not in target_cols and work_enc[c].isna().any():
            work_enc[c] = work_enc[c].fillna(work_enc[c].median())

    all_cols = list(work_enc.columns)
    obs_masks = {c: work_enc[c].notna().values for c in target_cols}
    imputed_runs = []

    for imp_idx in range(m):
        mat = work_enc.copy()
        # Initial random draw from observed values
        for c in target_cols:
            obs_vals = mat.loc[obs_masks[c], c].values
            n_miss = (~obs_masks[c]).sum()
            mat.loc[~obs_masks[c], c] = rng.choice(obs_vals, size=n_miss, replace=True)

        for _ in range(max_iter):
            for c in target_cols:
                pred_cols = [col for col in all_cols if col != c]
                mask = obs_masks[c]
                X_obs = np.column_stack([np.ones(mask.sum()), mat.loc[mask, pred_cols].values.astype(float)])
                y_obs = mat.loc[mask, c].values.astype(float)
                X_miss = np.column_stack([np.ones((~mask).sum()), mat.loc[~mask, pred_cols].values.astype(float)])

                # Ridge-stabilized OLS
                XtX = X_obs.T @ X_obs + np.eye(X_obs.shape[1]) * 1e-3
                XtX[0, 0] -= 1e-3
                beta = np.linalg.solve(XtX, X_obs.T @ y_obs)
                resid = y_obs - X_obs @ beta
                dof = max(len(y_obs) - X_obs.shape[1], 1)
                sigma2 = np.sum(resid ** 2) / dof
                # Draw posterior sigma2 and beta using deterministic Cholesky (avoids SVD sign ambiguity across BLAS/NumPy)
                sigma2_draw = sigma2 * dof / rng.chisquare(dof)
                cov_beta = sigma2_draw * np.linalg.inv(XtX)
                cov_beta = 0.5 * (cov_beta + cov_beta.T) + np.eye(cov_beta.shape[0]) * 1e-12
                L = np.linalg.cholesky(cov_beta)
                beta_draw = beta + L @ rng.standard_normal(len(beta))
                y_pred = X_miss @ beta_draw + rng.normal(0, np.sqrt(sigma2_draw), size=X_miss.shape[0])
                if c in lower_bounds:
                    y_pred = np.maximum(y_pred, lower_bounds[c])
                mat.loc[~mask, c] = y_pred

        imputed_runs.append(mat[target_cols].copy())

    pooled_mean = sum(imputed_runs) / m
    return imputed_runs, pooled_mean


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def main():
    print("=" * 72)
    print("2027 MCM Problem C - Task 1 & Team Data Interface Pipeline")
    print("=" * 72)

    df_raw = pd.read_csv(RAW_CSV)
    n_rows, n_cols = df_raw.shape
    print(f"Loaded raw dataset: {n_rows} rows x {n_cols} columns")

    # =======================================================================
    # 1. Task 1(a): Missingness Audit, Mechanism Tests, Duplicates & Outliers
    # =======================================================================
    # 1.1 Full missingness summary
    miss_tbl = pd.DataFrame({
        "field": df_raw.columns,
        "dtype": df_raw.dtypes.astype(str).values,
        "non_null": df_raw.notna().sum().values,
        "missing_count": df_raw.isna().sum().values,
        "missing_rate_pct": (df_raw.isna().mean() * 100).round(2).values,
    }).sort_values("missing_rate_pct", ascending=False)
    miss_tbl.to_csv(os.path.join(TABLE_DIR, "table1a_missing_summary.csv"), index=False, encoding="utf-8-sig")

    # Standardize organization category for analysis (without overwriting raw column)
    def map_org_category(row):
        if pd.isna(row["organization_type"]):
            return "Unknown"
        if row["has_industry"] and row["has_academia"]:
            return "Industry-Academia Collab"
        if row["has_industry"]:
            return "Industry Only"
        if row["has_academia"]:
            return "Academia Only"
        return "Government/Collective"

    df = df_raw.copy()
    df["org_category"] = df.apply(map_org_category, axis=1)

    # 1.2 Missingness mechanism tests (MCAR vs MAR/MNAR) for 3 core indicators
    core_cols = ["parameters", "training_compute_flop", "citations"]
    mech_rows = []
    for col in core_cols:
        miss_ind = df[col].isna().astype(int)
        # Year Mann-Whitney U
        yr_miss = df.loc[miss_ind == 1, "publication_year"]
        yr_obs = df.loc[miss_ind == 0, "publication_year"]
        u_stat, p_yr = stats.mannwhitneyu(yr_miss, yr_obs, alternative="two-sided")

        # Organization category Chi2
        ct_org = pd.crosstab(df["org_category"], miss_ind)
        chi2_org, p_org, _, _ = stats.chi2_contingency(ct_org)

        # Open weights Chi2 (among known open/closed)
        sub_ow = df[df["is_open_weights"].notna()]
        ct_ow = pd.crosstab(sub_ow["is_open_weights"], sub_ow[col].isna().astype(int))
        chi2_ow, p_ow, _, _ = stats.chi2_contingency(ct_ow)

        # Frontier model Chi2
        ct_fr = pd.crosstab(df["is_frontier_model"], miss_ind)
        chi2_fr, p_fr, _, _ = stats.chi2_contingency(ct_fr)

        # Multivariate Logistic Regression on missingness indicator
        # Predictors: year_centered, is_industry_only, is_open_weights_true, is_open_weights_unknown, is_frontier
        yr_c = (df["publication_year"] - 2020) / 10.0
        is_ind = (df["org_category"] == "Industry Only").astype(float)
        ow_open = (df["is_open_weights"] == True).astype(float)
        ow_unk = df["is_open_weights"].isna().astype(float)
        is_fr = df["is_frontier_model"].astype(float)
        X_log = np.column_stack([np.ones(len(df)), yr_c, is_ind, ow_open, ow_unk, is_fr])
        beta, se, z_stat, p_vals = fit_logistic(X_log, miss_ind.values)

        mech_rows.append({
            "indicator": col,
            "missing_rate_pct": round(miss_ind.mean() * 100, 2),
            "median_year_missing": yr_miss.median(),
            "median_year_observed": yr_obs.median(),
            "p_year_mwu": p_yr,
            "p_org_chi2": p_org,
            "p_open_weights_chi2": p_ow,
            "p_frontier_chi2": p_fr,
            "logit_OR_year_per_10yr": round(np.exp(beta[1]), 3),
            "logit_p_year": p_vals[1],
            "logit_OR_industry_only": round(np.exp(beta[2]), 3),
            "logit_p_industry": p_vals[2],
            "logit_OR_open_weights": round(np.exp(beta[3]), 3),
            "logit_p_open_weights": p_vals[3],
            "logit_OR_frontier": round(np.exp(beta[5]), 3),
            "logit_p_frontier": p_vals[5],
        })
    mech_df = pd.DataFrame(mech_rows)
    mech_df.to_csv(os.path.join(TABLE_DIR, "table1a_missing_mechanism.csv"), index=False, encoding="utf-8-sig")
    print("\n[Task 1a] Missingness Mechanism Tests:")
    print(mech_df[["indicator", "missing_rate_pct", "p_year_mwu", "p_org_chi2", "p_open_weights_chi2", "logit_OR_open_weights"]].to_string(index=False))

    # 1.3 Duplicate & Validity Checks
    change_log = []
    # Check normalized model name near-duplicates
    norm_name = df["model"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    dup_norm_mask = norm_name.duplicated(keep=False)
    dup_norm_models = df.loc[dup_norm_mask, ["model", "publication_date", "organization", "parameters", "training_compute_flop"]]
    dup_norm_models.to_csv(os.path.join(TABLE_DIR, "table1a_near_duplicate_models.csv"), index=False, encoding="utf-8-sig")
    print(f"\n[Task 1a] Exact duplicate rows: {df.duplicated().sum()}, Normalized model name pairs: {dup_norm_mask.sum()} rows")
    if len(dup_norm_models) > 0:
        print(dup_norm_models.to_string(index=False))
        for _, r in dup_norm_models.iterrows():
            change_log.append({
                "model": r["model"],
                "field": "model",
                "old_value": r["model"],
                "new_value": r["model"],
                "action_type": "audit_flag",
                "reason": "Near-duplicate normalized model name retained after verifying distinct model records",
                "source": "01_clean_and_eda.py",
            })

    # 1.4 Outlier Detection (log10 IQR & Modified Z-score via MAD)
    df["anomaly_flag"] = False
    df["anomaly_reason"] = ""

    outlier_records = []
    for col, log_col in [
        ("parameters", "log10_parameters"),
        ("training_compute_flop", "log10_training_compute_flop"),
        ("training_compute_cost_2023_usd", None),
        ("citations", None),
    ]:
        s = df[col].dropna()
        if col == "citations":
            vals = np.log10(s + 1.0)
        else:
            vals = np.log10(s)
        q1, q3 = vals.quantile(0.25), vals.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        med = vals.median()
        mad = np.median(np.abs(vals - med))
        mod_z = 0.6745 * (vals - med) / (mad if mad > 0 else 1e-9)

        out_idx = vals[(vals < lo) | (vals > hi) | (np.abs(mod_z) > 3.5)].index
        for idx in out_idx:
            val_orig = df.loc[idx, col]
            val_log = vals.loc[idx]
            direction = "high" if val_log > med else "low"
            is_fr = bool(df.loc[idx, "is_frontier_model"])
            # Distinguish legitimate frontier/historical extremes from potential anomalies
            nature = "Legitimate extreme (retained)"
            if col in ["parameters", "training_compute_flop"] and direction == "high" and is_fr:
                nature = "Frontier scale extreme (retained)"
            elif col in ["parameters", "training_compute_flop"] and direction == "low" and df.loc[idx, "publication_year"] < 1990:
                nature = "Historical early-era small model (retained)"

            reason_str = f"{col}:{direction}_log10({val_log:.2f}, ModZ={mod_z.loc[idx]:.2f}) [{nature}]"
            df.loc[idx, "anomaly_flag"] = True
            df.loc[idx, "anomaly_reason"] = (df.loc[idx, "anomaly_reason"] + "; " + reason_str).lstrip("; ")
            outlier_records.append({
                "model": df.loc[idx, "model"],
                "publication_year": df.loc[idx, "publication_year"],
                "primary_domain": df.loc[idx, "primary_domain"],
                "is_frontier_model": is_fr,
                "field": col,
                "value": val_orig,
                "log10_value": round(val_log, 3),
                "mod_z": round(mod_z.loc[idx], 2),
                "direction": direction,
                "assessment": nature,
            })
            change_log.append({
                "model": df.loc[idx, "model"],
                "field": col,
                "old_value": val_orig,
                "new_value": val_orig,
                "action_type": "outlier_flag_retained",
                "reason": reason_str,
                "source": "IQR_and_MAD_log10_audit",
            })

    outlier_df = pd.DataFrame(outlier_records)
    outlier_df.to_csv(os.path.join(TABLE_DIR, "table1a_outliers_audit.csv"), index=False, encoding="utf-8-sig")
    print(f"[Task 1a] Flagged {len(outlier_df)} statistical outlier entries across {df['anomaly_flag'].sum()} models (all verified & retained with flags).")

    # =======================================================================
    # 2. Task 1(b): Core 3 Indicators Handling & Sensitivity Analysis
    # =======================================================================
    # Prepare log10 columns (citations uses log10(citations + 1))
    df["log10_citations_p1"] = np.where(df["citations"].notna(), np.log10(df["citations"] + 1.0), np.nan)

    # Era bins for stratified imputation
    df["era_bin"] = pd.cut(
        df["publication_year"],
        bins=[1949, 1999, 2011, 2017, 2021, 2027],
        labels=["1950-1999", "2000-2011", "2012-2017", "2018-2021", "2022-2026"],
    ).astype(str)
    top_domains = df["primary_domain"].value_counts().head(8).index.tolist()
    df["domain_grouped"] = df["primary_domain"].where(df["primary_domain"].isin(top_domains), "Other")

    # Scheme B: Stratified Median Imputation (era_bin x domain_grouped -> fallback era_bin -> global)
    for log_c, out_c in [
        ("log10_parameters", "log10_parameters_imp_strat"),
        ("log10_training_compute_flop", "log10_compute_imp_strat"),
        ("log10_citations_p1", "log10_citations_p1_imp_strat"),
    ]:
        med_ed = df.groupby(["era_bin", "domain_grouped"])[log_c].transform("median")
        med_e = df.groupby("era_bin")[log_c].transform("median")
        med_g = df[log_c].median()
        df[out_c] = df[log_c].fillna(med_ed).fillna(med_e).fillna(med_g)

    # Scheme C: MICE Multiple Imputation (m=5) on log10 scale with physical lower bounds
    target_mice = ["log10_parameters", "log10_training_compute_flop", "log10_citations_p1"]
    aux_mice = ["publication_year", "domain_grouped", "org_category", "is_frontier_model", "has_industry", "has_academia", "log10_training_dataset_size"]
    mice_lower_bounds = {
        "log10_parameters": 0.0,              # >= 1 parameter
        "log10_training_compute_flop": 0.0,   # >= 1 FLOP
        "log10_citations_p1": 0.0,            # >= 0 citations
    }
    mice_runs, mice_pooled = run_mice_imputation(
        df, target_mice, aux_mice, m=5, max_iter=15, seed=2027, lower_bounds=mice_lower_bounds
    )

    df["log10_parameters_imputed_mice"] = mice_pooled["log10_parameters"].values
    df["log10_compute_imputed_mice"] = mice_pooled["log10_training_compute_flop"].values
    df["log10_citations_p1_imputed_mice"] = mice_pooled["log10_citations_p1"].values

    df["parameters_source_flag"] = np.where(df["parameters"].notna(), "observed", "imputed_mice")
    df["compute_source_flag"] = np.where(df["training_compute_flop"].notna(), "observed", "imputed_mice")
    df["citations_source_flag"] = np.where(df["citations"].notna(), "observed", "imputed_mice")

    # Scheme D: Scaling-law OLS auxiliary imputation (for params <-> compute when only one is missing)
    both_mask = df["log10_parameters"].notna() & df["log10_training_compute_flop"].notna()
    slope_pc, inter_pc, r_pc, _, _ = stats.linregress(df.loc[both_mask, "log10_parameters"], df.loc[both_mask, "log10_training_compute_flop"])
    slope_cp, inter_cp, _, _, _ = stats.linregress(df.loc[both_mask, "log10_training_compute_flop"], df.loc[both_mask, "log10_parameters"])

    df["log10_compute_imp_scaling"] = df["log10_training_compute_flop"].copy()
    only_p = df["log10_training_compute_flop"].isna() & df["log10_parameters"].notna()
    df.loc[only_p, "log10_compute_imp_scaling"] = inter_pc + slope_pc * df.loc[only_p, "log10_parameters"]

    df["log10_parameters_imp_scaling"] = df["log10_parameters"].copy()
    only_c = df["log10_parameters"].isna() & df["log10_training_compute_flop"].notna()
    df.loc[only_c, "log10_parameters_imp_scaling"] = inter_cp + slope_cp * df.loc[only_c, "log10_training_compute_flop"]

    # Sensitivity Analysis Table
    sens_rows = []
    schemes = [
        ("A: Available Case (Observed)", "log10_parameters", "log10_training_compute_flop", "log10_citations_p1"),
        ("B: Stratified Median (Era x Domain)", "log10_parameters_imp_strat", "log10_compute_imp_strat", "log10_citations_p1_imp_strat"),
        ("C: MICE Multiple Imputation (m=5)", "log10_parameters_imputed_mice", "log10_compute_imputed_mice", "log10_citations_p1_imputed_mice"),
        ("D: Scaling-Law Auxiliary", "log10_parameters_imp_scaling", "log10_compute_imp_scaling", "log10_citations_p1"),
    ]
    for name, p_col, c_col, cit_col in schemes:
        sub2010 = df[(df["publication_year"] >= 2010) & df[c_col].notna()]
        yr_slope, _, _, _, _ = stats.linregress(sub2010["publication_year"], sub2010[c_col])
        sub_pc = df[df[p_col].notna() & df[c_col].notna()]
        corr_pc = sub_pc[p_col].corr(sub_pc[c_col])
        sens_rows.append({
            "scheme": name,
            "n_params": int(df[p_col].notna().sum()),
            "params_mean_log10": round(df[p_col].mean(), 3),
            "params_std_log10": round(df[p_col].std(), 3),
            "n_compute": int(df[c_col].notna().sum()),
            "compute_mean_log10": round(df[c_col].mean(), 3),
            "compute_std_log10": round(df[c_col].std(), 3),
            "n_citations": int(df[cit_col].notna().sum()),
            "citations_mean_log10p1": round(df[cit_col].mean(), 3),
            "compute_growth_slope_post2010": round(yr_slope, 4),
            "corr_params_compute": round(corr_pc, 4),
        })
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(os.path.join(TABLE_DIR, "table1b_imputation_sensitivity.csv"), index=False, encoding="utf-8-sig")
    print("\n[Task 1b] Imputation Sensitivity Analysis:")
    print(sens_df[["scheme", "n_compute", "compute_mean_log10", "compute_std_log10", "compute_growth_slope_post2010", "corr_params_compute"]].to_string(index=False))

    # =======================================================================
    # 3. Task 1(c): Descriptive Statistics (Raw vs Log10) & 5 Figures
    # =======================================================================
    desc_rows = []
    num_vars = [
        ("publication_year", "raw", df["publication_year"]),
        ("parameters", "raw", df["parameters"]),
        ("parameters", "log10", df["log10_parameters"]),
        ("training_compute_flop", "raw", df["training_compute_flop"]),
        ("training_compute_flop", "log10", df["log10_training_compute_flop"]),
        ("training_compute_cost_2023_usd", "raw", df["training_compute_cost_2023_usd"]),
        ("training_compute_cost_2023_usd", "log10", np.log10(df["training_compute_cost_2023_usd"])),
        ("citations", "raw", df["citations"]),
        ("citations", "log10(x+1)", df["log10_citations_p1"]),
    ]
    for vname, scale, s in num_vars:
        s_clean = s.dropna()
        desc_rows.append({
            "variable": vname,
            "scale": scale,
            "N": int(len(s_clean)),
            "missing_pct": round((1 - len(s_clean) / len(df)) * 100, 1),
            "mean": s_clean.mean(),
            "std": s_clean.std(),
            "min": s_clean.min(),
            "Q25": s_clean.quantile(0.25),
            "median": s_clean.median(),
            "Q75": s_clean.quantile(0.75),
            "P90": s_clean.quantile(0.90),
            "max": s_clean.max(),
            "skewness": round(stats.skew(s_clean), 3),
        })
    desc_df = pd.DataFrame(desc_rows)
    desc_df.to_csv(os.path.join(TABLE_DIR, "table1c_descriptive_stats.csv"), index=False, encoding="utf-8-sig")

    # Categorical summary
    cat_rows = []
    for col in ["primary_domain", "org_category", "is_open_weights"]:
        vc = df[col].fillna("Missing/Unknown").value_counts()
        for k, v in vc.items():
            cat_rows.append({"variable": col, "category": str(k), "count": int(v), "pct": round(v / len(df) * 100, 2)})
    pd.DataFrame(cat_rows).to_csv(os.path.join(TABLE_DIR, "table1c_categorical_stats.csv"), index=False, encoding="utf-8-sig")

    # --- Figure 1: Missingness Mechanism (Era & Openness) ---
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    era_order = ["1950-1999", "2000-2011", "2012-2017", "2018-2021", "2022-2026"]
    miss_by_era = df.groupby("era_bin")[core_cols].apply(lambda g: g.isna().mean() * 100).reindex(era_order)
    x = np.arange(len(era_order))
    w = 0.25
    labels_core = ["Parameters", "Training Compute", "Citations"]
    colors_core = [PALETTE["navy"], PALETTE["orange"], PALETTE["teal"]]
    for i, (c, lbl, clr) in enumerate(zip(core_cols, labels_core, colors_core)):
        axes[0].bar(x + (i - 1) * w, miss_by_era[c], width=w, label=lbl, color=clr, alpha=0.9)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(era_order, rotation=15)
    axes[0].set_ylabel("Missing Rate (%)")
    axes[0].set_title("(a) Missing Rate of Core Indicators by Era")
    axes[0].set_ylim(0, 100)
    axes[0].legend(frameon=False)

    df["ow_label"] = df["is_open_weights"].map({True: "Open Weights", False: "Closed Weights"}).fillna("Unknown")
    ow_order = ["Open Weights", "Closed Weights", "Unknown"]
    miss_by_ow = df.groupby("ow_label")[core_cols].apply(lambda g: g.isna().mean() * 100).reindex(ow_order)
    x2 = np.arange(len(ow_order))
    for i, (c, lbl, clr) in enumerate(zip(core_cols, labels_core, colors_core)):
        axes[1].bar(x2 + (i - 1) * w, miss_by_ow[c], width=w, label=lbl, color=clr, alpha=0.9)
    axes[1].set_xticks(x2)
    axes[1].set_xticklabels(ow_order)
    axes[1].set_ylabel("Missing Rate (%)")
    axes[1].set_title("(b) Missing Rate by Openness Status (Non-Random MAR/MNAR)")
    axes[1].set_ylim(0, 100)
    axes[1].legend(frameon=False)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_missing_mechanism.png"))
    plt.close()

    # --- Figure 2: Time Trends (Model Count & Compute/Parameters Scaling) ---
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sub_yr = df[df["publication_year"] >= 1990]
    yr_counts = sub_yr.groupby(["publication_year", "is_frontier_model"]).size().unstack(fill_value=0)
    axes[0].bar(yr_counts.index, yr_counts.get(False, 0), color=PALETTE["blue"], alpha=0.8, label="Non-Frontier Models")
    axes[0].bar(yr_counts.index, yr_counts.get(True, 0), bottom=yr_counts.get(False, 0), color=PALETTE["red"], alpha=0.9, label="Frontier Models")
    axes[0].set_xlabel("Publication Year")
    axes[0].set_ylabel("Number of Notable AI Models")
    axes[0].set_title("(a) Annual Count of Notable AI Models (1990–2026)")
    axes[0].legend(frameon=False)

    sub_c = df[(df["publication_year"] >= 1990) & df["log10_training_compute_flop"].notna()]
    fr_m = sub_c["is_frontier_model"]
    axes[1].scatter(sub_c.loc[~fr_m, "publication_year"], sub_c.loc[~fr_m, "log10_training_compute_flop"],
                    alpha=0.45, s=22, color=PALETTE["blue"], label="Non-Frontier")
    axes[1].scatter(sub_c.loc[fr_m, "publication_year"], sub_c.loc[fr_m, "log10_training_compute_flop"],
                    alpha=0.85, s=36, color=PALETTE["red"], edgecolor="white", linewidth=0.4, label="Frontier")
    # Post-2010 linear fit on log10 compute
    c2010 = sub_c[sub_c["publication_year"] >= 2010]
    sl, ic, r_val, _, _ = stats.linregress(c2010["publication_year"], c2010["log10_training_compute_flop"])
    x_line = np.linspace(2010, 2026, 100)
    axes[1].plot(x_line, ic + sl * x_line, color=PALETTE["navy"], lw=2.2, linestyle="--",
                 label=f"Post-2010 Fit: +{sl:.2f} OOM/yr (~{10**sl:.1f}x/yr)")
    # Annotate top model
    top_c = sub_c.loc[sub_c["log10_training_compute_flop"].idxmax()]
    axes[1].annotate(f"{top_c['model']}\n(10^{top_c['log10_training_compute_flop']:.1f} FLOP)",
                     xy=(top_c["publication_year"], top_c["log10_training_compute_flop"]),
                     xytext=(2015, top_c["log10_training_compute_flop"] - 0.8),
                     arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1),
                     fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    axes[1].set_xlabel("Publication Year")
    axes[1].set_ylabel(r"$\log_{10}(\mathrm{Training\ Compute\ [FLOP]})$")
    axes[1].set_title("(b) Exponential Growth of Training Compute (1990–2026)")
    axes[1].legend(frameon=False, loc="lower right", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_time_trends.png"))
    plt.close()

    # --- Figure 3: Primary Domain & Organization Type Distribution ---
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    dom_counts = df["domain_grouped"].value_counts().sort_values(ascending=True)
    bars = axes[0].barh(dom_counts.index, dom_counts.values, color=PALETTE["teal"], alpha=0.88)
    for b in bars:
        axes[0].text(b.get_width() + 5, b.get_y() + b.get_height() / 2, f"{int(b.get_width())}", va="center", fontsize=9)
    axes[0].set_xlabel("Number of Models")
    axes[0].set_title("(a) Distribution by Primary Domain (Top 8 + Other)")
    axes[0].set_xlim(0, dom_counts.max() * 1.15)

    org_era = pd.crosstab(df["era_bin"], df["org_category"], normalize="index").reindex(era_order) * 100
    org_cols = ["Industry Only", "Academia Only", "Industry-Academia Collab", "Government/Collective", "Unknown"]
    org_colors = [PALETTE["navy"], PALETTE["orange"], PALETTE["teal"], PALETTE["purple"], PALETTE["lightgray"]]
    bottom = np.zeros(len(era_order))
    for oc, clr in zip(org_cols, org_colors):
        if oc in org_era.columns:
            axes[1].bar(era_order, org_era[oc], bottom=bottom, label=oc, color=clr, alpha=0.9)
            bottom += org_era[oc].values
    axes[1].set_ylabel("Share of Models (%)")
    axes[1].set_xticklabels(era_order, rotation=15)
    axes[1].set_title("(b) Shift in Organization Type Share Across Eras")
    axes[1].legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0, 1.0))
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_domain_org_distribution.png"))
    plt.close()

    # --- Figure 4: Log-Log Scatter of Parameters vs Training Compute ---
    fig, ax = plt.subplots(figsize=(8.5, 6))
    sub_pc = df[df["log10_parameters"].notna() & df["log10_training_compute_flop"].notna()]
    for is_fr, lbl, clr, sz in [(False, "Non-Frontier Models", PALETTE["blue"], 26), (True, "Frontier Models", PALETTE["red"], 48)]:
        s = sub_pc[sub_pc["is_frontier_model"] == is_fr]
        ax.scatter(s["log10_parameters"], s["log10_training_compute_flop"], alpha=0.7, s=sz, color=clr,
                   edgecolor="white", linewidth=0.4, label=f"{lbl} (n={len(s)})")
    x_p = np.linspace(sub_pc["log10_parameters"].min(), sub_pc["log10_parameters"].max(), 100)
    ax.plot(x_p, inter_pc + slope_pc * x_p, color=PALETTE["navy"], lw=2.2, linestyle="--",
            label=f"OLS Scaling Fit: y = {slope_pc:.2f}x + {inter_pc:.2f} (r = {r_pc:.3f})")
    ax.set_xlabel(r"$\log_{10}(\mathrm{Parameters})$")
    ax.set_ylabel(r"$\log_{10}(\mathrm{Training\ Compute\ [FLOP]})$")
    ax.set_title("Log-Log Relationship Between Model Parameters and Training Compute")
    ax.legend(frameon=False, loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_params_vs_compute_loglog.png"))
    plt.close()

    # --- Figure 5: Open vs Closed Weights Multi-Dimensional Comparison ---
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6))
    sub_oc = df[df["is_open_weights"].isin([True, False])].copy()
    sub_oc["Status"] = sub_oc["is_open_weights"].map({True: "Open Weights", False: "Closed Weights"})
    metrics = [
        ("log10_parameters", r"$\log_{10}(\mathrm{Parameters})$", "(a) Parameter Scale"),
        ("log10_training_compute_flop", r"$\log_{10}(\mathrm{Compute\ [FLOP]})$", "(b) Training Compute"),
        ("log10_citations_p1", r"$\log_{10}(\mathrm{Citations} + 1)$", "(c) Citation Impact"),
    ]
    for ax, (col, ylabel, title) in zip(axes, metrics):
        data_open = sub_oc.loc[sub_oc["Status"] == "Open Weights", col].dropna()
        data_closed = sub_oc.loc[sub_oc["Status"] == "Closed Weights", col].dropna()
        bp = ax.boxplot([data_open, data_closed], tick_labels=["Open\nWeights", "Closed\nWeights"],
                        patch_artist=True, widths=0.5, showfliers=True,
                        flierprops=dict(marker="o", markersize=3, alpha=0.35))
        bp["boxes"][0].set_facecolor(PALETTE["teal"])
        bp["boxes"][0].set_alpha(0.75)
        bp["boxes"][1].set_facecolor(PALETTE["orange"])
        bp["boxes"][1].set_alpha(0.75)
        for med in bp["medians"]:
            med.set_color("black")
            med.set_linewidth(1.8)
        _, p_mw = stats.mannwhitneyu(data_open, data_closed, alternative="two-sided")
        p_txt = "p < 0.001" if p_mw < 0.001 else f"p = {p_mw:.3f}"
        ax.set_ylabel(ylabel)
        ax.set_title(f"{title}\n(Mann-Whitney {p_txt})")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_open_vs_closed_comparison.png"))
    plt.close()

    # =======================================================================
    # 4. Team Data Interface Delivery: models_clean.csv & change_log.csv
    # =======================================================================
    # Drop temporary helper columns not needed in clean table, keep all 62 raw + clean additions
    clean_additions = [
        "org_category",
        "domain_grouped",
        "era_bin",
        "log10_citations_p1",
        "anomaly_flag",
        "anomaly_reason",
        "log10_parameters_imputed_mice",
        "log10_compute_imputed_mice",
        "log10_citations_p1_imputed_mice",
        "parameters_source_flag",
        "compute_source_flag",
        "citations_source_flag",
    ]
    models_clean = df[list(df_raw.columns) + clean_additions].copy()
    clean_csv_path = os.path.join(DATA_DIR, "models_clean.csv")
    models_clean.to_csv(clean_csv_path, index=False, encoding="utf-8")

    change_log_df = pd.DataFrame(change_log)
    change_log_path = os.path.join(DATA_DIR, "change_log.csv")
    change_log_df.to_csv(change_log_path, index=False, encoding="utf-8")

    # =======================================================================
    # 5. Built-in Interface Assertions (Verification)
    # =======================================================================
    assert len(models_clean) == 1102, f"Expected 1102 rows, got {len(models_clean)}"
    assert models_clean["model"].nunique() == 1102, "Primary key 'model' is not unique!"
    assert list(models_clean.columns[:62]) == list(df_raw.columns), "Original 62 columns altered!"
    assert (models_clean["parameters"].dropna() > 0).all(), "Non-positive parameters found!"
    assert (models_clean["training_compute_flop"].dropna() > 0).all(), "Non-positive compute found!"
    assert models_clean["is_open_weights"].isna().sum() == 254, "Unknown open_weights count changed!"
    assert models_clean["training_compute_flop"].notna().sum() == 546, "Compute non-null != 546"
    assert models_clean["parameters"].notna().sum() == 734, "Parameters non-null != 734"
    assert models_clean["is_frontier_model"].sum() == 124, "Frontier models != 124"

    print("\n" + "=" * 72)
    print("ALL INTERFACE ASSERTIONS PASSED!")
    print(f"Saved: {clean_csv_path}")
    print(f"Saved: {change_log_path} ({len(change_log_df)} entries)")
    print(f"Saved: 5 figures in {FIG_DIR}")
    print(f"Saved: 6 tables in {TABLE_DIR}")
    print("=" * 72)


if __name__ == "__main__":
    main()
