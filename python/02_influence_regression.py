# -*- coding: utf-8 -*-
"""
2027 MCM Problem C - Task A (Part 2):
Statistical Modeling of AI Model Influence:
  2(a) Multiple Linear Regression on log10(citations + 1)
  2(b) VIF Multicollinearity, Residuals & Breusch-Pagan Heteroscedasticity,
       Stepwise / AIC / BIC / Lasso Variable Selection & Final Model (HC3)
  2(c) Post-2015 Subsample Stability Comparison & Coefficient Forest Plot
"""

import os
import warnings
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, os.pardir))
CLEAN_CSV = os.path.join(REPO_ROOT, "data", "models_clean.csv")
TABLE_DIR = os.path.join(REPO_ROOT, "outputs", "tables")
FIG_DIR = os.path.join(REPO_ROOT, "figures")

for d in [TABLE_DIR, FIG_DIR]:
    os.makedirs(d, exist_ok=True)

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
    "gray": "#718096",
}


# ---------------------------------------------------------------------------
# Statistical Engine (Pure NumPy + SciPy, exact OLS / HC3 / VIF / BP / Lasso)
# ---------------------------------------------------------------------------
def fit_ols(X_df, y):
    """Fit OLS with both classical SE and HC3 heteroscedasticity-robust SE."""
    names = ["Intercept"] + list(X_df.columns)
    X = np.column_stack([np.ones(len(X_df)), X_df.values.astype(float)])
    y = np.asarray(y, dtype=float)
    n, k = X.shape
    dof = n - k

    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    y_hat = X @ beta
    resid = y - y_hat

    rss = float(np.sum(resid ** 2))
    tss = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - rss / tss
    adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / dof
    rmse = np.sqrt(rss / n)
    sigma2 = rss / dof

    # Classical SE
    cov_ols = sigma2 * XtX_inv
    se_ols = np.sqrt(np.maximum(np.diag(cov_ols), 1e-15))
    t_ols = beta / se_ols
    p_ols = 2.0 * (1.0 - stats.t.cdf(np.abs(t_ols), df=dof))

    # HC3 Robust SE: (X'X)^-1 (X' diag(e_i^2 / (1-h_ii)^2) X) (X'X)^-1
    h = np.sum((X @ XtX_inv) * X, axis=1)
    h = np.clip(h, 0.0, 0.99)
    w_hc3 = (resid ** 2) / ((1.0 - h) ** 2)
    meat = (X.T * w_hc3) @ X
    cov_hc3 = XtX_inv @ meat @ XtX_inv
    se_hc3 = np.sqrt(np.maximum(np.diag(cov_hc3), 1e-15))
    t_hc3 = beta / se_hc3
    p_hc3 = 2.0 * (1.0 - stats.t.cdf(np.abs(t_hc3), df=dof))

    # F-stat, Log-Likelihood, AIC, BIC
    msr = (tss - rss) / (k - 1) if k > 1 else 0.0
    f_stat = msr / sigma2 if k > 1 else 0.0
    f_pval = 1.0 - stats.f.cdf(f_stat, k - 1, dof) if k > 1 else 1.0
    ll = -0.5 * n * (np.log(2 * np.pi) + np.log(rss / n) + 1.0)
    aic = 2 * k - 2 * ll
    bic = k * np.log(n) - 2 * ll

    coef_df = pd.DataFrame({
        "feature": names,
        "coef": beta,
        "se_ols": se_ols,
        "p_ols": p_ols,
        "se_hc3": se_hc3,
        "t_hc3": t_hc3,
        "p_hc3": p_hc3,
        "ci95_low_hc3": beta - stats.t.ppf(0.975, dof) * se_hc3,
        "ci95_high_hc3": beta + stats.t.ppf(0.975, dof) * se_hc3,
    })

    return {
        "n": n,
        "k": k,
        "r2": r2,
        "adj_r2": adj_r2,
        "rmse": rmse,
        "f_stat": f_stat,
        "f_pval": f_pval,
        "aic": aic,
        "bic": bic,
        "y_hat": y_hat,
        "resid": resid,
        "coef_df": coef_df,
    }


