"""Independent numerical checks for Q3(c) and Task A v1.0."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from frontier import ROOT, P, O, F


def check(folder):
    def read(stem):
        return pd.read_csv(folder / (stem + ".csv"))
    meta = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert meta["sha256"] == "55dedf8e5955929f1dfaef8a58c46fc6916b49897faee2a69979a98f4f7c8f31"
    audit, curves = read("sample_audit"), read("curves")
    fits = read("models").set_index("scenario")
    ratios = read("contrasts")
    cells = read("year_domain")
    assert len(audit) == 1102 and audit.model.is_unique
    assert audit.untrimmed.sum() == 401 and audit.primary.sum() == 335
    assert cells.eligible.sum() == 12 and cells.loc[cells.eligible, "size"].sum() == 215
    assert audit.same_cell.sum() == 215 and not audit.loc[~audit.primary, "same_cell"].any()
    assert not ratios.duplicated(["scenario", "parameters"]).any()
    assert (ratios.bonf_low < ratios.low).all() and (ratios.bonf_high > ratios.high).all()
    assert (ratios[["nearby_open", "nearby_closed"]] > 0).all().all()
    for name, row in fits.iterrows():
        subset = audit[audit[name]]
        assert len(subset) == row.n and subset[O].sum() == row.n_open
        sub = ratios[ratios.scenario == name]
        assert sub.parameters.between(row.min_common, row.max_common).all()
        assert np.isclose(row.slope_open-row.slope_closed, row.interaction)
    assert len(ratios) == 26 and not ratios.loc[ratios.scenario == "strict", "parameters"].eq(1e11).any()
    assert curves.parameters.is_monotonic_increasing
    assert np.allclose(curves.opened / curves.closed, curves.ratio)
    assert (curves.simultaneous_low < curves.low).all()
    assert (curves.simultaneous_high > curves.high).all()

    # Assemble the baseline independently from the saved row audit. Verify HC3
    # via the sum of outer products of the exact leave-one-out coefficient shifts.
    a = audit[audit.primary]
    x = np.log2(a[P] / 1e10)
    o = a[O].astype(float)
    A = np.column_stack([np.ones(len(a)), x, o, x*o, a.publication_year - 2020,
                         a.primary_domain.eq("Language"), a.primary_domain.eq("Vision"),
                         a.has_industry, a.has_academia])
    y = np.log2(a[F].to_numpy())
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    keep = np.arange(len(a))
    jack = np.array([np.linalg.lstsq(A[keep!=i], y[keep!=i], rcond=None)[0] for i in keep])
    V = (jack-b).T @ (jack-b)
    assert np.isclose(np.sqrt(V[3,3]), fits.loc["primary","se_hc3"])
    primary = ratios[ratios.scenario == "primary"]
    assert np.allclose(primary.ratio, [2.327314, 1.266452, .689164], rtol=1e-5)
    diag = read("diagnostics").set_index("model").loc[a.model]
    for r in primary.itertuples():
        c = np.zeros(len(b))
        c[2:4] = 1, np.log2(r.parameters/1e10)
        delta = norm.ppf(.975) * np.sqrt(c @ V @ c)
        assert np.allclose([r.low, r.high], 2**np.array([c@b-delta, c@b+delta]))
        assert np.allclose(diag[f"ratio_without_row_{int(r.parameters)}"], np.exp2(jack@c))
    for name in ("compute_gap", "robustness"):
        for ext in ("pdf", "png"):
            assert (folder/f"q3c_{name}.{ext}").stat().st_size > 1000
    print("Q3(c) checks passed: 9 models, 26 contrasts, HC3, 335 deletion fits and plots.")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"outputs/q3c")
