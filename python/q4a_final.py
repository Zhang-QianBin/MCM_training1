"""Final Q4(a): selection and chronological calibration using existing annual aggregation."""
from pathlib import Path
import argparse
import numpy as np
from scipy import stats
from q4a import SOURCE, annual, series, save_csv, FIELDS, UNITS, ROOT
import matplotlib.pyplot as plt

OUT = ROOT / "outputs/q4a_final"
MODELS = ("long", "recent10", "recent15", "recent20", "hinge2012", "damped10", "rw")
HORIZONS = range(1, 6)

def estimate(data, origin, name, target):
    valid = data[(data[:, 0] <= origin) & np.isfinite(data[:, 1])]
    if name.startswith("recent"):
        valid = valid[valid[:, 0] > origin - int(name[6:])]
    if name == "damped10":
        valid = valid[valid[:, 0] > origin - 10]
    yr, values, _ = valid.T
    z = np.log10(values)
    x = yr - origin
    h = target - origin
    if name == "rw":
        slope = (z[-1] - z[0]) / (yr[-1] - yr[0])
        residual = (np.diff(z) - slope*np.diff(yr)) / np.sqrt(np.diff(yr))
        return z[-1] + slope * (target-yr[-1]), residual, yr[1:], slope
    if name.startswith("hinge") and origin >= int(name[5:])+5:
        knot = int(name[5:])
        X = np.column_stack((np.ones(len(z)), x, np.maximum(yr-knot, 0)))
        f = np.array([1, h, max(target-knot, 0)])
    else:
        X = np.column_stack((np.ones(len(z)), x))
        f = np.array([1, sum(.85**i for i in range(1, h+1)) if name == "damped10" else h])
    coef, *_ = np.linalg.lstsq(X, z, rcond=None)
    return f @ coef, z-X@coef, yr, coef[1] + (coef[2] if len(coef)==3 else 0)

def errors(data, end, models=MODELS):
    result = []
    for origin in range(2005, end):
        for h in HORIZONS:
            if origin+h > end:
                continue
            observed = data[data[:, 0] == origin+h, 1].item()
            if not np.isfinite(observed):
                continue
            for name in models:
                val, *_ = estimate(data, origin, name, origin+h)
                result.append((origin, h, name, np.log10(observed)-val, val))
    return result

def choose(records, end):
    # Common recent evaluation years, completed forecast targets only.
    scores = {}
    for name in MODELS:
        e = np.array([r[3] for r in records if r[2]==name and r[0]+r[1]<=end and r[0]+r[1]>end-10])
        scores[name] = np.mean(abs(e))
    return min(scores, key=scores.get), scores

def radius(records, name, end, h):
    # Forecast errors available at origin; use common recent target years.
    e = [abs(r[3]) for r in records if r[2]==name and r[0]+r[1]<=end and r[0]+r[1]>end-12 and r[1]==h]
    if len(e)<5:
        e = [abs(r[3]) for r in records if r[2]==name and r[0]+r[1]<=end and r[1]==h]
    base = max(e)
    # Pool completed recent errors across horizons after scaling by sqrt(h).
    pooled = [abs(r[3])/np.sqrt(r[1]) for r in records if r[2]==name and r[0]+r[1]<=end and r[0]+r[1]>end-12]
    # Conservative upper order statistic; overlapping forecasts are dependent.
    k = min(len(pooled), int(np.ceil(.95*(len(pooled)+1))))
    pooled_radius = np.sort(pooled)[k-1]*np.sqrt(h)
    return max(base, pooled_radius), len(e)

