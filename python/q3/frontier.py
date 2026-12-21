"""Task B / Q3(a). Train only on observed predictors, never on A's MICE columns."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import warnings

import numpy as np
import pandas as pd
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             precision_recall_fscore_support, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "data" / "models_clean.csv"
P, F = "parameters", "training_compute_flop"
O, Y = "is_open_weights", "is_frontier_model"
T, D, H = "publication_year", "primary_domain", "organization_type"
SEED = 42
N_BOOT = 1000


def input_source(path):
    """Record the input without exposing a user-specific absolute path."""
    return DEFAULT_DATA.relative_to(ROOT).as_posix() if path is None else f"--data {Path(path).name}"


def load_table(path=None, raw=None):
    source = DEFAULT_DATA if path is None else Path(path)
    if not source.is_file():
        raise SystemExit(f"Missing Task A table: {source}. Supply --data PATH to models_clean.csv.")
    buf = source.read_bytes()
    d = pd.read_csv(io.BytesIO(buf))
    if not d.model.is_unique or d.model.isna().any():
        raise ValueError("Expected one row per model")
    if raw:
        original = pd.read_csv(raw)
        pd.testing.assert_frame_equal(
            original.set_index("model").sort_index(),
            d[original.columns].set_index("model").sort_index(),
            check_exact=False, rtol=1e-10, atol=1e-12)
    if not d[T].equals(pd.to_datetime(d.publication_date).dt.year.astype(d[T].dtype)):
        raise ValueError("publication_date / year mismatch")
    for name in [O, Y, "has_industry", "has_academia"]:
        if not d[name].dropna().isin([True, False]).all() or (name != O and d[name].isna().any()):
            raise ValueError("Invalid binary column: " + name)
    if not d.open_model_weights.fillna("?").equals(
            d[O].map({True: "Yes", False: "No"}).fillna("?")):
        raise ValueError("Open weights labels disagree")
    for col, flag in [(P, "parameters_source_flag"), (F, "compute_source_flag")]:
        v = d[col].dropna()
        if not (np.isfinite(v) & (v > 0)).all():
            raise ValueError("Check scale: " + col)
        if not d[col].notna().equals(d[flag].eq("observed")):
            raise ValueError("Check source: " + flag)
    for part, col in [("Industry", "has_industry"), ("Academia", "has_academia")]:
        known = d[H].notna()
        if not d.loc[known, H].str.contains(part).eq(d.loc[known, col]).all():
            raise ValueError("Check affiliation: " + col)
    return d, hashlib.sha256(buf).hexdigest()


def design(d, allow_unknown=False):
    # 变换后参数或计算量翻倍对应自变量增加 1。其余领域为参照。
    x = pd.DataFrame({
        "log2_parameters": np.log2(d[P] / 1e10),
        "log2_compute": np.log2(d[F]),
        "year": d[T] - 2020,
        "language": d[D].eq("Language"),
        "vision": d[D].eq("Vision"),
        "industry": d.has_industry,
        "academia": d.has_academia,
        "open_weights": d[O].eq(True),
    }, index=d.index)
    if allow_unknown:
        x["open_unknown"] = d[O].isna()
    elif d[O].isna().any():
        raise ValueError("Missing openness requires a separate indicator")
    return x.astype(float)


def group_ids(d):
    """近似家族。共享链接、论文标题或显式基座名称的模型形成连通分组。"""
    parent = {}
    def find(key):
        parent.setdefault(key, key)
        while key != parent[key]:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def name(s):
        return "model:" + s.strip().casefold()

    for row in d.itertuples():
        source = name(row.model)
        for key in ("link", "reference_title", "base_model"):
            s = getattr(row, key)
            if pd.isna(s) or s.strip().casefold() in {"", "unknown", "unspecified"}:
                continue
            other = name(s) if key == "base_model" else key + ":" + s.strip()
            parent[find(other)] = find(source)
    return pd.factorize(np.array([find(name(v)) for v in d.model]))[0]


def classifier(weighted):
    return make_pipeline(StandardScaler(), LogisticRegression(
        C=1.0, class_weight="balanced" if weighted else None, max_iter=3000,
        solver="lbfgs"))


def metrics(y, score):
    pred = score >= .50
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    p, r, f, _ = precision_recall_fscore_support(y, pred, average="binary",
                                                 zero_division=0)
    return dict(n=len(y), positives=int(y.sum()), prevalence=y.mean(),
                AP=average_precision_score(y, score), ROC_AUC=roc_auc_score(y, score),
                precision=p, recall=r, F1=f, TN=tn, FP=fp, FN=fn, TP=tp)


def evaluate(name, d, splits, weighted=True, omit=(), unknown=False):
    x = design(d, unknown).drop(columns=list(omit))
    y = d[Y].astype(int).to_numpy()
    score = np.full(len(d), np.nan)
    fold = np.zeros(len(d), int)
    for k, (train, test) in enumerate(splits, 1):
        if np.intersect1d(train, test).size or fold[test].any():
            raise ValueError("Train/test overlap")
        fit = classifier(weighted).fit(x.iloc[train], y[train])
        score[test] = fit.predict_proba(x.iloc[test])[:, 1]
        fold[test] = k
    if len(splits) > 1 and not fold.all():
        raise ValueError("Incomplete validation coverage")
    keep = fold > 0
    data = pd.DataFrame(dict(scenario=name, model=d.model.to_numpy(), fold=fold,
                             truth=y, score=score, predicted=(score >= .5).astype(int)))
    return data[keep], dict(scenario=name, **metrics(y[keep], score[keep]))


def odds_ratios(d, groups):
    # 还原标准化系数。整组抽样以保留组内关联，区间描述估计稳定性。
    x = design(d)
    arr, y = x.to_numpy(), d[Y].astype(int).to_numpy()
    def fit(idx):
        pipe = classifier(True).fit(arr[idx], y[idx])
        return pipe[1].coef_[0] / pipe[0].scale_
    point = fit(np.arange(len(y)))
    rng = np.random.default_rng(SEED)
    units = [np.flatnonzero(groups == i) for i in np.unique(groups)]
    boot = []
    for _ in range(N_BOOT):
        idx = np.concatenate([units[i] for i in rng.integers(len(units), size=len(units))])
        if np.unique(y[idx]).size == 2 and (np.ptp(arr[idx], axis=0) > 0).all():
            boot.append(fit(idx))
    low, high = np.quantile(np.exp(boot), [.025, .975], axis=0)
    return pd.DataFrame(dict(feature=x.columns, beta=point, OR=np.exp(point),
                             low=low, high=high, valid_draws=len(boot)))


def run(d, out):
    scale = d[[P, F]].notna().all(axis=1)
    known = scale & d[[D, H, T]].notna().all(axis=1)
    complete = known & d[O].notna()
    audit = d[["model", Y, T]].copy()
    for col in [P, F, D, H, O]:
        audit["missing_" + col] = d[col].isna()
    audit["extended"], audit["primary"] = known, complete
    audit["proxy_group"] = group_ids(d)
    audit.to_csv(out / "sample_audit.csv", index=False)
    a, ext = d[complete], d[known]
    y = a[Y].astype(int)
    groups = audit.loc[complete, "proxy_group"].to_numpy()
    def folds(t):
        return list(StratifiedKFold(5, shuffle=True, random_state=SEED).split(t, t[Y]))
    standard = folds(a)
    grouped = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED)
                   .split(a, y, groups))
    for tr, te in grouped:
        if np.intersect1d(groups[tr], groups[te]).size:
            raise ValueError("A family appears in both splits")
    past = a[T].to_numpy() <= 2022
    forward = [(np.flatnonzero(past), np.flatnonzero(~past))]
    results = [
        evaluate("plain", a, standard, weighted=False),
        evaluate("balanced", a, standard),
        evaluate("no_compute", a, standard, omit=["log2_compute"]),
        evaluate("grouped", a, grouped),
        evaluate("2023_2026", a, forward),
        evaluate("high_confidence", a[a.confidence.ne("Speculative")],
                 folds(a[a.confidence.ne("Speculative")])),
    ]
    # 已知 401 条保持原折号。加入未知样本时，仍只用各自的训练折。
    lookup = pd.Series(np.zeros(len(ext), int), index=ext.index)
    for k, (_, te) in enumerate(standard, 1):
        lookup.loc[a.index[te]] = k
    missing = ext[ext[O].isna()]
    for k, (_, te) in enumerate(folds(missing), 1):
        lookup.loc[missing.index[te]] = k
    joint = [(np.flatnonzero(lookup != k), np.flatnonzero(lookup == k)) for k in range(1, 6)]
    joined, overall = evaluate("unknown_included", ext, joint, unknown=True)
    results.append((joined, overall))
    for label, records in [("extended_matched", a), ("unknown_only", missing)]:
        part = joined[joined.model.isin(records.model)].copy()
        part["scenario"] = label
        results.append((part, dict(scenario=label, **metrics(part.truth, part.score))))
    preds = pd.concat([r[0] for r in results], ignore_index=True)
    summary = pd.DataFrame([r[1] for r in results])
    # 等额人工复核只比较完整样本的三种主方案。候选数不用于反向选择阈值。
    slots = []
    for scenario in ("plain", "balanced", "no_compute"):
        ranked = preds[preds.scenario == scenario].sort_values(
            ["score", "model"], ascending=[False, True])
        for k in (25, 44, 73):
            hit = int(ranked.head(k).truth.sum())
            slots.append(dict(scenario=scenario, k=k, found=hit,
                              precision=hit/k, recall=hit/ranked.truth.sum()))
    pd.DataFrame(slots).to_csv(out / "budget.csv", index=False)
    odds = odds_ratios(a, groups)
    for fname, frame in [("predictions", preds), ("metrics", summary), ("odds", odds)]:
        frame.to_csv(out / (fname + ".csv"), index=False, float_format="%.12g")
    print(summary.round(4).to_string(index=False))
    print(odds.round(4).to_string(index=False))
    print("Proxy groups:", len(set(groups)), "largest:", np.bincount(groups).max())
    return preds, summary, odds


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, help="Optional local models_clean.csv from Task A")
    p.add_argument("--raw", type=Path, help="Optionally cross-check all original columns")
    p.add_argument("--out", type=Path, default=ROOT / "outputs/q3a")
    args = p.parse_args()
    warnings.simplefilter("error", ConvergenceWarning)
    d, digest = load_table(args.data, args.raw)
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    os.environ.setdefault("MPLCONFIGDIR", str(out.resolve() / ".mpl-cache"))
    with threadpool_limits(limits=1):
        preds, summary, odds = run(d, out)
    from plot_q3a import draw
    draw(preds, summary, odds, out)
    meta = dict(input_source=input_source(args.data), sha256=digest,
                seed=SEED, bootstrap=N_BOOT, raw_checked=bool(args.raw),
                python=platform.python_version(), sklearn=sklearn.__version__,
                pandas=pd.__version__, numpy=np.__version__)
    (out / "run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
