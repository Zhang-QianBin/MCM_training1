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

def run(source=SOURCE, out=OUT, make_figures=True):
    out.mkdir(parents=True, exist_ok=True)
    rows = annual(source)
    back, comparison, diagnostics, predictions, sensitivity = [], [], [], [], []
    updated = []
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), constrained_layout=True)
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
        ax=axes[i]
        ax.plot(data[:-1,0],data[:-1,1],".-",color="#377a91",label="Observed annual median")
        ax.scatter(data[-1,0],data[-1,1],marker="D",facecolors="white",
                   edgecolors="#377a91",s=45,zorder=5,label="2026 partial-year observation")
        p=[r for r in predictions if r["metric"]==key]
        t=[r["year"] for r in p]
        ax.plot(t,[r["center"] for r in p],"o--",color="#be6b32",label="Forecast (2025 cutoff)")
        ax.fill_between(t,[r["lower"] for r in p],[r["upper"] for r in p],color="#be6b32",alpha=.18,label="Empirical prediction band")
        ax.set_yscale("log"); ax.set_ylabel(["Parameters (count)","Training compute (FLOP)"][i]); ax.legend(loc="upper left")
        ax.grid(alpha=.2)
        ax.axvline(2025,color="gray",lw=.8,ls=":")
    axes[-1].set_xlabel("Publication year")
    if make_figures:
        fig.savefig(ROOT/"figures/q4a_final_forecast.png",dpi=200)
        fig.savefig(ROOT/"figures/q4a_final_forecast.pdf")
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
