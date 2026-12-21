"""Additional evidence behind the limitations in the three Q3 sections."""
import argparse
import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from scipy.stats import t
from sklearn.cluster import KMeans
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import adjusted_rand_score, average_precision_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from threadpoolctl import threadpool_limits

from frontier import (D, F, H, O, P, ROOT, SEED, T, Y, classifier,
                      design, evaluate, group_ids, input_source, load_table)
from cluster import partition
from open_gap import CODE, overlap

ACTIVE = "active_parameters"


def screening(d, a, out):
    """Pair all feature sets on precisely the same held-out model groups."""
    groups = pd.Series(group_ids(d), index=d.index).loc[a.index].to_numpy()
    x, y = design(a), a[Y].astype(int).to_numpy()
    features = dict(full=x, compute_year=x[["log2_compute", "year"]],
                    no_compute=x.drop(columns="log2_compute"))
    records = []
    for seed in range(SEED, SEED+30):
        folds = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
        scores = {key: np.full(len(a), np.nan) for key in features}
        for train, test in folds.split(x, y, groups):
            assert not np.intersect1d(groups[train], groups[test]).size
            assert len(np.unique(y[train])) == 2
            for key, predictors in features.items():
                assert np.isnan(scores[key][test]).all()
                model = classifier(True).fit(predictors.iloc[train], y[train])
                scores[key][test] = model.predict_proba(predictors.iloc[test])[:, 1]
        assert all(np.isfinite(v).all() for v in scores.values())
        ap = {k: average_precision_score(y, v) for k, v in scores.items()}
        records.append(dict(seed=seed, **ap, gain=ap["full"]-ap["compute_year"]))
    trials = pd.DataFrame(records)
    trials.to_csv(out/"grouped_ap.csv", index=False)
    print("Paired grouped AP, full wins:", (trials.gain > 0).sum())
    print(trials.drop(columns="seed").quantile([0, .25, .5, .75, 1]).round(5))
    # The time split was previously examined in Q3(a), so it is a sensitivity
    # analysis, not a fresh external test. Keep the 0.50 rule unchanged.
    early = a[T].le(2022).to_numpy()
    splits = {
        "stratified": list(StratifiedKFold(5, shuffle=True, random_state=SEED).split(x, y)),
        "2023_2026": [(np.flatnonzero(early), np.flatnonzero(~early))],
    }
    checks, predictions = [], []
    for split, folds in splits.items():
        for key, predictors in features.items():
            pred, result = evaluate(key, a, folds, omit=list(x.columns.difference(predictors.columns)))
            checks.append(dict(split=split, **result))
            predictions.append(pred.assign(split=split))
    stats = pd.DataFrame(checks)
    stats.to_csv(out/"screening.csv", index=False)
    pd.concat(predictions).to_csv(out/"screening_predictions.csv", index=False)
    print(stats.round(4).to_string(index=False))
    return trials


def scale_profiles(d, out):
    """Check effective dimension and measure active-parameter coverage by group."""
    b = d.dropna(subset=[P, F]).copy()
    labels, _, _ = partition(b, [P, F], 2, False)
    b["scale"] = labels.cluster
    log = np.log10(b[[P, F]])
    z = (log-log.mean())/log.std(ddof=0)
    # For two standardized, positively correlated variables, PC1 is their
    # normalized sum. Refit K-means on PC1 alone using the same starts count.
    axis = z.sum(axis=1)/np.sqrt(2)
    fraction = axis.var(ddof=0)/2
    km = KMeans(2, n_init=30, random_state=SEED, algorithm="lloyd").fit(
        axis.to_numpy()[:, None])
    b["pc_group"] = 1 + (km.labels_ == km.cluster_centers_.ravel().argmax()).astype(int)
    assert b[ACTIVE].dropna().gt(0).all() and not b[ACTIVE].gt(b[P]).any()
    b["fraction"] = b[ACTIVE]/b[P]
    b["activation"] = np.select([b.fraction.lt(1), b.fraction.eq(1)],
                                 ["partial", "equal"], default="unknown")
    b["flop_per_total"] = b[F]/b[P]
    b["flop_per_active"] = b[F]/b[ACTIVE]
    columns = ["model", T, D, P, F, ACTIVE, "scale", "pc_group", "activation",
               "fraction", "flop_per_total", "flop_per_active"]
    b[columns].to_csv(out/"activation_audit.csv", index=False)
    prof = b.groupby(["scale", "activation"]).agg(
        n=("model", "size"), year=(T, "median"), parameters=(P, "median"),
        active_fraction=("fraction", "median"), flop_per_total=("flop_per_total", "median"),
        flop_per_active=("flop_per_active", "median")).reset_index()
    prof.to_csv(out/"activation_profiles.csv", index=False)
    ari = adjusted_rand_score(b.scale, b.pc_group)
    print("PC1 fraction, ARI, changes:", fraction, ari, b.scale.ne(b.pc_group).sum())
    print(prof.to_string(index=False))
    return dict(pc1_fraction=float(fraction), pc1_ari=float(ari),
                changed=int(b.scale.ne(b.pc_group).sum()))


