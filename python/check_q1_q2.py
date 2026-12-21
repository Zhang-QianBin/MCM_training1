"""Check Task A's fixed training release after running scripts 01 and 02."""
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"


def table(stem):
    return pd.read_csv(TABLES / (stem + ".csv"))


def check_observations(df):
    raw = pd.read_csv(ROOT / "data/local/notable_ai_models(1950-2026).csv")
    assert df.shape == (1102, 74) and raw.shape == (1102, 62)
    pd.testing.assert_frame_equal(df.iloc[:, :62], raw, check_exact=False, rtol=1e-10)
    days = pd.to_datetime(raw.publication_date)
    assert days.between("1950-07-02", "2026-11-10").all()
    assert days.dt.year.eq(raw.publication_year).all() and raw.model.is_unique
    grouped = table("table1a_missing_by_group")
    assert set(grouped.dimension) == {"publication_year", "era_bin", "org_category", "is_open_weights"}
    for _, g in grouped.groupby("dimension"):
        assert not g.duplicated(["field", "group"]).any()
        assert g.groupby("field").group_n.sum().eq(len(raw)).all()
        np.testing.assert_array_equal(g.groupby("field").missing.sum().loc[raw.columns], raw.isna().sum())
    assert df.anomaly_flag.sum() == 31 and len(table("table1a_outliers_audit")) == 41
    counts = table("table1c_weight_comparisons").set_index("field")
    for name, pair in {"parameters": (317, 275), "training_compute_flop": (236, 213),
                       "citations": (212, 226)}.items():
        a, b = [raw.loc[raw.is_open_weights.eq(flag), name].dropna() for flag in (True, False)]
        row = counts.loc[name]
        assert pair == (len(a), len(b)) == (row.n_open, row.n_nonopen)
        np.testing.assert_allclose([a.median(), b.median()], [row.median_open, row.median_nonopen])
    known = df.dropna(subset=["parameters", "training_compute_flop", "citations"])
    recent = known[known.publication_year > 2015]
    assert (len(known), known.is_open_weights.isna().sum(), known.citations.eq(0).sum()) == (316, 44, 2)
    assert (len(recent), recent.is_open_weights.isna().sum()) == (272, 7)
    diag = table("table2b_diagnostics").iloc[0]
    np.testing.assert_allclose([diag.r2, diag.bp_p, diag.qq_correlation, diag.log_scale_correlation],
                               [0.365515, 0.012182, 0.996760, 0.867059], atol=2e-6)
    selected = table("table2b_variable_selection_comparison")
    assert selected.Stepwise_p05.equals(selected.AIC_opt) and selected.AIC_opt.eq("Yes").sum() == 9
    assert selected.Lasso_1se.equals(selected.BIC_opt) and selected.BIC_opt.eq("Yes").sum() == 7


def check_pooling():
    # Reconstruct every scalar test from 20 separate estimates and their HC3 SEs.
    runs = table("table2c_mi_draws")
    beta = runs.pivot(index="feature", columns="draw", values="coef")
    se = runs.pivot(index="feature", columns="draw", values="se_hc3")
    assert beta.shape == (18, 20) and beta.notna().all().all() and (se > 0).all().all()
    pooled = table("table2c_mi_pooled").set_index("feature").loc[beta.index]
    assert pooled.m.eq(20).all()
    average = beta.mean(axis=1)
    within = se.pow(2).mean(axis=1)
    extra = 1.05 * beta.var(axis=1, ddof=1)
    total = within + extra
    degrees = 19 * (1 + within / extra) ** 2
    p = 2 * stats.t.sf(abs(average) / np.sqrt(total), degrees)
    np.testing.assert_allclose(pooled.coef, average, atol=1e-10)
    np.testing.assert_allclose(pooled.se_pooled, np.sqrt(total), rtol=1e-8)
    np.testing.assert_allclose(pooled.p_pooled, p, atol=1e-10)
    margin = stats.t.ppf(0.975, degrees) * np.sqrt(total)
    np.testing.assert_allclose(pooled.ci95_low, average - margin, atol=1e-9)
    np.testing.assert_allclose(pooled.ci95_high, average + margin, atol=1e-9)
    checks = table("table2c_mi_seed_check")
    assert checks.groupby("seed").size().to_dict() == {2027: 18, 2028: 18, 2029: 18}
    assert checks.query("feature == 'is_open_weights'").coef.gt(0).all()
    assert checks.query("feature == 'publication_year'").p_pooled.gt(.05).all()
    return pooled


def check_policy_counts(df):
    for start, end, expected in [(2015, 2019, (121, 237)), (2023, 2025, (70, 328))]:
        f = df[df.publication_year.between(start, end) & df.organization_type.notna()]
        assert (f.has_academia.sum(), len(f)) == expected
    usa = "United States of America"
    for f, expected in [(df, (1082, 662, 577, 710, 168)), (df[df.is_frontier_model], (116, 86, 84, 87, 5))]:
        countries = [{v.strip() for v in row.split(";") if v.strip()} for row in f.countries.dropna()]
        got = (len(countries), f.primary_country.eq(usa).sum(), sum(c == {usa} for c in countries),
               sum(usa in c for c in countries), sum(len(c) > 1 for c in countries))
        assert got == expected, got
        share = sum(1 / len(c) for c in countries if usa in c) / len(countries)
        assert round(100 * share, 1) == (59.1 if len(f) == 1102 else 73.7)


def check_papers(pooled):
    for q, n in [(1, 5), (2, 3)]:
        paper = ROOT / "docs" / f"q{q}" / "paper.md"
        text = paper.read_text(encoding="utf-8")
        links = re.findall(r"!\[.*?\]\(([^)]+)\)", text)
        assert len(set(links)) == n
        assert all((paper.parent / path).stat().st_size > 1000 for path in links)
    # Table 5 must match the three different sources of coefficient estimates.
    observed = table("table2a_full_ols_results").set_index("feature")
    recent = table("table2c_post2015_ols_results").set_index("feature")
    rows = [s for s in text.splitlines() if s.startswith("| `")]
    assert len(rows) == 6
    for row in rows:
        label, *cells = [s.strip() for s in row.split("|")[1:-1]]
        feature = label.strip("`")
        assert len(cells) == 3
        for cell, frame in zip(cells, [observed, recent, pooled]):
            fit = frame.loc[feature]
            p = fit["p_pooled" if frame is pooled else "p_hc3"]
            value = "$<0.001$" if p < .001 else f"{p:.4f}"
            assert cell == f"${fit.coef:+.4f}$ ({value})", (feature, cell)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so the acceptance assertions are active")
    data = pd.read_csv(ROOT / "data/models_clean.csv")
    check_observations(data)
    pooled = check_pooling()
    check_policy_counts(data)
    check_papers(pooled)
    print("Task A checks passed: observations, missingness, models, pooled MI, Q5, Table 5 and 8 figures.")