def compute_vif(X_df):
    """Compute Variance Inflation Factor for each column in X_df."""
    cols = list(X_df.columns)
    X_mat = X_df.values.astype(float)
    vifs = []
    for i, c in enumerate(cols):
        y_i = X_mat[:, i]
        X_other = np.delete(X_mat, i, axis=1)
        X_other = np.column_stack([np.ones(len(X_df)), X_other])
        beta = np.linalg.pinv(X_other.T @ X_other) @ (X_other.T @ y_i)
        resid = y_i - X_other @ beta
        tss = np.sum((y_i - np.mean(y_i)) ** 2)
        r2_i = 1.0 - np.sum(resid ** 2) / (tss if tss > 0 else 1e-12)
        vif_i = 1.0 / max(1.0 - r2_i, 1e-8)
        vifs.append({"feature": c, "VIF": round(vif_i, 3)})
    return pd.DataFrame(vifs).sort_values("VIF", ascending=False)


def breusch_pagan_test(X_df, resid):
    """Breusch-Pagan test for heteroscedasticity."""
    n = len(resid)
    e2 = resid ** 2
    X = np.column_stack([np.ones(n), X_df.values.astype(float)])
    beta = np.linalg.pinv(X.T @ X) @ (X.T @ e2)
    e2_hat = X @ beta
    rss = np.sum((e2 - e2_hat) ** 2)
    tss = np.sum((e2 - np.mean(e2)) ** 2)
    r2_aux = 1.0 - rss / tss
    lm_stat = n * r2_aux
    df_bp = X_df.shape[1]
    p_val = 1.0 - stats.chi2.cdf(lm_stat, df=df_bp)
    return lm_stat, df_bp, p_val


def stepwise_selection(X_df, y, p_enter=0.05, p_remove=0.10):
    """Bidirectional stepwise selection by p-value."""
    selected = []
    remaining = list(X_df.columns)
    while True:
        changed = False
        # Forward step
        best_p = 1.0
        best_c = None
        for c in remaining:
            res = fit_ols(X_df[selected + [c]], y)
            p_c = res["coef_df"].loc[res["coef_df"]["feature"] == c, "p_ols"].values[0]
            if p_c < best_p:
                best_p = p_c
                best_c = c
        if best_c is not None and best_p < p_enter:
            selected.append(best_c)
            remaining.remove(best_c)
            changed = True
        # Backward step
        if selected:
            res = fit_ols(X_df[selected], y)
            sub = res["coef_df"][res["coef_df"]["feature"] != "Intercept"]
            worst_idx = sub["p_ols"].idxmax()
            if sub.loc[worst_idx, "p_ols"] > p_remove:
                worst_c = sub.loc[worst_idx, "feature"]
                selected.remove(worst_c)
                remaining.append(worst_c)
                changed = True
        if not changed:
            break
    return selected


def criterion_selection(X_df, y, criterion="aic"):
    """Bidirectional greedy selection minimizing AIC or BIC."""
    selected = []
    remaining = list(X_df.columns)
    current_score = fit_ols(pd.DataFrame(index=X_df.index), y)[criterion] if False else np.inf
    # Null model score
    n = len(y)
    rss0 = np.sum((y - np.mean(y)) ** 2)
    ll0 = -0.5 * n * (np.log(2 * np.pi) + np.log(rss0 / n) + 1.0)
    current_score = (2 * 1 - 2 * ll0) if criterion == "aic" else (1 * np.log(n) - 2 * ll0)

    while True:
        best_score = current_score
        best_action = None
        # Try adding
        for c in remaining:
            sc = fit_ols(X_df[selected + [c]], y)[criterion]
            if sc < best_score - 1e-6:
                best_score = sc
                best_action = ("add", c)
        # Try removing
        if len(selected) > 1:
            for c in selected:
                cand = [x for x in selected if x != c]
                sc = fit_ols(X_df[cand], y)[criterion]
                if sc < best_score - 1e-6:
                    best_score = sc
                    best_action = ("remove", c)
        if best_action is None:
            break
        act, col = best_action
        if act == "add":
            selected.append(col)
            remaining.remove(col)
        else:
            selected.remove(col)
            remaining.append(col)
        current_score = best_score
    return selected


def fit_lasso_cd(X_std, y_c, lam, max_iter=1000, tol=1e-6):
    """Coordinate descent Lasso on standardized X and centered y."""
    n, p = X_std.shape
    beta = np.zeros(p)
    col_norm2 = np.sum(X_std ** 2, axis=0) / n
    r = y_c.copy()
    for _ in range(max_iter):
        max_diff = 0.0
        for j in range(p):
            old_b = beta[j]
            r += X_std[:, j] * old_b
            rho = np.dot(X_std[:, j], r) / n
            if rho > lam:
                new_b = (rho - lam) / col_norm2[j]
            elif rho < -lam:
                new_b = (rho + lam) / col_norm2[j]
            else:
                new_b = 0.0
            beta[j] = new_b
            r -= X_std[:, j] * new_b
            max_diff = max(max_diff, abs(new_b - old_b))
        if max_diff < tol:
            break
    return beta