def forecast_panel(ax, key, data, model, slope, predictions):
    """Compare observed medians, conditional in-sample fits and future forecasts."""
    recorded = data[:-1]
    years, values, _ = recorded.T
    valid = np.isfinite(values)
    training_years = years[valid]
    if model == "rw":
        # A random walk forecasts from the preceding observation at each date.
        fitted = np.full_like(values, np.nan)
        fitted[np.flatnonzero(valid)[1:]] = values[valid][:-1] * 10**(slope * np.diff(training_years))
        label = "Random walk with drift"
    else:
        _, residuals, used_years, _ = estimate(data, 2025, model, 2025)
        fitted = np.full_like(values, np.nan)
        used = np.isin(years, used_years)
        fitted[used] = values[used] / 10**residuals
        label = {"hinge2012": "Segmented log-linear trend", "long": "Full-history trend",
                 "damped10": "Damped 10-year trend"}.get(model, model)
    is_size = key == "参数量"
    series_name = "A   Parameters (count)" if is_size else "B   Training compute (FLOP)"
    ax.set_title(f"{series_name}    /    {label}", loc="left", color="#183449",
                 pad=8, fontsize=16, weight="bold")
    ax.set_xlim(1989.5, 2030.6)
    ax.set_xticks(range(1990, 2031, 5))
    exponent_ticks = [3, 6, 9, 12] if is_size else [10, 15, 20, 25, 30]
    ax.set_yscale("log")
    ax.set_yticks([10.0**e for e in exponent_ticks], [fr"$10^{{{e}}}$" for e in exponent_ticks])
    ax.tick_params(axis="both", which="both", length=0, labelsize=13, colors="#284257")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#d8e0e7", lw=0.9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#a7b6c0")
    ax.axvline(2025, color="#577084", lw=1.3, ls=":")
    if model == "hinge2012":
        ax.axvline(2012, color="#17836f", lw=1.3, ls=":")
        ax.text(2011.6, .81, "2012 break", transform=ax.get_xaxis_transform(),
                ha="right", fontsize=13, color="#116858")
    ax.plot(years, values, "o-", lw=1.6, ms=4.2, color="#154b77", label="Observed")
    ax.plot(years, fitted, ls="--", lw=1.8, color="#008467", label="Fitted")
    ax.scatter(*data[-1, :2], marker="D", facecolors="white", edgecolors="#154b77",
               s=44, lw=1.6, zorder=5, label="Partial 2026")
    future = [row for row in predictions if row["metric"] == key]
    dates = [row["year"] for row in future]
    anchor = values[-1] if model == "rw" else fitted[-1]
    ax.plot([2025] + dates, [anchor] + [row["center"] for row in future], "o-",
            lw=2.2, ms=4.1, markevery=range(1, len(future) + 1),
            color="#bd4f12", label="Forecast from 2025")
    ax.fill_between(dates, [row["lower"] for row in future], [row["upper"] for row in future],
                    color="#f7cfab", zorder=0, label="95% band")
    ax.margins(y=.08)


