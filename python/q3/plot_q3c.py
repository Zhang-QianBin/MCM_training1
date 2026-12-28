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

    draw_robustness(ratios, folder)


def draw_robustness(ratios, folder):
    """Show the same log scale in all panels so interval lengths are comparable."""
    labels = {
        "primary": "Main model",
        "same_cell": "Year × domain strata",
        "language": "Language only",
        "no_finetune": "Exclude fine-tunes",
        "no_speculative": "Exclude speculative",
        "no_known_sparse": "Exclude active < total",
        "quadratic_year": "Quadratic year",
        "strict": "Weights + code",
        "untrimmed": "No trimming",
    }
    columns = sorted(ratios.parameters.unique())
    fig, axes = plt.subplots(1, len(columns), sharey=True, figsize=(7.65, 3.33))
    fig.subplots_adjust(left=.295, right=.99, bottom=.177, top=.888, wspace=.09)
    for ax, scale in zip(axes, columns):
        logarithmic(ax, "x", [.25, 1, 4, 16])
        ax.xaxis.set_minor_locator(FixedLocator([.5, 2, 8]))
        ax.tick_params(axis="x", which="minor", color="black")
        ax.set_xlim(.175, 20.5)
        ax.set_title(f"{scale/1e9:g}B parameters", fontsize=11.7, weight="bold", pad=8, color=NAVY)
        ax.set_ylim(len(labels) - .50, -.50)
        ax.axvline(1, color=ORANGE, ls="--", lw=1.4, zorder=1)
        ax.set_yticks(range(len(labels)), labels.values())
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.spines["bottom"].set_color("#9aadb5")
        ax.tick_params(axis="y", length=0, labelsize=11.4, pad=8, colors=NAVY)
        ax.tick_params(axis="x", labelsize=10.7, pad=3, colors=NAVY)
        subset = ratios.loc[ratios.parameters.eq(scale)].set_index("scenario")
        for i, name in enumerate(labels):
            if i % 2 == 0:
                ax.axhspan(i-.48, i+.48, color="#edf3f5", lw=0, zorder=0)
            if name not in subset.index:
                ax.text(.53, i, "Outside overlap", transform=ax.get_yaxis_transform(),
                        ha="center", va="center", fontsize=10.2, color=NAVY,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": .6})
                continue
            row = subset.loc[name]
            color = NAVY if name == "primary" else TEAL
            ax.plot([row.low, row.high], [i, i], color=color, lw=2.1, solid_capstyle="round")
            ax.scatter(row.ratio, i, marker="D" if name == "primary" else "o", color=color,
                       s=39, zorder=3)
    axes[0].text(-.068, 1.034, "Model variant", transform=axes[0].transAxes, ha="right",
                 va="bottom", fontsize=12, weight="bold", color=NAVY)
    fig.supxlabel("Open / non-open training compute (log scale, pointwise 95% intervals)",
                  y=.016, fontsize=11, color=NAVY)
    export(fig, folder, "q3c_robustness")
