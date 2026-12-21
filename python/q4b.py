"""Estimate token counts only for documented dense language pretraining runs."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.stats import linregress
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def positive(value):
    try:
        value = float(value)
        return np.isfinite(value) and value > 0
    except (ValueError, TypeError):
        return False

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, default=ROOT / "data/local/notable_ai_models(1950-2026).csv")
    args = p.parse_args()
    raw = read(args.source)
    evidence = read(ROOT / "data/q4b_dense_evidence.csv")
    valid = [r for r in raw if positive(r["parameters"]) and positive(r["training_compute_flop"])]
    result = []
    for e in evidence:
        matches = [r for r in valid if r["model"] == e["model"]]
        if len(matches) != 1:
            raise ValueError(f"Expected one valid row: {e['model']}")
        r = matches[0]
        assert r["is_finetune"].lower() == "false" and r["primary_domain"] == "Language"
        P, C = float(r["parameters"]), float(r["training_compute_flop"])
        if positive(r["active_parameters"]) and not np.isclose(float(r["active_parameters"]), P):
            raise ValueError(f"Active parameter discrepancy: {e['model']}")
        T = C / (6 * P)
        D = float(e["disclosed_tokens"]) if e["disclosed_tokens"] else None
        result.append(dict(model=e["model"], family=e["family"], year=r["publication_year"], parameters=P,
                           compute=C, tokens=T, disclosed_tokens=D, relative_error=T/D-1 if D else None,
                           tokens_per_parameter=T/P, confidence=r["confidence"], source=e["source"]))
    out = ROOT / "outputs/q4b"
    out.mkdir(parents=True, exist_ok=True)
    with (out/"estimates.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=result[0].keys())
        writer.writeheader()
        writer.writerows(result)
    P, C, T = [np.array([r[k] for r in result]) for k in ("parameters", "compute", "tokens")]
    logs = np.log10([P,C,T])
    fit = linregress(logs[0], logs[1])
    known = [r for r in result if r["disclosed_tokens"]]
    errors = np.array([r["relative_error"] for r in known])
    stats = dict(raw_n=len(raw), paired_n=len(valid), selected_n=len(result), correlation=np.corrcoef(logs).tolist(),
                 slope_compute_on_params=fit.slope, slope_tokens_on_params=linregress(logs[0],logs[2]).slope,
                 r2_compute=fit.rvalue**2, token_range=[float(min(T)),float(max(T))],
                 token_median=float(np.median(T)), ratio_range=[float(min(T/P)),float(max(T/P))],
                 mdape=float(np.median(abs(errors))), mape=float(np.mean(abs(errors))), check_n=len(known))
    sensitivity = []
    for family in sorted({r["family"] for r in result}):
        retained = [r["family"] != family for r in result]
        lp, lc, lt = logs[:, retained]
        corr = np.corrcoef([lp, lc, lt])
        sensitivity.append(dict(excluded_family=family, n=len(lp),
                                r_pc=corr[0, 1], r_pt=corr[0, 2], r_ct=corr[1, 2],
                                slope_cp=linregress(lp, lc).slope,
                                slope_tp=linregress(lp, lt).slope))
    with (out/"leave_one_family_out.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=sensitivity[0].keys())
        writer.writeheader()
        writer.writerows(sensitivity)
    (out/"summary.json").write_text(json.dumps(stats,indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(11,5.1), layout="constrained")
    # Numbers identify each point without crowding adjacent observations.
    colors = plt.cm.tab10(np.arange(len(result)))
    handles = []
    for panel, (ax, y, title) in enumerate(zip(
            axes, [C,T], ["Compute vs parameter count", "Estimated tokens vs parameter count"])):
        offsets = [
            [(0,-12),(6,-13),(-22,8),(10,7),(-22,-14),(7,6),(7,8),(-8,9),(-6,9)],
            [(-12,-12),(8,-7),(-24,-14),(9,10),(-26,10),(7,6),(9,8),(-8,9),(8,5)],
        ][panel]
        for i, (r, x, z) in enumerate(zip(result,P,y)):
            dot = ax.scatter(x,z, color=colors[i], s=42, edgecolor="white", linewidth=.6, zorder=3)
            if panel == 0:
                handles.append(dot)
            ax.annotate(str(i+1), (x,z), xytext=offsets[i], textcoords="offset points",
                        fontsize=8, ha="center", va="center", color="#202020",
                        arrowprops=dict(arrowstyle="-", lw=.6, color="#777777"))
        ax.set(xscale="log",yscale="log",xlabel="Parameters",title=title,
               xlim=(4e9,8e11))
        ax.margins(y=.18)
        ax.grid(alpha=.22)
    labels = [f"{i+1}  {r['model'].replace(' (davinci)', '')}" for i,r in enumerate(result)]
    fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8, frameon=False)
    axes[0].set_ylabel("Training compute (FLOP)")
    axes[1].set_ylabel("Estimated training tokens")
    fig.savefig(ROOT/"figures/q4b_scaling.png",dpi=240)
    plt.close(fig)
    print(json.dumps(stats,indent=2))

if __name__ == "__main__":
    main()
