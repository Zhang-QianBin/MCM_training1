"""Problem 3(b): observed-scale clustering and matched sensitivity comparisons."""
import argparse
import json
import os
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_samples
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from frontier import D, F, O, P, REV, ROOT, SEED, T, Y, load_table

COST = "training_compute_cost_2023_usd"
SIZE = "training_dataset_size"
BASE = (P, F)
CANDIDATES = range(2, 7)
REPEATS = 30
N_INIT = 30


def fit(raw, k, seed=SEED):
    # Fit the scaler again on each subsample rather than using moments from all rows.
    scale = StandardScaler().fit(raw)
    z = scale.transform(raw)
    model = KMeans(k, random_state=seed, n_init=N_INIT, algorithm="lloyd").fit(z)
    return scale, model, z


def partition(frame, features, k, evaluate_stability):
    raw = np.log10(frame[list(features)].to_numpy(dtype=float))
    if not np.isfinite(raw).all() or (np.ptp(raw, axis=0) == 0).any():
        raise ValueError("Each feature needs positive values and nonzero variation")
    _, model, z = fit(raw, k)
    # K-means IDs are arbitrary. Sort the IDs by training compute centroid.
    order = np.argsort(model.cluster_centers_[:, 1])
    labels = np.argsort(order)[model.labels_] + 1
    dist = model.transform(z)[:, order]
    sil = silhouette_samples(z, labels)
    nearest_two = np.sort(dist, axis=1)[:, :2]
    members = pd.DataFrame({
        "model": frame.model, "cluster": labels,
        "distance": nearest_two[:, 0], "gap": nearest_two[:, 1] - nearest_two[:, 0],
        "silhouette": sil,
    }, index=frame.index)
    values = []
    if evaluate_stability:
        rng = np.random.default_rng(SEED)
        for trial in range(REPEATS):
            ids = rng.choice(len(raw), int(.8 * len(raw)), replace=False)
            scaler, other, _ = fit(raw[ids], k, trial)
            alt = other.predict(scaler.transform(raw))
            values.append(adjusted_rand_score(labels, alt))
    scores = dict(k=k, n=len(raw), inertia=model.inertia_, silhouette=sil.mean(),
                  min_n=np.bincount(labels)[1:].min(), negative_sil=int((sil < 0).sum()))
    if values:
        scores.update(zip(("ari_q1", "ari_median", "ari_q3"), np.quantile(values, [.25, .5, .75])))
    return members, scores, values


def profile(frame, members):
    """Summarize in physical units. Open proportion uses known statuses only."""
    results = []
    for code, rows in members.groupby("cluster"):
        g = frame.loc[rows.index]
        known = g[O].dropna().astype(bool)
        counts = g[D].value_counts()
        rep = rows.loc[rows.distance.idxmin(), "model"]
        item = dict(cluster=code, n=len(g), representative=rep,
                    top_domain=counts.index[0], top_domain_n=counts.iloc[0],
                    frontier_n=int(g[Y].sum()), open_n=int(known.sum()),
                    known_n=len(known), language_n=int(g[D].eq("Language").sum()),
                    median_flop_per_parameter=(g[F] / g[P]).median())
        for short, col in [("year", T), ("params", P), ("flop", F), ("cost", COST)]:
            item[short + "_n"] = g[col].count()
            for q, name in [(.25, "q1"), (.5, "median"), (.75, "q3")]:
                item[short + "_" + name] = g[col].quantile(q)
        results.append(item)
    return results


