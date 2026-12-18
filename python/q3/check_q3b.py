"""Acceptance checks for the Task A v1.0 reference snapshot."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from frontier import F, P, ROOT


def check(folder):
    def read(name):
        return pd.read_csv(folder / (name + ".csv"))
    info = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert info["sha256"] == "55dedf8e5955929f1dfaef8a58c46fc6916b49897faee2a69979a98f4f7c8f31"
    audit = read("sample_audit")
    assert audit.model.is_unique and len(audit) == 1102
    for name, expected in zip(["base", "cost", "four", "language"], [481, 157, 141, 74]):
        assert audit[name].sum() == expected
    scan = read("k_scan").set_index("scenario")
    detail = read("assignments")
    assert not detail.duplicated(["scenario", "model"]).any()
    profiles = read("profiles")
    trials = read("resampling")
    base = scan.loc[scan.index.str.startswith("base_")]
    assert set(base.k) == set(range(2, 7))
    assert base.silhouette.idxmax() == info["primary"] == "base_2"
    for key, row in scan.iterrows():
        sub = detail[detail.scenario == key]
        assert len(sub) == row.n and sub.cluster.nunique() == row.k
        prof = profiles[profiles.scenario == key].set_index("cluster")
        assert prof.n.to_dict() == sub.cluster.value_counts().to_dict()
        assert sub.gap.min() >= 0
        if key.startswith("base_"):
            assert row.features == P + "|" + F
            expected = StandardScaler().fit_transform(np.log10(sub[[P, F]]))
            assert np.isclose(silhouette_score(expected, sub.cluster), row.silhouette)
        if pd.notna(row.ari_median):
            group = trials.loc[trials.scenario == key, "ari"]
            assert len(group) == 30 and np.isclose(group.median(), row.ari_median)
    ids = detail.pivot(index="model", columns="scenario", values="cluster")
    for r in read("contrasts").itertuples():
        pair = ids[[r.reference, r.alternative]].dropna()
        assert len(pair) == r.n
        assert (pair.iloc[:, 0] != pair.iloc[:, 1]).sum() == r.ordered_changes
        assert np.isclose(adjusted_rand_score(*pair.to_numpy().T), r.ari)
    assert ids.base_2.value_counts().to_dict() == {1: 124, 2: 357}
    assert ids.loc["BERT-Large", ["base_2", "recent"]].tolist() == [2, 1]
    for name in ["scale", "sensitivity"]:
        for ext in ["png", "pdf"]:
            assert (folder / f"q3b_{name}.{ext}").stat().st_size > 1000
    print("Q3(b) checks passed: cohorts, assignments, silhouettes, ARI, profiles and figures.")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs/q3b")
