"""Figures for the English report. Regenerate only in the local output directory."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
from sklearn.metrics import precision_recall_curve

NAVY, TEAL, BLUE, RUST = "#17344a", "#00796e", "#425eae", "#b64b20"


def export(fig, out, name):
    fig.savefig(out / (name + ".png"), dpi=320, bbox_inches="tight", pad_inches=.14)
    fig.savefig(out / (name + ".pdf"), bbox_inches="tight", pad_inches=.14)
    plt.close(fig)


def draw(preds, summary, odds, out):
    plt.rcParams.update({"font.size": 10, "text.color": NAVY, "axes.labelcolor": NAVY,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#aabcc4", "xtick.color": NAVY,
                         "ytick.color": NAVY, "pdf.fonttype": 42})
    stats = summary.set_index("scenario")
    fig, (ax, cm) = plt.subplots(1, 2, figsize=(10.6, 4.25),
                                 gridspec_kw={"width_ratios": [1.5, 1]},
                                 layout="constrained")
    ax.set_title("A   Precision and recall", loc="left", fontweight="bold", pad=14)
    for code, name, color, style in [
            ("plain", "Unweighted", BLUE, "--"),
            ("balanced", "Weighted", TEAL, "-"),
            ("no_compute", "Weighted, no compute", RUST, ":")]:
        a = stats.loc[code]
        s = preds[preds.scenario == code]
        p, r, _ = precision_recall_curve(s.truth, s.score)
        ax.step(r, p, where="post", color=color, lw=2, linestyle=style,
                label=f"{name}   AP {a.AP:.3f}")
        ax.scatter(a.recall, a.precision, s=48, color=color, edgecolors="white", zorder=4)
    base = stats.loc["balanced", "prevalence"]
    ax.axhline(base, color="#6d8291", lw=1, ls=(0, (4, 4)))
    ax.text(.10, base + .025, f"Prevalence {base:.1%}", fontsize=9)
    ax.set(xlim=(-.01, 1.02), ylim=(-.01, 1.04), xlabel="Recall", ylabel="Precision")
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="lower left", bbox_to_anchor=(.12, .18), frameon=False, fontsize=9)
    ax.text(.01, .026, "Dots mark the 0.50 threshold", fontsize=8.5)
    cm.set_title("B   Weighted model at 0.50", loc="left", fontweight="bold", pad=14)
    m = stats.loc["balanced"]
    counts = np.array([[m.TN, m.FP], [m.FN, m.TP]], dtype=int)
    for row in range(2):
        for col in range(2):
            n = counts[row, col]
            rate = n / counts[row].sum()
            cm.add_patch(plt.Rectangle((col+.01, row+.01), .98, .98,
                                       color=TEAL if row == col else "#f9e8dd"))
            color = "white" if row == col else RUST
            cm.text(col+.5, row+.41, str(n), ha="center", va="center",
                    size=22, color=color, weight="bold")
            cm.text(col+.5, row+.68, f"{rate:.1%} of row", ha="center",
                    va="center", size=9, color=color)
    names = ["Other", "Frontier"]
    cm.set(xlim=(0, 2), ylim=(2, 0), xlabel="Predicted label", ylabel="Recorded label")
    cm.set_xticks([.5, 1.5], names)
    cm.set_yticks([.5, 1.5], names)
    cm.tick_params(length=0)
    cm.spines[["left", "bottom"]].set_visible(False)
    export(fig, out, "q3a_classification")

    draw_odds(odds, out)


def draw_odds(odds, out):
    """Align each interval, point estimate and numeric label on the same row."""
    labels = {
        "log2_parameters": "Parameters ×2",
        "log2_compute": "Training FLOP ×2",
        "year": "Release +1 year",
        "language": "Language vs other",
        "vision": "Vision vs other",
        "industry": "Industry involved",
        "academia": "Academia involved",
        "open_weights": "Open vs non-open",
    }
    rows = odds.set_index("feature").loc[list(labels)]
    fig, ax = plt.subplots(figsize=(7.5, 2.89))
    fig.subplots_adjust(left=.285, right=.695, bottom=.185, top=.87)
    ax.set_xscale("log")
    ax.set_xlim(.158, 22)
    ax.set_ylim(len(rows) - .50, -.50)
    ax.set_xticks([.2, .5, 1, 2, 5, 10, 20], ["0.2", "0.5", "1", "2", "5", "10", "20"])
    ax.minorticks_off()
    ax.spines[["left", "right", "top"]].set_visible(False)
    ax.spines["bottom"].set_color("#9cb2ba")
    ax.set_yticks(range(len(rows)), labels.values())
    ax.tick_params(axis="y", length=0, labelsize=11.3, pad=9, colors=NAVY)
    ax.tick_params(axis="x", labelsize=10.7, pad=3, colors=NAVY)
    ax.text(-.04, 1.032, "Predictor", transform=ax.transAxes, ha="right",
            va="bottom", fontsize=11.7, weight="bold", color=NAVY)
    ax.set_title("Odds ratio (log scale)", fontsize=11.7, weight="bold", pad=7, color=NAVY)
    ax.text(1.39, 1.032, "OR  [95% bootstrap CI]", transform=ax.transAxes,
            fontsize=11.2, weight="bold", va="bottom", ha="center", color=NAVY)
    ax.axvline(1, color="#678093", lw=1.1, ls="--", zorder=1)
    for i, item in enumerate(rows.itertuples()):
        if i % 2 == 0:
            ax.axhspan(i-.49, i+.49, xmin=-.57, xmax=1.77, clip_on=False,
                       facecolor="#edf3f5", edgecolor="none", zorder=0)
        ax.plot([item.low, item.high], [i, i], color=TEAL, lw=2.1, solid_capstyle="round")
        ax.scatter(item.OR, i, s=39, color=NAVY, zorder=3)
        ax.text(1.218, i, f"{item.OR:.2f}", transform=ax.get_yaxis_transform(),
                fontsize=11.3, weight="bold", color=NAVY, ha="right", va="center")
        ax.text(1.27, i, f"[{item.low:.2f}, {item.high:.2f}]", transform=ax.get_yaxis_transform(),
                fontsize=11.3, color=NAVY, ha="left", va="center")
    export(fig, out, "q3a_odds")