def lasso_cv(X_df, y, n_folds=10, seed=2027):
    """10-fold CV Lasso returning lambda_min, lambda_1se, path, and selected features."""
    X = X_df.values.astype(float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    mu_x = X.mean(axis=0)
    sd_x = np.where(X.std(axis=0) > 1e-12, X.std(axis=0), 1.0)
    X_std = (X - mu_x) / sd_x
    y_c = y - y.mean()

    lam_max = np.max(np.abs(X_std.T @ y_c)) / n
    lambdas = np.geomspace(lam_max, lam_max * 1e-3, 60)

    rng = np.random.default_rng(seed)
    idx = rng.permutation(n)
    folds = np.array_split(idx, n_folds)

    cv_mse = np.zeros((len(lambdas), n_folds))
    for f_idx, val_idx in enumerate(folds):
        tr_idx = np.setdiff1d(idx, val_idx)
        X_tr, y_tr = X[tr_idx], y[tr_idx]
        X_va, y_va = X[val_idx], y[val_idx]
        mx, sx = X_tr.mean(axis=0), np.where(X_tr.std(axis=0) > 1e-12, X_tr.std(axis=0), 1.0)
        X_tr_s = (X_tr - mx) / sx
        X_va_s = (X_va - mx) / sx
        my = y_tr.mean()
        for l_idx, lam in enumerate(lambdas):
            b = fit_lasso_cd(X_tr_s, y_tr - my, lam)
            pred = my + X_va_s @ b
            cv_mse[l_idx, f_idx] = np.mean((y_va - pred) ** 2)

    mean_mse = cv_mse.mean(axis=1)
    se_mse = cv_mse.std(axis=1, ddof=1) / np.sqrt(n_folds)
    best_i = int(np.argmin(mean_mse))
    lam_min = lambdas[best_i]
    thresh = mean_mse[best_i] + se_mse[best_i]
    # Largest lambda within 1 SE of min MSE
    idx_1se = int(np.where(mean_mse <= thresh)[0][0])
    lam_1se = lambdas[idx_1se]

    # Full path on standardized X
    path = np.array([fit_lasso_cd(X_std, y_c, lam) for lam in lambdas])
    beta_min = path[best_i]
    beta_1se = path[idx_1se]
    sel_min = [c for c, b in zip(X_df.columns, beta_min) if abs(b) > 1e-6]
    sel_1se = [c for c, b in zip(X_df.columns, beta_1se) if abs(b) > 1e-6]

    return {
        "lambdas": lambdas,
        "mean_mse": mean_mse,
        "se_mse": se_mse,
        "lam_min": lam_min,
        "lam_1se": lam_1se,
        "path": path,
        "selected_min": sel_min,
        "selected_1se": sel_1se,
    }


# ---------------------------------------------------------------------------
# Build Design Matrix
# ---------------------------------------------------------------------------
def build_design_matrix(df, use_mice=False):
    """Construct regression DataFrame with clean readable feature names."""
    p_col = "log10_parameters_imputed_mice" if use_mice else "log10_parameters"
    c_col = "log10_compute_imputed_mice" if use_mice else "log10_training_compute_flop"
    y_col = "log10_citations_p1_imputed_mice" if use_mice else "log10_citations_p1"

    sub = df.dropna(subset=[p_col, c_col, y_col, "publication_year"]).copy()
    X = pd.DataFrame(index=sub.index)
    X["log10_parameters"] = sub[p_col].astype(float)
    X["log10_compute"] = sub[c_col].astype(float)
    X["publication_year"] = sub["publication_year"].astype(float)
    X["is_open_weights"] = (sub["is_open_weights"] == True).astype(float)
    X["is_open_unknown"] = sub["is_open_weights"].isna().astype(float)
    X["is_frontier_model"] = sub["is_frontier_model"].astype(float)

    # Organization dummies (Baseline: Academia Only)
    X["org_Industry_Only"] = (sub["org_category"] == "Industry Only").astype(float)
    X["org_Industry_Academia"] = (sub["org_category"] == "Industry-Academia Collab").astype(float)
    X["org_Other_Gov"] = sub["org_category"].isin(["Government/Collective", "Unknown"]).astype(float)

    # Primary Domain dummies (Baseline: Language)
    for dom in ["Vision", "Multimodal", "Image generation", "Games", "Biology", "Speech", "Robotics", "Other"]:
        col_name = f"dom_{dom.replace(' ', '_')}"
        X[col_name] = (sub["domain_grouped"] == dom).astype(float)

    y = sub[y_col].astype(float).values
    return X, y, sub


def main():
    print("=" * 72)
    print("2027 MCM Problem C - Task 2: AI Model Influence Statistical Modeling")
    print("=" * 72)

    df = pd.read_csv(CLEAN_CSV)

    # -----------------------------------------------------------------------
    # 2(a) Full-Sample Multiple Linear Regression (Observed Complete Cases)
    # -----------------------------------------------------------------------
    X_full, y_full, sub_full = build_design_matrix(df, use_mice=False)
    res_full = fit_ols(X_full, y_full)
    res_full["coef_df"].to_csv(os.path.join(TABLE_DIR, "table2a_full_ols_results.csv"), index=False, encoding="utf-8-sig")

    print(f"\n[Task 2a] Full-Sample OLS (n={res_full['n']}, k={res_full['k']}):")
    print(f"  R^2 = {res_full['r2']:.4f}, Adj R^2 = {res_full['adj_r2']:.4f}, RMSE = {res_full['rmse']:.4f}, F = {res_full['f_stat']:.2f} (p={res_full['f_pval']:.2e})")
    print(f"  AIC = {res_full['aic']:.2f}, BIC = {res_full['bic']:.2f}")

    # -----------------------------------------------------------------------
    # 2(b) Diagnostics: VIF, Breusch-Pagan, Stepwise / AIC / BIC / Lasso
    # -----------------------------------------------------------------------
    vif_df = compute_vif(X_full)
    vif_df.to_csv(os.path.join(TABLE_DIR, "table2b_vif.csv"), index=False, encoding="utf-8-sig")
    lm_bp, df_bp, p_bp = breusch_pagan_test(X_full, res_full["resid"])
    print(f"\n[Task 2b] Top VIFs:")
    print(vif_df.head(6).to_string(index=False))
    print(f"[Task 2b] Breusch-Pagan Test: LM = {lm_bp:.3f}, df = {df_bp}, p = {p_bp:.4e}")

    sel_step = stepwise_selection(X_full, y_full, p_enter=0.05, p_remove=0.10)
    sel_aic = criterion_selection(X_full, y_full, criterion="aic")
    sel_bic = criterion_selection(X_full, y_full, criterion="bic")
    lasso_res = lasso_cv(X_full, y_full, n_folds=10, seed=2027)

    # Comparison Matrix
    comp_rows = []
    for f in X_full.columns:
        comp_rows.append({
            "feature": f,
            "VIF_full": vif_df.loc[vif_df["feature"] == f, "VIF"].values[0],
            "Stepwise_p05": "Yes" if f in sel_step else "No",
            "AIC_opt": "Yes" if f in sel_aic else "No",
            "BIC_opt": "Yes" if f in sel_bic else "No",
            "Lasso_min": "Yes" if f in lasso_res["selected_min"] else "No",
            "Lasso_1se": "Yes" if f in lasso_res["selected_1se"] else "No",
        })
    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(os.path.join(TABLE_DIR, "table2b_variable_selection_comparison.csv"), index=False, encoding="utf-8-sig")

    # Model performance summary across selection methods
    perf_rows = []
    for m_name, cols in [
        ("Full Model (17 vars)", list(X_full.columns)),
        ("Stepwise (p<0.05)", sel_step),
        ("AIC Optimal", sel_aic),
        ("BIC Optimal", sel_bic),
        ("Lasso (lambda_min)", lasso_res["selected_min"]),
        ("Lasso (lambda_1se)", lasso_res["selected_1se"]),
    ]:
        r = fit_ols(X_full[cols], y_full)
        max_vif = compute_vif(X_full[cols])["VIF"].max() if len(cols) > 1 else 1.0
        perf_rows.append({
            "model": m_name,
            "n_vars": len(cols),
            "R2": round(r["r2"], 4),
            "Adj_R2": round(r["adj_r2"], 4),
            "RMSE": round(r["rmse"], 4),
            "AIC": round(r["aic"], 2),
            "BIC": round(r["bic"], 2),
            "Max_VIF": round(max_vif, 2),
        })
    perf_df = pd.DataFrame(perf_rows)
    perf_df.to_csv(os.path.join(TABLE_DIR, "table2b_model_comparison.csv"), index=False, encoding="utf-8-sig")
    print("\n[Task 2b] Variable Selection Model Comparison:")
    print(perf_df.to_string(index=False))

    # Final Selected Model: AIC/Stepwise parsimonious model with HC3 robust SE
    final_cols = sel_aic
    res_final = fit_ols(X_full[final_cols], y_full)
    res_final["coef_df"].to_csv(os.path.join(TABLE_DIR, "table2b_final_model_hc3.csv"), index=False, encoding="utf-8-sig")

    # --- Figure 6: Residual Diagnostics (Residuals vs Fitted & Q-Q Plot) ---
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].scatter(res_full["y_hat"], res_full["resid"], alpha=0.55, s=24, color=PALETTE["blue"], edgecolor="white", lw=0.3)
    axes[0].axhline(0, color=PALETTE["red"], linestyle="--", lw=1.5)
    axes[0].set_xlabel(r"Fitted $\log_{10}(\mathrm{Citations} + 1)$")
    axes[0].set_ylabel("Residuals")
    axes[0].set_title(f"(a) Residuals vs Fitted (BP LM={lm_bp:.2f}, p={p_bp:.3e})")

    (osm, osr), (slope_qq, inter_qq, r_qq) = stats.probplot(res_full["resid"], dist="norm")
    axes[1].scatter(osm, osr, alpha=0.6, s=22, color=PALETTE["teal"])
    axes[1].plot(osm, slope_qq * osm + inter_qq, color=PALETTE["red"], linestyle="--", lw=1.6, label=f"Normal Line (r={r_qq:.3f})")
    axes[1].set_xlabel("Theoretical Quantiles")
    axes[1].set_ylabel("Ordered Residuals")
    axes[1].set_title("(b) Normal Q-Q Plot of OLS Residuals")
    axes[1].legend(frameon=False)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig6_regression_diagnostics.png"))
    plt.close()

    # --- Figure 7: Lasso 10-Fold CV Curve & Coefficient Path ---
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    log_lam = np.log10(lasso_res["lambdas"])
    axes[0].errorbar(log_lam, lasso_res["mean_mse"], yerr=lasso_res["se_mse"], fmt="-o", ms=3, color=PALETTE["navy"], ecolor=PALETTE["gray"], elinewidth=0.8)
    axes[0].axvline(np.log10(lasso_res["lam_min"]), color=PALETTE["red"], linestyle="--", lw=1.5, label=r"$\lambda_{\min}$")
    axes[0].axvline(np.log10(lasso_res["lam_1se"]), color=PALETTE["orange"], linestyle=":", lw=1.8, label=r"$\lambda_{1\mathrm{se}}$")
    axes[0].set_xlabel(r"$\log_{10}(\lambda)$")
    axes[0].set_ylabel("10-Fold CV MSE")
    axes[0].set_title("(a) Lasso Cross-Validation MSE Curve")
    axes[0].legend(frameon=False)

    top_idx = np.argsort(np.abs(lasso_res["path"][-1]))[-7:][::-1]
    for j in range(X_full.shape[1]):
        if j in top_idx:
            axes[1].plot(log_lam, lasso_res["path"][:, j], lw=1.8, label=X_full.columns[j])
        else:
            axes[1].plot(log_lam, lasso_res["path"][:, j], lw=0.8, color="#CBD5E0", alpha=0.7)
    axes[1].axvline(np.log10(lasso_res["lam_min"]), color=PALETTE["red"], linestyle="--", lw=1.2)
    axes[1].axvline(np.log10(lasso_res["lam_1se"]), color=PALETTE["orange"], linestyle=":", lw=1.5)
    axes[1].set_xlabel(r"$\log_{10}(\lambda)$")
    axes[1].set_ylabel("Standardized Coefficient")
    axes[1].set_title("(b) Lasso Regularization Path (Top 7 Highlighted)")
    axes[1].legend(frameon=False, fontsize=8, loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig7_lasso_cv_path.png"))
    plt.close()

    # -----------------------------------------------------------------------
    # 2(c) Post-2015 Subsample Stability Comparison (+ MICE Robustness)
    # -----------------------------------------------------------------------
    df_post15 = df[df["publication_year"] > 2015].copy()
    X_p15, y_p15, _ = build_design_matrix(df_post15, use_mice=False)
    # Drop any zero-variance columns in subsample if any
    valid_cols = [c for c in X_p15.columns if X_p15[c].std() > 0]
    res_p15 = fit_ols(X_p15[valid_cols], y_p15)
    res_p15["coef_df"].to_csv(os.path.join(TABLE_DIR, "table2c_post2015_ols_results.csv"), index=False, encoding="utf-8-sig")

    # MICE imputed full sample robustness check
    X_mice, y_mice, _ = build_design_matrix(df, use_mice=True)
    res_mice = fit_ols(X_mice, y_mice)

    print(f"\n[Task 2c] Post-2015 Subsample (>2015, n={res_p15['n']}): R^2 = {res_p15['r2']:.4f}, Adj R^2 = {res_p15['adj_r2']:.4f}, RMSE = {res_p15['rmse']:.4f}")
    print(f"[Task 2c] MICE Robustness (n={res_mice['n']}): R^2 = {res_mice['r2']:.4f}, Adj R^2 = {res_mice['adj_r2']:.4f}")

    # Stability comparison table for core predictors
    core_feats = [
        "log10_parameters", "log10_compute", "publication_year",
        "is_open_weights", "is_frontier_model",
        "org_Industry_Only", "org_Industry_Academia"
    ]
    stab_rows = []
    for f in core_feats:
        r_f = res_full["coef_df"].loc[res_full["coef_df"]["feature"] == f].iloc[0]
        r_p = res_p15["coef_df"].loc[res_p15["coef_df"]["feature"] == f].iloc[0]
        r_m = res_mice["coef_df"].loc[res_mice["coef_df"]["feature"] == f].iloc[0]
        stab_rows.append({
            "feature": f,
            "full_coef": round(r_f["coef"], 4),
            "full_p_hc3": round(r_f["p_hc3"], 4),
            "post2015_coef": round(r_p["coef"], 4),
            "post2015_p_hc3": round(r_p["p_hc3"], 4),
            "mice_coef": round(r_m["coef"], 4),
            "mice_p_hc3": round(r_m["p_hc3"], 4),
        })
    stab_df = pd.DataFrame(stab_rows)
    stab_df.to_csv(os.path.join(TABLE_DIR, "table2c_stability_comparison.csv"), index=False, encoding="utf-8-sig")
    print("\n[Task 2c] Core Coefficient Stability (Full vs Post-2015 vs MICE):")
    print(stab_df.to_string(index=False))

    # --- Figure 8: Coefficient Stability Forest Plot (Full vs Post-2015) ---
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    y_pos = np.arange(len(core_feats))
    offset = 0.16

    for idx_f, f in enumerate(core_feats):
        rf = res_full["coef_df"].loc[res_full["coef_df"]["feature"] == f].iloc[0]
        rp = res_p15["coef_df"].loc[res_p15["coef_df"]["feature"] == f].iloc[0]
        ax.errorbar(rf["coef"], idx_f - offset,
                    xerr=[[rf["coef"] - rf["ci95_low_hc3"]], [rf["ci95_high_hc3"] - rf["coef"]]],
                    fmt="o", color=PALETTE["navy"], capsize=4, lw=1.8, ms=6,
                    label=f"Full Sample (n={res_full['n']})" if idx_f == 0 else "")
        ax.errorbar(rp["coef"], idx_f + offset,
                    xerr=[[rp["coef"] - rp["ci95_low_hc3"]], [rp["ci95_high_hc3"] - rp["coef"]]],
                    fmt="s", color=PALETTE["orange"], capsize=4, lw=1.8, ms=6,
                    label=f"Post-2015 Sample (n={res_p15['n']})" if idx_f == 0 else "")

    ax.axvline(0, color=PALETTE["red"], linestyle="--", lw=1.2, alpha=0.8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(core_feats)
    ax.invert_yaxis()
    ax.set_xlabel(r"Regression Coefficient on $\log_{10}(\mathrm{Citations} + 1)$ (with 95% HC3 CI)")
    ax.set_title("Core Coefficient Stability: Full Sample vs. Post-2015 Subsample")
    ax.legend(frameon=False, loc="lower left")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig8_coefficient_stability.png"))
    plt.close()

    print("\n" + "=" * 72)
    print("TASK 2 COMPLETE! Saved tables & figures (fig6, fig7, fig8).")
    print("=" * 72)


if __name__ == "__main__":
    main()
