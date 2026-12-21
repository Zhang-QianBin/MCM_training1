"""Quick acceptance checks for the fixed Task A snapshot after frontier.py."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


def check(folder):
    meta = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert meta["sha256"] == "55dedf8e5955929f1dfaef8a58c46fc6916b49897faee2a69979a98f4f7c8f31"
    cases = pd.read_csv(folder / "sample_audit.csv").set_index("model")
    assert cases.index.is_unique and len(cases) == 1102
    assert cases.primary.sum() == 401 and cases.extended.sum() == 466
    pred = pd.read_csv(folder / "predictions.csv")
    metrics = pd.read_csv(folder / "metrics.csv").set_index("scenario")
    assert not pred.duplicated(["scenario","model"]).any()
    assert pred.score.between(0, 1).all()
    assert pred.predicted.eq(pred.score >= .5).all()
    for name, df in pred.groupby("scenario"):
        actual = cases.loc[df.model]
        assert np.array_equal(actual.is_frontier_model, df.truth)
        mat = pd.crosstab(df.truth, df.predicted).reindex(
            index=[0, 1], columns=[0, 1], fill_value=0)
        assert np.array_equal(mat.to_numpy().ravel(), metrics.loc[name, ["TN","FP","FN","TP"]])
        if name == "grouped":
            assert df.groupby(df.model.map(cases.proxy_group)).fold.nunique().max() == 1
        if name == "2023_2026":
            assert actual.publication_year.min() == 2023 and len(actual) == 154
    folds = pred.pivot(index="model", columns="scenario", values="fold")
    for scenario in ["balanced", "no_compute", "extended_matched"]:
        assert folds.plain.equals(folds[scenario])
    assert np.array_equal(metrics.loc["balanced", ["TN","FP","FN","TP"]], [325,32,3,41])
    assert np.isclose(metrics.loc["balanced","AP"], .8700, atol=.0005)
    assert metrics.loc["unknown_included","n"] == 466
    odds = pd.read_csv(folder / "odds.csv")
    assert len(odds) == 8 and odds.valid_draws.eq(1000).all()
    np.testing.assert_allclose(np.exp(odds.beta), odds.OR)
    for fig in ("q3a_classification", "q3a_odds"):
        for ext in (".pdf", ".png"):
            assert (folder / (fig + ext)).stat().st_size > 1000
    print(f"Q3(a) checks passed: inputs, splits, predictions, metrics, odds and figures.\nDirectory: {folder}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    paths = parser.add_mutually_exclusive_group()
    paths.add_argument("folder", nargs="?", type=Path, help="Result directory")
    paths.add_argument("--out", type=Path, help="Result directory (same as frontier.py --out)")
    args = parser.parse_args()
    folder = (args.folder or args.out or Path(__file__).resolve().parents[2] / "outputs/q3a").resolve()
    if not folder.is_dir():
        parser.error(f"Result directory does not exist or is not a directory: {folder}")
    required = (
        "run.json", "sample_audit.csv", "predictions.csv", "metrics.csv", "budget.csv", "odds.csv",
        "q3a_classification.pdf", "q3a_classification.png", "q3a_odds.pdf", "q3a_odds.png",
    )
    missing = [name for name in required if not (folder / name).is_file()]
    if missing:
        parser.error(f"Missing result files in {folder}: {', '.join(missing)}")
    print(f"Checking Q3(a) results in {folder}")
    check(folder)


if __name__ == "__main__":
    main()