def run(source=SOURCE, out=OUT, make_figures=True):
    out.mkdir(parents=True, exist_ok=True)
    rows = annual(source)
    back, comparison, diagnostics, predictions, sensitivity = [], [], [], [], []
    updated = []
    if make_figures:
        fig, axes = plt.subplots(2, 1, figsize=(12, 6.7))
        fig.subplots_adjust(left=.068, right=.975, bottom=.182, top=.845, hspace=.46)
    for i, key in enumerate(FIELDS):
        data=series(rows,key)
        records=errors(data,2025)
        name,scores=choose(records,2025)
        for origin in range(2015,2025):
            chosen,_=choose(records,origin)
            for h in HORIZONS:
                if origin+h>2025:
                    continue
                record=next(r for r in records if r[0]==origin and r[1]==h and r[2]==chosen)
                rad,n=radius(records,chosen,origin,h)
                back.append(dict(metric=key, origin=origin, horizon=h, model=chosen, error=record[3],
                                 radius=rad, coverage=int(abs(record[3])<=rad), calibration_n=n))
        for cand in MODELS:
            e=np.array([r[3] for r in records if r[2]==cand and r[0]+r[1]>2015])
            comparison.append(dict(metric=key,model=cand,n=len(e),mae=np.mean(abs(e)),rmse=np.sqrt(np.mean(e**2)),
                                   bias=np.mean(e)))
        val,res,years,slope=estimate(data,2025,name,2026)
        if name == "hinge2012":
            train=data[(data[:,0]<=2025)&np.isfinite(data[:,1])]
            yr,values,_=train.T
            design=np.column_stack((np.ones(len(yr)),yr-2025,np.maximum(yr-2012,0)))
            alpha,base_slope,hinge=np.linalg.lstsq(design,np.log10(values),rcond=None)[0]
        else:
            alpha=val-slope
            base_slope=slope
            hinge=0.0
        adjacent=np.diff(years)==1
        lag=np.corrcoef(res[:-1][adjacent],res[1:][adjacent])[0,1]
        diagnostics.append(dict(metric=key,model=name,intercept=alpha,base_slope=base_slope,hinge=hinge,slope=slope,growth=10**slope,rmse=np.sqrt(np.mean(res**2)),
                                lag1=lag,shapiro_p=stats.shapiro(res).pvalue, n=len(res)))
        for target in range(2026,2031):
            center,*_=estimate(data,2025,name,target)
            rad,n=radius(records,name,2025,target-2025)
            predictions.append(dict(metric=key,unit=UNITS[key],year=target,model=name,center=10**center,
                                    lower=10**(center-rad),upper=10**(center+rad),
                                    radius_log10=rad,calibration_n=n))
        # The partial 2026 observation can update the estimated mean, but
        # calibration remains based on completed years (through 2025).
        for target in range(2027,2031):
            center,*_=estimate(data,2026,name,target)
            rad,n=radius(records,name,2025,target-2026)
            updated.append(dict(metric=key,unit=UNITS[key],year=target,model=name,
                                center=10**center,lower=10**(center-rad),upper=10**(center+rad),
                                radius_log10=rad,calibration_n=n))
        if key == "训练计算量":
            for knot in (2010,2014):
                cand=f"hinge{knot}"
                center,*_=estimate(data,2025,cand,2030)
                sensitivity.append(dict(metric=key,scenario=f"fixed_knot_{knot}",model=cand,
                                        estimate2030=10**center))
        for label, measure, cutoff, cand in [("include2026","中位数",2026,name),("paired","成对中位数",2025,name),
                ("maximum","最大值",2025,name)]+[(m,"中位数",2025,m) for m in MODELS]:
            v,*_=estimate(series(rows,key,measure),cutoff,cand,2030)
            sensitivity.append(dict(metric=key,scenario=label,model=cand,estimate2030=10**v))
        if make_figures:
            forecast_panel(axes[i], key, data, name, slope, predictions)
            count_row = -.36 - i * .14
            axes[-1].text(1989.0, count_row, ("n(P)", "n(C)")[i], ha="right",
                          transform=axes[-1].get_xaxis_transform(), weight="bold",
                          fontsize=12, color="#213c51")
            for year, _, count in data:
                axes[-1].text(year, count_row, str(int(count)), ha="center",
                              transform=axes[-1].get_xaxis_transform(),
                              fontsize=11.8, color="#213c51")
    if make_figures:
        fig.legend(*axes[0].get_legend_handles_labels(), ncol=5, loc="upper center",
                   frameon=False, fontsize=13.5, handlelength=1.7, columnspacing=1.4)
        (ROOT / "figures").mkdir(parents=True, exist_ok=True)
        fig.savefig(ROOT / "figures/q4a_final_forecast.png", dpi=240)
        fig.savefig(ROOT / "figures/q4a_final_forecast.pdf")
        plt.close(fig)
    for filename, table in [("annual",rows),("adaptive_backtest",back),("model_comparison",comparison),
                            ("diagnostics",diagnostics),("forecast",predictions),("forecast_include2026",updated),("sensitivity",sensitivity)]:
        save_csv(out/(filename+".csv"),table)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=SOURCE)
    parser.add_argument("--out",type=Path,default=OUT)
    parser.add_argument("--no-figures",action="store_true")
    args=parser.parse_args()
    run(args.source,args.out,not args.no_figures)
