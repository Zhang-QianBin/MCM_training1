"""Q3(c) Conditional training-compute comparisons on the Task A snapshot."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm, t
from threadpoolctl import threadpool_limits

from frontier import D, F, H, O, P, REV, ROOT, T, design, group_ids, load_table

ANCHORS = (1e9, 1e10, 1e11)
CODE = "training_code_accessibility"


def overlap(frame, tail=.05):
    by = frame.groupby(O)[P]
    lo, hi = by.quantile(tail).max(), by.quantile(1-tail).min()
    if by.ngroups != 2 or lo >= hi:
        raise ValueError("Need two groups with overlapping parameter ranges")
    return frame.loc[frame[P].between(lo, hi)].copy(), lo, hi


def matrix(frame, spec):
    x = design(frame).rename(columns={"log2_parameters": "p", "log2_compute": "f",
                                      "open_weights": "opened", "language": "lang"})
    X = pd.DataFrame(dict(intercept=1., scale=x.p, opened=x.opened,
                          interaction=x.p*x.opened), index=x.index)
    if spec == "same_cell":
        cells = frame[T].astype(str) + "_" + frame[D]
        X = X.join(pd.get_dummies(cells, drop_first=True, dtype=float))
    else:
        X["year"] = x.year
        if spec == "quadratic_year":
            X["year2"] = x.year**2
        if spec != "language":
            X = X.join(x[["lang", "vision"]])
    X = X.join(x[["industry", "academia"]])
    if X.isna().any().any() or np.linalg.matrix_rank(X.to_numpy()) != X.shape[1]:
        raise ValueError("Check design matrix: " + spec)
    return X, x.f.to_numpy()


def estimate(X, y, groups):
    """OLS with HC3 and a separate group sandwich (CR1) check."""
    n, k = X.shape
    M = np.linalg.pinv(X)
    beta = M @ y
    resid = y - X @ beta
    leverage = (X*M.T).sum(axis=1)
    if leverage.max() >= 1 - 1e-9:
        raise ValueError("Unit leverage. Revisit sparse categories.")
    influence = M * (resid / (1 - leverage))
    hc3 = influence @ influence.T
    g = np.unique(groups, return_inverse=True)[1]
    m = g.max()+1
    sums = np.zeros((m, k))
    np.add.at(sums, g, (M * resid).T)
    cr1 = (sums.T @ sums) * m/(m-1) * (n-1)/(n-k)
    mse = (resid @ resid) / (n-k)
    cook = (resid**2 / (k*mse)) * leverage / (1-leverage)**2
    return beta, hc3, cr1, resid, leverage, cook


def contrast(beta, V, p, cutoff):
    # c' beta = delta + theta log2(P / 10^10); include covariance of both terms.
    c = np.zeros(len(beta))
    c[2:4] = [1, np.log2(p/1e10)]
    effect = c @ beta
    se = np.sqrt(c @ V @ c)
    return np.exp2([effect, effect-cutoff*se, effect+cutoff*se])


def nearest_counts(frame, p):
    v = frame.loc[frame[P].between(p/2, 2*p), O]
    return int(v.sum()), int(len(v)-v.sum())


def analyze(d, out):
    full = d.dropna(subset=[P, F, T, D, H, O]).copy()
    main, lo, hi = overlap(full)
    ids = pd.Series(group_ids(d), index=d.index)
    counts = main.groupby([T, D])[O].agg(["size", "sum"]).astype(int)
    counts["closed"] = counts["size"] - counts["sum"]
    counts["eligible"] = counts[["sum", "closed"]].min(axis=1) >= 2
    counts.rename(columns={"sum": "open"}).to_csv(out/"year_domain.csv")
    mask = pd.MultiIndex.from_frame(main[[T,D]]).isin(counts.index[counts.eligible])
    # Focus the strict openness contrast on records with concordant declarations.
    both = (full[O].eq(True) & full[CODE].eq("Open source"))
    neither = (full[O].eq(False) & full[CODE].eq("Unreleased"))
    strict, strict_lo, strict_hi = overlap(full[both | neither])
    samples = {
        "primary": main, "same_cell": main[mask],
        "language": main[main[D].eq("Language")],
        "no_finetune": main[~main.is_finetune],
        "no_speculative": main[main.confidence.ne("Speculative")],
        "no_known_sparse": main[~main.active_parameters.lt(main[P])],
        "quadratic_year": main, "strict": strict, "untrimmed": full,
    }
    audit = d[["model", T, D, P, F, O, "has_industry", "has_academia"]].copy()
    audit["proxy_group"] = ids
    audit["missing_scale"] = d[[P,F]].isna().any(axis=1)
    audit["missing_open"] = d[O].isna()
    audit["missing_control"] = d[[T,D,H]].isna().any(axis=1)
    coef, fits, anchors, curves = [], [], [], []
    z = norm.ppf(.975)
    multi = norm.ppf(1-.05/(2*len(ANCHORS)))
    for name, frame in samples.items():
        audit[name] = d.index.isin(frame.index)
        x, y = matrix(frame, name)
        X = x.to_numpy()
        groups = ids.loc[frame.index].to_numpy()
        m = len(np.unique(groups))
        beta, V, G, resid, lev, cooks = estimate(X, y, groups)
        se = np.sqrt(np.diag(V))
        for variable, val, sd in zip(x.columns, beta, se):
            coef.append(dict(scenario=name, term=variable, beta=val, se_hc3=sd,
                             low=val-z*sd, high=val+z*sd))
        fits.append(dict(scenario=name, n=len(frame), n_open=int(frame[O].sum()),
                         n_closed=len(frame)-int(frame[O].sum()), groups=m,
                         slope_closed=beta[1], slope_open=beta[1]+beta[3],
                         interaction=beta[3], se_hc3=se[3],
                         p_hc3=2*norm.sf(abs(beta[3]/se[3])),
                         r2=1-resid@resid/((y-y.mean())**2).sum(),
                         max_leverage=lev.max(), max_cook=cooks.max()))
        limits = frame.groupby(O)[P].agg(["min", "max"])
        support = limits["min"].max(), limits["max"].min()
        fits[-1].update(min_common=support[0], max_common=support[1])
        for p in ANCHORS:
            n1, n0 = nearest_counts(frame, p)
            if not support[0] <= p <= support[1] or min(n0, n1) == 0:
                continue
            ratio, low, high = contrast(beta, V, p, z)
            _, adj_lo, adj_hi = contrast(beta, V, p, multi)
            _, cr_lo, cr_hi = contrast(beta, G, p, t.ppf(.975, m-1))
            anchors.append(dict(scenario=name, parameters=p, ratio=ratio,
                                low=low, high=high, bonf_low=adj_lo, bonf_high=adj_hi,
                                cluster_low=cr_lo, cluster_high=cr_hi,
                                nearby_open=n1, nearby_closed=n0))
        if name == "primary":
            diag = frame[["model", P,F,O,T,D]].copy()
            diag["fitted_log2"] = X@beta
            diag["residual_log2"], diag["leverage"], diag["cook"] = resid, lev, cooks
            # Marginalize on the log scale over one common covariate distribution.
            for p in np.geomspace(*support, 201):
                row = X.mean(axis=0)
                row[1] = np.log2(p/1e10)
                row[2:4] = 0
                closed = np.exp2(row @ beta)
                ratio, lower, upper = contrast(beta, V, p, z)
                _, slo, shi = contrast(beta, V, p, np.sqrt(chi2.ppf(.95, 2)))
                curves.append(dict(parameters=p, closed=closed, opened=closed*ratio,
                                   ratio=ratio, low=lower, high=upper,
                                   simultaneous_low=slo, simultaneous_high=shi))
            # Each row of this matrix is the exact OLS solution omitting one record.
            loo = beta[None,:] - deletion_effects(X, resid, lev)
            for p in ANCHORS:
                diag[f"ratio_without_row_{int(p)}"] = np.exp2(
                    loo[:,2]+loo[:,3]*np.log2(p/1e10))
            diag.sort_values("cook", ascending=False).to_csv(out/"diagnostics.csv", index=False)
    audit.to_csv(out/"sample_audit.csv", index=False)
    fits, anchors, curves = map(pd.DataFrame, (fits, anchors, curves))
    for stem, table in [("models", fits), ("coefficients", pd.DataFrame(coef)),
                        ("contrasts", anchors), ("curves", curves)]:
        table.to_csv(out/(stem+".csv"), index=False, float_format="%.12g")
    print(fits.round(4).to_string(index=False))
    print(anchors.round(4).to_string(index=False))
    return main, curves, anchors, dict(lower=lo, upper=hi, strict_lower=strict_lo,
                                       strict_upper=strict_hi, cells=int(counts.eligible.sum()))


def deletion_effects(X, resid, lev):
    return np.linalg.pinv(X).T * (resid/(1-lev))[:, None]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--data", type=Path, help="Optional local Task A table")
    cli.add_argument("--raw", type=Path, help="Optional original CSV for cross-check")
    cli.add_argument("--out", type=Path, default=ROOT/"outputs/q3c")
    args = cli.parse_args()
    d, digest = load_table(args.data, args.raw)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(out.resolve()/".mpl-cache"))
    with threadpool_limits(limits=1):
        sample, curves, anchors, meta = analyze(d, out)
    from plot_q3c import draw
    draw(sample, curves, anchors, out)
    meta.update(input_revision=REV if not args.data else "local", sha256=digest,
                raw_checked=bool(args.raw), numpy=np.__version__, pandas=pd.__version__)
    (out/"run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
