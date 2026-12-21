"""Q3(c) paired scale curves and pointwise sensitivity intervals."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator
import numpy as np

from frontier import F, O, P

NAVY, TEAL, BLUE, ORANGE = "#16364a", "#007769", "#425ab5", "#ac480a"


def export(fig, folder, name):
    for ext in ("pdf", "png"):
        fig.savefig(folder / f"{name}.{ext}", dpi=320, bbox_inches="tight", pad_inches=.15)
    plt.close(fig)


def logarithmic(ax, which, ticks):
    axis = ax.xaxis if which == "x" else ax.yaxis
    (ax.set_xscale if which == "x" else ax.set_yscale)("log")
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_locator(NullLocator())


def draw(sample, curves, ratios, folder):
    plt.rcParams.update({"font.size": 10, "text.color": NAVY, "axes.labelcolor": NAVY,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#9aadb5", "xtick.color": NAVY,
                         "ytick.color": NAVY, "pdf.fonttype": 42})
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.2, 4.45), layout="constrained")
    grid = curves.parameters / 1e9
    for ax in [left, right]:
        logarithmic(ax, "x", [.03, .1, 1, 10, 100, 500])
        ax.set_xlim(.017, 960)
        ax.set_xlabel("Total parameters (billions, log scale)")
        ax.grid(alpha=.18)
        ax.set_axisbelow(True)
    for flag, col, shape, desc, line, ls in [
            (True, TEAL, "o", "Open weights", "opened", "-"),
            (False, BLUE, "^", "Non-open weights", "closed", "--")]:
        subset = sample[sample[O].eq(flag)]
        left.scatter(subset[P]/1e9, np.log10(subset[F]), s=17, color=col, marker=shape,
                     alpha=.52, linewidth=0, label=f"{desc}  ({len(subset)})")
        left.plot(grid, np.log10(curves[line]), color=col, lw=2.4, ls=ls)
    left.set_title("A   Training compute by weight access", weight="bold", loc="left", pad=12)
    left.set_ylabel("Training compute (log₁₀ FLOP)")
    left.legend(frameon=False, fontsize=9, loc="upper left")
    logarithmic(right, "y", [.25, .5, 1, 2, 4, 8, 16, 32])
    right.set_ylabel("Compute ratio (open / non-open)")
    right.set_title("B   Adjusted comparison at equal scale", weight="bold", loc="left", pad=12)
    right.fill_between(grid, curves.simultaneous_low, curves.simultaneous_high,
                       color=BLUE, alpha=.13, lw=0, label="95% simultaneous band")
    right.fill_between(grid, curves.low, curves.high, color=TEAL, alpha=.25,
                       lw=0, label="95% pointwise intervals")
    right.axhline(1, color=ORANGE, lw=1.4, ls="--")
    right.plot(grid, curves.ratio, color=NAVY, lw=2)
    right.text(.025, .80, "Equal compute", fontsize=9, va="top", color=ORANGE)
    for row in ratios[ratios.scenario == "primary"].itertuples():
        x = row.parameters / 1e9
        right.scatter(x, row.ratio, s=32, color=NAVY, zorder=4)
        right.annotate(f"{row.ratio:.2f}", (x, row.ratio), xytext=(3, 8),
                       textcoords="offset points", weight="bold", fontsize=9)
    right.legend(loc="upper right", frameon=False, fontsize=8.5)
    export(fig, folder, "q3c_compute_gap")

    labels = ["Main model", "Year × domain strata", "Language only", "Exclude fine-tunes",
              "Exclude speculative", "Exclude active < total", "Quadratic year",
              "Weights + code", "No trimming"]
    keys = list(ratios.scenario.unique())
    fig, axes = plt.subplots(1, 3, sharey=True, figsize=(11, 5.0), layout="constrained")
    for j, (ax, p) in enumerate(zip(axes, sorted(ratios.parameters.unique()))):
        logarithmic(ax, "x", [.25, .5, 1, 2, 4, 8, 16])
        ax.set_xlim(.17, 19)
        ax.set_title(f"{p/1e9:g} billion parameters", fontsize=11, weight="bold", pad=12)
        ax.set_ylim(len(keys)-.45, -.55)
        ax.axvline(1, color=ORANGE, ls="--", lw=1.3)
        ax.set_yticks(range(len(keys)), labels)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        for i, name in enumerate(keys):
            df = ratios[(ratios.scenario == name) & (ratios.parameters == p)]
            if i % 2 == 0:
                ax.axhspan(i-.47, i+.47, color="#edf3f5", zorder=-2)
            if df.empty:
                ax.text(1.2, i, "Outside overlap", va="center", fontsize=8.4)
                continue
            row = df.iloc[0]
            col = NAVY if i == 0 else TEAL
            ax.plot([row.low, row.high], [i, i], color=col, lw=1.8)
            ax.scatter(row.ratio, i, marker="D" if i == 0 else "o", color=col, s=38, zorder=3)
    fig.supxlabel("Open / non-open training compute at fixed scale (log axis, pointwise 95% intervals)",
                  fontsize=10)
    export(fig, folder, "q3c_robustness")