def analyze(data, output):
    # No labels, MICE-filled scales, release dates, or access flags in the distance.
    good = {c: data[c].gt(0) & np.isfinite(data[c]) for c in (*BASE, COST, SIZE)}
    pool = data[good[P] & good[F]]
    priced = pool.loc[good[COST].loc[pool.index]]
    four = priced.loc[good[SIZE].loc[priced.index]]
    lang = four[four[D] == "Language"]
    audit = data[["model", T, D]].copy()
    for col, mask in good.items():
        audit["usable_" + col] = mask
    for name, subset in [("base", pool), ("cost", priced), ("four", four), ("language", lang)]:
        audit[name] = audit.index.isin(subset.index)
    audit.to_csv(output / "sample_audit.csv", index=False)
    if min(len(lang), len(priced), len(pool)) < 10:
        raise ValueError("Insufficient data for planned contrasts. Review sample_audit.csv")

    scores, profiles, trials, tables, pairs = [], [], [], {}, []
    def add(name, frame, features, k, stability=False):
        members, row, values = partition(frame, features, k, stability)
        tables[name] = members.assign(scenario=name)
        scores.append(dict(scenario=name, features="|".join(features), **row))
        profiles.extend(dict(scenario=name, **p) for p in profile(frame, members))
        trials.extend(dict(scenario=name, repeat=j, ari=val) for j, val in enumerate(values))

    for k in CANDIDATES:
        add("base_" + str(k), pool, BASE, k, True)
    best = max(scores, key=lambda r: (r["silhouette"], -r["k"]))
    primary, k = best["scenario"], best["k"]
    def compare(left, right):
        # Compare exactly the same models. Refitting on a narrower sample can
        # change both the standardization and the centroids.
        m = tables[right]
        ref = tables[left].loc[m.index]
        assert ref.model.equals(m.model)
        pairs.append(dict(reference=left, alternative=right, n=len(m),
                          ref_classes=ref.cluster.nunique(),
                          ari=adjusted_rand_score(ref.cluster, m.cluster),
                          ordered_changes=int((ref.cluster != m.cluster).sum())))

    add("cost_2d", priced, BASE, k)
    add("cost_3d", priced, (*BASE, COST), k, True)
    compare(primary, "cost_2d")
    compare("cost_2d", "cost_3d")
    # Dataset size has no unit column. This is an exploratory within-domain
    # stress test only; never mix token and image counts across domains.
    add("lang_3d", lang, (*BASE, COST), k)
    add("lang_4d", lang, (*BASE, COST, SIZE), k, True)
    compare("lang_3d", "lang_4d")
    for name, mask in [("recent", pool[T] >= 2018),
                       ("no_speculative", pool.confidence.ne("Speculative")),
                       ("no_finetune", ~pool.is_finetune)]:
        add(name, pool.loc[mask], BASE, k)
        compare(primary, name)

    detail = pd.concat(tables.values()).join(data[[P, F, T, D, O, Y, COST, SIZE]])
    scan = pd.DataFrame(scores)
    summary = pd.DataFrame(profiles)
    changes = pd.DataFrame(pairs)
    for filename, table in [("assignments", detail), ("k_scan", scan), ("profiles", summary),
                            ("resampling", pd.DataFrame(trials)), ("contrasts", changes)]:
        table.to_csv(output / (filename + ".csv"), index=False, float_format="%.12g")
    print(scan.drop(columns="features").round(4).to_string(index=False))
    print(changes.round(4).to_string(index=False))
    print(summary[summary.scenario.isin([primary, "cost_3d", "lang_4d", "recent"])]
          .round(3).to_string(index=False))
    return primary, scan, detail, changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, help="Optional local copy of models_clean.csv")
    parser.add_argument("--raw", type=Path, help="Check the original 62 columns if supplied")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/q3b")
    args = parser.parse_args()
    d, sha = load_table(args.data, args.raw)
    args.out.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(args.out.resolve() / ".mpl-cache"))
    with threadpool_limits(limits=1):
        primary, scan, detail, changes = analyze(d, args.out)
    from plot_q3b import draw
    draw(primary, scan, detail, changes, args.out)
    meta = dict(input_revision=REV if not args.data else "local", sha256=sha,
                primary=primary, repeats=REPEATS, n_init=N_INIT, seed=SEED,
                raw_checked=bool(args.raw), python=platform.python_version(),
                sklearn=sklearn.__version__, pandas=pd.__version__, numpy=np.__version__)
    (args.out / "run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
