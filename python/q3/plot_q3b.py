"""Publication plots for Q3(b). Only aggregate panels and published model identifiers."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

INK, GREEN, BLUE, ORANGE = "#19394c", "#007466", "#3c5fad", "#b44e1b"
COLORS = [BLUE, GREEN, ORANGE, "#893da3", "#9a7b0b", "#465362"]
PARAM = "parameters"
COMPUTE = "training_compute_flop"


def export(fig, name, out):
    fig.savefig(out / (name + ".png"), dpi=320, bbox_inches="tight", pad_inches=.16)
    fig.savefig(out / (name + ".pdf"), bbox_inches="tight", pad_inches=.16)
    plt.close(fig)


def scatter(ax, rows):
    for i, g in rows.groupby("cluster"):
        ax.scatter(np.log10(g[PARAM]), np.log10(g[COMPUTE]), color=COLORS[i-1],
                   marker="^osDXv"[i-1], s=20, linewidth=.35, edgecolor="white",
                   alpha=.83, label=f"Group {i}   n = {len(g)}")
    ax.set_xlabel("log₁₀ parameter count")
    ax.set_ylabel("log₁₀ training compute (FLOP)")
    ax.grid(alpha=.15)
    ax.set_axisbelow(True)


def draw(primary, scan, detail, changes, out):
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#aabcc4", "xtick.color": INK,
                         "ytick.color": INK, "pdf.fonttype": 42})
    base = detail[detail.scenario == primary]
    fig = plt.figure(figsize=(10.4, 4.45), layout="constrained")
    grid = fig.add_gridspec(2, 2, width_ratios=(1.42, 1))
    ax = fig.add_subplot(grid[:, 0])
    scatter(ax, base)
    ax.set_title("A   Model scale across all years", loc="left", pad=10, weight="bold")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    for _, row in base.groupby("cluster").distance.idxmin().items():
        g = base.loc[row]
        ax.scatter(np.log10(g[PARAM]), np.log10(g[COMPUTE]), marker="*", s=155,
                   color=INK, edgecolor="white", linewidth=.65, zorder=5)
    slot = scan.loc[scan.scenario.str.startswith("base_")]
    for j, (metric, title) in enumerate([("silhouette", "B   Mean silhouette"),
                                         ("ari_median", "C   Stability across subsamples")]):
        panel = fig.add_subplot(grid[j, 1])
        x, y = slot.k.to_numpy(), slot[metric].to_numpy()
        if j == 1:
            panel.vlines(x, slot.ari_q1, slot.ari_q3, color=BLUE, lw=2)
            panel.set_ylim(min(.56, slot.ari_q1.min()-.06), 1.025)
            panel.set_ylabel("ARI")
            panel.set_xlabel("Number of groups (K)")
        else:
            panel.set_ylim(y.min()-.02, y.max()+.027)
            for pos, score in zip(x, y):
                panel.text(pos, score+.009, f"{score:.3f}", ha="center", fontsize=8.5)
        panel.set_title(title, loc="left", weight="bold", pad=9)
        panel.plot(x, y, color=BLUE, lw=1.3, marker="o", ms=5)
        panel.set_xticks(x)
        panel.set_xlim(x.min()-.47, x.max()+.47)
        panel.grid(axis="y", alpha=.2)
        best = slot.loc[slot.scenario == primary].iloc[0]
        panel.scatter(best.k, best[metric], s=70, color=ORANGE, marker="D", zorder=3)
    export(fig, "q3b_scale", out)

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.6, 4.15), layout="constrained",
                                gridspec_kw={"width_ratios": [1.15, 1]})
    recent = detail[detail.scenario == "recent"]
    scatter(ax, recent)
    ax.set_title("A   Refit on 2018–2026 releases", loc="left", pad=12, weight="bold")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    for _, item in recent[recent.model == "BERT-Large"].iterrows():
        x, y = np.log10(item[PARAM]), np.log10(item[COMPUTE])
        ax.scatter(x, y, s=65, marker="D", color=ORANGE, edgecolor="white", zorder=5)
        ax.annotate("BERT-Large", (x, y), xytext=(32, -43), textcoords="offset points",
                    color=ORANGE, weight="bold", fontsize=9,
                    arrowprops={"arrowstyle": "-", "color": ORANGE})
    bx.set_title("B   Change in group assignment", loc="left", weight="bold", pad=12)
    names = ["Cost subset refit", "Recent releases", "Add cost", "Add size (language)",
             "Omit fine-tunes", "Omit speculative"]
    keys = ["cost_2d", "recent", "cost_3d", "lang_4d", "no_finetune", "no_speculative"]
    for j, key in enumerate(keys):
        r = changes[changes.alternative == key].iloc[0]
        frac = r.ordered_changes / r.n
        bx.barh(j, frac, height=.48, color=BLUE if j < 2 else GREEN)
        bx.text(frac+.016, j, f"{r.ordered_changes}/{r.n}", va="center", fontsize=9)
    bx.set_yticks(range(len(names)), names)
    bx.set_xticks([0, .2, .4, .6])
    bx.set_xlim(0, .735)
    bx.set_xlabel("Share switching groups")
    bx.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    bx.invert_yaxis()
    bx.spines["left"].set_visible(False)
    bx.tick_params(axis="y", length=0)
    export(fig, "q3b_sensitivity", out)
