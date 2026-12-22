"""赛题 4(a) | 年度序列、滚动预测、诊断与敏感性分析。运行 python python/q4a.py。"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "local" / "notable_ai_models(1950-2026).csv"
OUT = ROOT / "outputs" / "q4a"
FIELDS = {"参数量": "parameters", "训练计算量": "training_compute_flop"}
UNITS = {"参数量": "个", "训练计算量": "FLOP"}
YEARS = np.arange(1990, 2027)
FUTURE = np.arange(2027, 2031)
MAIN = "近10年加权趋势"
MODELS = ("全期趋势", "全期漂移", "近10年趋势", MAIN)


def annual(source=SOURCE):
    """原单位上先按年聚合，再由 fit 取对数。每个指标单独筛选。"""
    groups = {y: [] for y in YEARS}
    with Path(source).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            year = int(row["publication_year"])
            if year not in groups:
                continue
            obs = {}
            for key, col in FIELDS.items():
                raw = row[col].strip()
                if raw.lower() not in {"", "nan", "na", "n/a", "null"}:
                    obs[key] = float(raw)
                    if not np.isfinite(obs[key]) or obs[key] <= 0:
                        raise ValueError(f"{year} 年 {col} 的 {raw} 不能直接取对数，请核查")
            groups[year].append(obs)
    result = []
    for key in FIELDS:
        for yr, rows in groups.items():
            values = [r[key] for r in rows if key in r]
            paired = [r[key] for r in rows if len(r) == len(FIELDS)]
            result.append(dict(指标=key, 单位=UNITS[key], 年份=yr, 总数=len(rows), 有效数=len(values),
                               覆盖率=len(values)/len(rows) if rows else np.nan,
                               中位数=median(values) if values else np.nan,
                               最大值=max(values, default=np.nan), 成对数=len(paired),
                               成对中位数=median(paired) if paired else np.nan,
                               成对最大值=max(paired, default=np.nan)))
    return result


def series(rows, key, measure="中位数"):
    count = "成对数" if measure.startswith("成对") else "有效数"
    return np.array([(r["年份"], r[measure], r[count]) for r in rows if r["指标"] == key],
                    dtype=float)


@dataclass
class Fit:
    name: str
    end: int
    alpha: float
    beta: float
    sigma: float
    df: int
    residual: np.ndarray
    residual_years: np.ndarray
    span: float
    inv: np.ndarray | None = None
    future_n: float = 1

    def forecast(self, targets):
        """返回对数尺度点预测、逐年 95% 预测下限和上限。"""
        h = np.atleast_1d(targets) - self.end
        if np.any(h <= 0):
            raise ValueError("目标必须晚于训练截止年")
        center = self.alpha + self.beta * h
        if self.inv is None:  # 带漂移随机游走，含估计漂移的误差
            v = h + h**2 / self.span
        else:
            f = np.column_stack([np.ones(len(h)), h])
            # 新年度的观测噪声 + 估计趋势的不确定性
            v = 1 / self.future_n + np.sum((f @ self.inv) * f, axis=1)
        radius = stats.t.ppf(0.975, self.df) * self.sigma * np.sqrt(v)
        return np.column_stack([center, center - radius, center + radius])


def fit(data, end, name=MAIN, window=10):
    """data 三列依次是日历年、原单位年度统计量、当年有效数。"""
    if name not in MODELS:
        raise ValueError(name)
    train = data[(data[:, 0] <= end) & np.isfinite(data[:, 1])]
    if name in (MAIN, "近10年趋势"):
        train = train[train[:, 0] > end-window]  # 日历年，而非非空行数
    if len(train) < 4:
        raise ValueError(f"{end} 年及以前有效观测过少")
    year, y, n = train.T
    z, x = np.log10(y), year - end
    df = len(z) - 2
    span = year[-1] - year[0]
    if name == "全期漂移":
        # 例如 2001 到 2003 的增量跨两年，方差也应是两倍。
        gap = np.diff(year)
        beta = (z[-1] - z[0]) / span
        residual = (np.diff(z) - beta * gap) / np.sqrt(gap)
        return Fit(name, int(year[-1]), z[-1], beta, np.sqrt(residual @ residual / df),
                   df, residual, year[1:], span)
    w = n if name == MAIN else np.ones(len(n))
    X = np.column_stack([np.ones(len(x)), x])
    gram = X.T @ (w[:, None] * X)
    alpha, beta = np.linalg.solve(gram, X.T @ (w * z))
    residual = np.sqrt(w) * (z - alpha - beta*x)
    return Fit(name, end, alpha, beta, np.sqrt(residual @ residual / df), df,
               residual, year, span, np.linalg.inv(gram), float(np.median(w[-5:])))


def rolling(data, key):
    """统一回测起点。预测最晚到 2025，避免用不完整的 2026 年打分。"""
    records = []
    for origin in range(2010, 2022):
        targets = np.arange(origin+1, origin+5)
        for name in MODELS:
            model = fit(data, origin, name)
            for yr, (z, lo, hi) in zip(targets, model.forecast(targets)):
                actual = data[data[:, 0] == yr, 1].item()
                if not np.isfinite(actual):
                    continue
                err = z - np.log10(actual)
                records.append(dict(指标=key, 模型=name, 起点=origin, 目标年=yr, 步长=yr-origin,
                                    实际=actual, 预测=10**z, 下限=10**lo, 上限=10**hi,
                                    对数误差=err, 覆盖=int(lo <= np.log10(actual) <= hi),
                                    区间宽度=hi-lo))
    return records


def score(records):
    table = []
    for key in FIELDS:
        for name in MODELS:
            group = [r for r in records if r["指标"] == key and r["模型"] == name]
            for h in range(5):
                part = [r for r in group if h == 0 or r["步长"] == h]
                err = np.array([r["对数误差"] for r in part])
                table.append(dict(指标=key, 模型=name, 步长=h or "全部", 预测次数=len(part),
                                  MAE=np.mean(abs(err)), RMSE=np.sqrt(np.mean(err**2)),
                                  平均对数误差=np.mean(err), 几何误差倍数=10**np.mean(abs(err)),
                                  区间覆盖率=np.mean([r["覆盖"] for r in part]),
                                  平均对数宽度=np.mean([r["区间宽度"] for r in part])))
    return table


def diagnose(model, key):
    # 只在最后一段连续年度上计算滞后相关，避免将缺年的两侧视作相邻。
    e = model.residual
    y = model.residual_years
    start = np.flatnonzero(np.diff(y) != 1)
    k = start[-1]+1 if len(start) else 0
    u = e[k:] - np.mean(e[k:])
    n = len(u)
    rho = np.array([u[j:] @ u[:-j] / (u @ u) for j in (1, 2)])
    q = n * (n+2) * np.sum(rho**2 / (n-np.arange(1, 3)))
    return dict(指标=key, 模型=model.name, 截距=model.alpha, 年斜率=model.beta, 趋势年倍率=10**model.beta,
                残差尺度=model.sigma, 自由度=model.df, 未来有效数假设=model.future_n if model.name==MAIN else "",
                正态检验p=stats.shapiro(e).pvalue, 相关检验起年=int(y[k]), 滞后1相关=rho[0],
                LB统计量=q, LB两阶近似p=stats.chi2.sf(q, 2))


def scenarios(rows, key):
    for label, measure, end, window, name in [
        ("主情景", "中位数", 2026, 10, MAIN),
        ("排除2026", "中位数", 2025, 10, MAIN),
        ("仅成对", "成对中位数", 2026, 10, MAIN),
        ("近8年", "中位数", 2026, 8, MAIN),
        ("近12年", "中位数", 2026, 12, MAIN),
        ("近10年等权", "中位数", 2026, 10, "近10年趋势"),
        ("全期等权", "中位数", 2026, 37, "全期趋势"),
        ("全期漂移", "中位数", 2026, 37, "全期漂移"),
        ("更换预测对象：年度最大值", "最大值", 2026, 10, "近10年趋势"),
    ]:
        m = fit(series(rows, key, measure), end, name, window)
        prediction = 10**m.forecast([2030])[0]
        yield dict(指标=key, 单位=UNITS[key], 情景=label, 口径=measure, 截止=end, 步长=2030-end,
                   趋势年倍率=10**m.beta, 预测2030=prediction[0], 下限=prediction[1], 上限=prediction[2])


def save_csv(path, table):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        for row in table:
            writer.writerow({k: (f"{v:.12g}" if np.isfinite(v) else "")
                             if isinstance(v, (float, np.floating)) else v for k,v in row.items()})


def run(source=SOURCE, out=OUT):
    rows = annual(source)
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    back, forecasts, checks, sensitivity = [], [], [], []
    for key in FIELDS:
        data = series(rows, key)
        back.extend(rolling(data, key))
        for name in MODELS:
            checks.append(diagnose(fit(data, 2026, name), key))
        sensitivity.extend(scenarios(rows, key))
        m = fit(data, 2026)
        for yr, (mid, lo, hi) in zip(FUTURE, 10**m.forecast(FUTURE)):
            forecasts.append(dict(指标=key, 单位=UNITS[key], 年份=yr, 模型=MAIN,
                                  中位预测=mid, 预测下限95=lo, 预测上限95=hi))
    scores = score(back)
    for filename, table in [("01_年度序列", rows), ("02_滚动回测", back), ("03_模型比较", scores),
                            ("04_残差诊断", checks), ("05_逐年预测", forecasts), ("06_敏感性", sensitivity)]:
        save_csv(out / (filename+".csv"), table)
    from q4a_plot import draw
    draw(rows, scores, forecasts, out)
    return forecasts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    for r in run(args.source, args.out):
        print(f"{r['指标']} {r['年份']}  {r['中位预测']:.4g}  "
              f"[{r['预测下限95']:.4g}, {r['预测上限95']:.4g}] {r['单位']}")
