"""4(a) 教学图。由 q4a.py 调用，数字均从实际结果生成。"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator
import numpy as np

INK, GREY, TEAL, AMBER = "#182F43", "#536679", "#007967", "#B54B18"
KEYS = ["参数量", "训练计算量"]


def page(title, subtitle, height=6.3):
    fig = plt.figure(figsize=(12, height), facecolor="white")
    fig.text(.067, .92, title, fontsize=18, weight="bold", color=INK)
    fig.text(.067, .855, subtitle, fontsize=10.8, color=GREY)
    return fig


def style(ax):
    ax.spines[["left", "right", "top"]].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5DD")
    ax.tick_params(axis="both", colors=GREY, length=0, pad=6)
    ax.grid(axis="y", color="#E1E8ED", lw=.8)
    ax.set_axisbelow(True)


def section(ax, key):
    ax.set_title(key + ("（个）" if key == "参数量" else "（FLOP）"),
                 loc="left", color=INK, fontsize=13, pad=13, weight="bold")


def export(fig, out, filename):
    fig.savefig(out / filename, dpi=160, facecolor="white")
    plt.close(fig)


def history(rows, out):
    fig = page("年度规模与数据覆盖率", "上图用十进制对数显示规模，下图给出当年有记录的模型占比。两项指标分别统计。", 7.3)
    grid = fig.add_gridspec(2, 2, left=.07, right=.975, top=.755, bottom=.14,
                            wspace=.20, hspace=.17, height_ratios=[2.2, 1])
    for i, key in enumerate(KEYS):
        ax, cov = fig.add_subplot(grid[0, i]), fig.add_subplot(grid[1, i])
        part = [r for r in rows if r["指标"] == key]
        t = np.array([r["年份"] for r in part])
        for a in (ax, cov):
            style(a)
            a.set_xlim(1989.3, 2027)
            a.set_xticks([1990, 1996, 2002, 2008, 2014, 2020, 2026])
            a.axvspan(2001.55, 2002.45, color="#E7E9EE", zorder=0)
        section(ax, key)
        ax.tick_params(labelbottom=False)
        for metric, color in [("最大值", AMBER), ("中位数", TEAL)]:
            ax.plot(t, np.log10([r[metric] for r in part]), color=color, label=metric,
                    lw=1.65, marker="o", ms=3.5)
        ax.legend(loc="upper left", frameon=False, ncol=2, labelcolor=INK)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        ax.set_ylabel("log₁₀", color=GREY, fontfamily="DejaVu Sans")
        cover = [r["覆盖率"] for r in part]
        cov.bar(t, cover, width=.75, color=["#7197AE"]*(len(t)-1)+[AMBER])
        cov.set_ylim(0, 1.04)
        cov.set_yticks([0, .5, 1], labels=["0%", "50%", "100%"])
        cov.annotate(f"{cover[-1]:.1%}", (2026, cover[-1]), xytext=(2025.8, .84),
                     arrowprops=dict(arrowstyle="-", color=AMBER, lw=1),
                     color=AMBER, ha="center", fontsize=9)
    fig.text(.067, .038, "灰带为 2002 年，两项都没有观测。2026 年仅截至 11 月 10 日。覆盖率是收录模型中的记录比例。", color=GREY)
    export(fig, out, "01_年度规模与覆盖率.png")


def validation(scores, out):
    fig = page("用过去的数据预测已知年份", "2010—2021 年逐年设为预测起点，每次只使用当时及以前的记录。误差越小越好。")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.07, right=.965, top=.74, bottom=.23, wspace=.2)
    for key, ax in zip(KEYS, axes):
        style(ax)
        ax.set_title(key, loc="left", color=INK, fontsize=13, pad=13, weight="bold")
        part = [r for r in scores if r["指标"] == key and r["步长"] != "全部"]
        names = list(dict.fromkeys(r["模型"] for r in part))
        for name,col,mark in zip(names, [GREY, "#4B6CB4", AMBER, TEAL], ["s","^","D","o"]):
            vals = [r["MAE"] for r in part if r["模型"] == name]
            ax.plot(range(1,5), vals, marker=mark, ms=5, lw=2, label=name, color=col)
        ax.set_xticks(range(1, 5), [f"提前{t}年" for t in range(1, 5)])
        ax.set_ylim(bottom=0)
        ax.set_ylabel("对数平均绝对误差", color=GREY)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.5,.08),
               frameon=False, ncol=4, labelcolor=INK)
    fig.text(.067, .036, "平均绝对对数误差为 1 时，较大值与较小值之比的几何平均为 10 倍。各步长分别包含 12 次预测。", color=GREY)
    export(fig, out, "02_滚动回测.png")


def forecast(rows, fc, out):
    fig = page("如果近十年的规模增长趋势延续到 2030 年", "实心点为已记录的年度中位数，空心点为预测。阴影表示模型假设下逐年的 95% 预测区间。")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.07, right=.967, top=.745, bottom=.21, wspace=.2)
    for key, ax in zip(KEYS, axes):
        style(ax)
        section(ax, key)
        part = [r for r in rows if r["指标"] == key and r["年份"] >= 2017]
        t = np.array([r["年份"] for r in part])
        y = np.log10([r["中位数"] for r in part])
        n = np.array([r["有效数"] for r in part])
        b, a = np.polyfit(t-2026, y, 1, w=np.sqrt(n))
        sub = [r for r in fc if r["指标"] == key]
        tt = np.array([r["年份"] for r in sub])
        mid,lo,hi = [np.log10([r[label] for r in sub]) for label in ["中位预测","预测下限95","预测上限95"]]
        ax.fill_between(tt, lo, hi, color="#C1E8DE", alpha=.85)
        ax.axvline(2026.5, color="#8097A7", lw=1, ls=":")
        ax.plot(t, y, "o", color=INK, ms=5, label="年度中位数")
        ax.plot(t, a+b*(t-2026), color=GREY, lw=1.5, label="加权拟合")
        ax.plot(np.r_[2026,tt], np.r_[a,mid], color=TEAL, ls="--", lw=2, label="预测趋势")
        ax.plot(tt, mid, "o", mec=TEAL, mfc="white", mew=1.7)
        ax.set_xlim(2016.6, 2030.6)
        ax.set_xticks([2017, 2020, 2023, 2026, 2028, 2030])
        ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
        ax.yaxis.set_major_formatter(lambda value, _: rf"$10^{{{value:.0f}}}$")
        ax.legend(frameon=False, loc="upper left", labelcolor=INK, fontsize=9.5)
    fig.text(.067, .092, "两图的纵轴均按数量级排列。每个年份的权重为该指标的有效样本数。", color=GREY)
    fig.text(.067, .046, "区间未计入披露偏差和未来技术路线改变。2026 年为非完整年度，另做排除该年的对照。", color=GREY)
    export(fig, out, "03_预测区间.png")


def draw(rows, scores, fc, out):
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    family = next((f for f in ["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC",
                               "SimHei", "WenQuanYi Micro Hei"] if f in fonts), "DejaVu Sans")
    with mpl.rc_context({"font.family": [family, "DejaVu Sans"], "font.size": 10,
                         "axes.unicode_minus": False}):
        history(rows, out)
        validation(scores, out)
        forecast(rows, fc, out)
