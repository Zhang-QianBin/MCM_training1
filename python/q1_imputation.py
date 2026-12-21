"""Shared stochastic chained equations for Q1 descriptions and Q2 sensitivity."""
import numpy as np
import pandas as pd

TARGETS = ["log10_parameters", "log10_training_compute_flop", "log10_citations_p1"]
AUXILIARY = [
    "publication_year", "domain_grouped", "org_category", "is_frontier_model",
    "has_industry", "has_academia", "log10_training_dataset_size",
]


def run_mice_imputation(df, target_cols, aux_cols, m=5, max_iter=15, seed=42, lower_bounds=None):
    """
    Bayesian Ridge-like stochastic chained equations imputation on log10 scale.
    - Predictors: other target_cols + one-hot encoded aux_cols (remaining aux NaNs filled with median).
    - Posterior draw: Inverse-Chi-Square for residual variance + Multivariate Normal for beta + Gaussian noise.
    - Physical lower bounds (if provided) are applied per draw to prevent non-physical values (e.g. parameters < 1).
    - The cellwise mean is a descriptive summary only. Use the separate draws for inference.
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

    return imputed_runs, sum(imputed_runs) / m