def within_cells(frame, width, shift):
    # Log2 bins anchored at one billion parameters. Shift is in bin widths.
    band = np.floor(np.log2(frame[P]/1e9)/width + shift).astype(int)
    code = frame.groupby([T, D, band.rename("band")]).ngroup()
    include = frame.groupby(code)[O].transform("nunique").eq(2)
    w = frame.loc[include].copy()
    w["cell"] = code.loc[include]
    w["band"] = band.loc[include]
    # Fixed intercept per cell. Adjust remaining size and affiliation differences.
    x = design(w)
    dummy = pd.get_dummies(w.cell, dtype=float)
    names = ["open_weights", "log2_parameters", "industry", "academia"]
    A = np.column_stack([x[names], dummy])
    y = x.log2_compute.to_numpy()
    n, k = A.shape
    g = dummy.shape[1]
    if np.linalg.matrix_rank(A) != k or g < 2 or k >= n:
        raise ValueError("Insufficient within-cell variation")
    inv = np.linalg.pinv(A)
    beta = inv @ y
    # CR1 with one cluster per retained cell. Count all fixed effects.
    scores = dummy.to_numpy().T @ ((y - A@beta) * inv[0])
    se = np.sqrt(scores @ scores * g/(g-1) * (n-1)/(n-k))
    radius = se * t.ppf(.975, g-1)
    # Independently remove each cell mean and refit by least squares.
    demean = x[names+["log2_compute"]] - x[names+["log2_compute"]].groupby(w.cell).transform("mean")
    alt = np.linalg.lstsq(demean[names], demean.log2_compute, rcond=None)[0]
    np.testing.assert_allclose(alt, beta[:4], atol=1e-9)
    assert w.groupby("cell")[O].nunique().eq(2).all()
    assert w.groupby("cell")[T].nunique().eq(1).all()
    assert w.groupby("cell")[D].nunique().eq(1).all()
    span = w.groupby("cell")[P].max()/w.groupby("cell")[P].min()
    assert span.max() <= 2**width + 1e-9
    row = dict(pool=len(frame), n=n, cells=g, n_open=int(w[O].sum()),
               n_nonopen=int((w[O]==False).sum()), width=width, shift=shift,
               ratio=2**beta[0], low=2**(beta[0]-radius), high=2**(beta[0]+radius),
               se_log2=se, year_min=w[T].min(), year_max=w[T].max(),
               largest_cell=w.cell.value_counts().max(), max_size_ratio=span.max())
    return row, w[["model", T, D, O, P, F, "cell", "band", CODE, ACTIVE]]


def matched_scales(a, out):
    main = overlap(a)[0]
    strict = a[(a[O].eq(True) & a[CODE].eq("Open source")) |
               (a[O].eq(False) & a[CODE].eq("Unreleased"))]
    scenarios = {
        "factor_two": (main, 1, 0),
        "narrow": (main, .5, 0),
        "shifted": (main, 1, .5),
        "exclude_partial": (main[~main[ACTIVE].lt(main[P])], 1, 0),
        "strict": (overlap(strict)[0], 1, 0),
    }
    rows, audits = [], []
    for name, (frame, width, shift) in scenarios.items():
        record, audit = within_cells(frame, width, shift)
        rows.append(dict(scenario=name, **record))
        audits.append(audit.assign(scenario=name))
    results = pd.DataFrame(rows)
    results.to_csv(out/"within_cells.csv", index=False)
    pd.concat(audits).to_csv(out/"cell_members.csv", index=False)
    print(results.round(4).to_string(index=False))
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT/"outputs/q3_limits")
    parser.add_argument("--raw", type=Path, help="Optional original problem CSV")
    parser.add_argument("--data", type=Path, help="Optional local Task A CSV")
    args = parser.parse_args()
    d, digest = load_table(args.data, args.raw)
    a = d.dropna(subset=[P, F, T, D, H, O])
    if digest != "55dedf8e5955929f1dfaef8a58c46fc6916b49897faee2a69979a98f4f7c8f31":
        raise ValueError("Use the Task A snapshot cited in the manuscript")
    args.out.mkdir(exist_ok=True, parents=True)
    warnings.simplefilter("error", ConvergenceWarning)
    with threadpool_limits(limits=1):
        trials = screening(d, a, args.out)
        profile = scale_profiles(d, args.out)
        results = matched_scales(a, args.out)
    assert np.isclose(trials.full.iloc[0], .85912195895)
    assert len(trials) == 30 and len(a) == 401
    assert results.n.iloc[0] == 143 and results.cells.iloc[0] == 41
    meta = dict(sha256=digest, input_source=input_source(args.data),
                raw_checked=bool(args.raw), first_seed=SEED, repeats=len(trials), **profile)
    (args.out/"run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Q3 additional checks passed.")


if __name__ == "__main__":
    main()
