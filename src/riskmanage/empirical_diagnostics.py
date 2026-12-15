"""Additional empirical diagnostics; public output contains aggregates only."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.stats import t as student_t

from .empirical_calibration import Panel, fit_heston, feller
from .heston import HestonParameters, heston_prices_fourier_batch
from .heston_study import evaluate
from .qmc import _brownian_bridge_increments, _sobol_normals


def spread_feasible(expiry):
    """Static vertical/butterfly feasibility within bid-ask and parity proxy.

    This is a finite-grid feasibility test, not an executable arbitrage claim.
    It excludes calendar arbitrage and cross-venue timing.
    """
    q=sorted(expiry["quotes"],key=lambda x:x["strike"])
    k=np.array([x["strike"] for x in q])
    D,F=expiry["discount"],expiry["forward"]
    bounds=[]
    for x in q:
        parity=D*(F-x["strike"]) if x["kind"]=="put" else 0.
        bounds.append((max(x["bid"]+parity,D*max(F-x["strike"],0.)),
                       min(x["ask"]+parity,D*F)))
    if any(a>b for a,b in bounds):
        return False
    slopes=np.diff(np.eye(len(k)),axis=0)/np.diff(k)[:,None]
    A=np.vstack([slopes,-slopes,-np.diff(slopes,axis=0)])
    b=np.r_[np.zeros(len(k)-1),np.full(len(k)-1,D),np.zeros(len(k)-2)]
    fit=linprog(np.zeros(len(k)),A_ub=A,b_ub=b,bounds=bounds,method="highs")
    if fit.status not in (0,2):
        raise ArithmeticError("LP status "+str(fit.status))
    return fit.success


def block_interval(values,block,seed=912150):
    """Descriptive circular block bootstrap for chronological daily means."""
    x=np.asarray(values,float)
    n=len(x)
    if not n or not 1<=block<=n:
        raise ValueError("invalid block length")
    rng=np.random.default_rng(seed+block)
    offsets=np.arange(block)
    starts=rng.integers(0,n,size=(2000,math.ceil(n/block)))
    inds=((starts[:,:,None]+offsets)%n).reshape(2000,-1)[:,:n]
    return np.quantile(x[inds].mean(1),[.025,.975]).tolist()


def paired_scores(scores):
    groups=defaultdict(dict)
    for r in scores:
        groups[(r["split"],r["partition"],r["model"])][r["date"]]=r
    out=[]
    for split in ("development","validation","test"):
        for part in ("strike_holdout","maturity_holdout"):
            a=groups[split,part,"heston_free"]
            for model in ("heston_feller","ssvi","black_term"):
                b=groups[split,part,model]
                dates=sorted(a.keys()&b.keys())
                if not dates:
                    continue
                data=[]
                for d in dates:
                    left,right=a[d],b[d]
                    if left["n"]!=right["n"]:
                        raise ValueError("unequal paired sample")
                    # Daily differences: alternative minus free; positive spread
                    # and price differences favor free Heston.
                    data.append([math.sqrt(right["sq_price"]/right["n"])-math.sqrt(left["sq_price"]/left["n"]),
                                 math.sqrt(right["sq_spread"]/right["n"])-math.sqrt(left["sq_spread"]/left["n"]),
                                 right["hit"]/right["n"]-left["hit"]/left["n"]])
                arr=np.array(data)
                row={"split":split,"partition":part,"alternative":model,
                     "common_days":len(dates),"quotes":sum(a[d]["n"] for d in dates),
                     "mean_daily_price_rmse_difference":float(arr[:,0].mean()),
                     "mean_daily_spread_rmse_difference":float(arr[:,1].mean()),
                     "mean_daily_hit_difference":float(arr[:,2].mean()),
                     "days_free_lower_spread_rmse":int(np.sum(arr[:,1]>0)),
                     "spread_difference_block_intervals":{str(b):block_interval(arr[:,1],b)
                          for b in (5,10) if len(dates)>=b}}
                out.append(row)
    return out


def quality(days):
    q={}
    for split in ("development","validation","test"):
        exp=[e for day in days if day["split"]==split for e in day["expiries"]]
        feas=[spread_feasible(e) for e in exp]
        q[split]={"expiries":len(exp),"finite_grid_bidask_feasible":sum(feas),
                  "mid_monotonicity_violations":sum(e["mid_monotonicity_violations"] for e in exp),
                  "mid_convexity_violations":sum(e["mid_convexity_violations"] for e in exp),
                  "median_parity_coverage":float(np.median([e["parity_coverage"] for e in exp])),
                  "median_parity_mad_bps":float(np.median([e["parity_mad_bps"] for e in exp]))}
    return q


def stability(fits):
    out=[]
    for split in ("development","validation","test"):
        for model in ("heston_free","heston_feller"):
            rr=sorted([r for r in fits if r["split"]==split and r["model"]==model],
                      key=lambda r:r["date"])
            if not rr:
                continue
            p=np.array([r["params"] for r in rr])
            nu=np.array([r["feller"] for r in rr])
            logp=np.c_[np.log(p[:,:4]),np.arctanh(p[:,4])]
            out.append({"split":split,"model":model,"days":len(rr),
                        "feller_below_half":int(np.sum(nu<.5)),
                        "feller_between_half_two_thirds":int(np.sum((nu>=.5)&(nu<2/3))),
                        "feller_between_two_thirds_one":int(np.sum((nu>=2/3)&(nu<1-1e-10))),
                        "feller_at_least_one":int(np.sum(nu>=1-1e-10)),
                        "parameter_medians":np.median(p,axis=0).tolist(),
                        "median_absolute_log_fisher_change":np.median(np.abs(np.diff(logp,axis=0)),axis=0).tolist() if len(p)>1 else None})
    return out


def representative_test(days,fitmap):
    test=[d for d in days if d["split"]=="test"]
    selected=sorted({0,len(test)//2,len(test)-1}) if test else []
    return [test[i] for i in selected if (test[i]["date"],"heston_free") in fitmap]


def expiry_sensitivity(selected,fitmap):
    vals=[]; failed=0
    for day in selected:
        panel=Panel(day)
        p=np.array(fitmap[day["date"],"heston_free"]["params"])
        full=panel.train.copy()
        for j in np.unique(panel.idx[full]):
            panel.train=full&(panel.idx!=j)
            try:
                x,_=fit_heston(panel,False,p)
                vals.append({"full":feller(p),"reduced":feller(x),
                             "max_log_change":float(np.max(np.abs(np.log(x[:4]/p[:4]))))})
            except (ArithmeticError,ValueError,FloatingPointError):
                failed+=1
        panel.train=full
    return {"selected_days":len(selected),"fits":len(vals),"failures":failed,
            "feller_range":[min(v["reduced"] for v in vals),max(v["reduced"] for v in vals)] if vals else None,
            "crossed_one":sum((v["full"]<1)!=(v["reduced"]<1) for v in vals),
            "crossed_two_thirds":sum((v["full"]<2/3)!=(v["reduced"]<2/3) for v in vals),
            "max_abs_log_parameter_change":max((v["max_log_change"] for v in vals),default=None)}


def qe_bridge(selected,fitmap):
    # Fixed first/middle/last test days; two distinct expiries nearest 35 and
    # 180 days, closest-to-ATM selected quote. Same driver within each nested
    # grid, independent scrambles across replicates. No selection by observed bias.
    grids=(8,32,128); reps=16; power=12
    cells=[]; failures=0
    for di,day in enumerate(selected):
        p=np.array(fitmap[day["date"],"heston_free"]["params"])
        params=HestonParameters(1.,*p,0.,0.)
        exp=day["expiries"]
        expiry_indices=sorted({min(range(len(exp)),key=lambda i:abs(exp[i]["days"]-target))
                               for target in (35,180)})
        for ei in expiry_indices:
            e=exp[ei]; T=e["t"]
            q=min(e["quotes"],key=lambda q:abs(q["k"]))
            K=math.exp(q["k"]); DF=e["discount"]*e["forward"]
            try:
                ref=float(heston_prices_fourier_batch([K],T,params,[q["kind"]],
                        epsabs=1e-10,epsrel=1e-10)["prices"][0])*DF
                means={g:[] for g in grids}
                for rep in range(reps):
                    z=_brownian_bridge_increments(_sobol_normals(128,power,
                        np.random.default_rng([20261215,di,ei,rep])),T)
                    for g in grids:
                        factor=128//g
                        zv=z.reshape(len(z),g,factor).sum(2)/math.sqrt(factor)
                        call,stock=evaluate(params,K,T,zv)
                        # Conditional put by pathwise parity; stock is conditional mean.
                        val=call if q["kind"]=="call" else call-stock+K
                        means[g].append(float(val.mean()*DF-ref))
                for g in grids:
                    a=np.asarray(means[g])
                    se=float(a.std(ddof=1)/math.sqrt(reps))
                    bias=float(a.mean())
                    # Simultaneous nominal family reserves 18 comparisons (max).
                    half=float(student_t.ppf(1-.05/(2*18),reps-1)*se)
                    cells.append({"steps":g,"bias":bias,"se":se,"half":half,
                                  "abs_market_error":abs(ref-q["mid"]),
                                  "halfspread":(q["ask"]-q["bid"])/2,
                                  "date":day["date"],"expiry":e["expiry"]})
            except (ArithmeticError,ValueError,FloatingPointError):
                failures+=1
    aggregate=[]
    for g in grids:
        rr=[r for r in cells if r["steps"]==g]
        if rr:
            aggregate.append({"steps":g,"cells":len(rr),"median_abs_estimated_bias":float(np.median([abs(r["bias"]) for r in rr])),
                              "median_se":float(np.median([r["se"] for r in rr])),
                              "resolved_bias_cells":sum(abs(r["bias"])>r["half"] for r in rr),
                              "median_abs_market_error":float(np.median([r["abs_market_error"] for r in rr])),
                              "median_halfspread":float(np.median([r["halfspread"] for r in rr]))})
    return {"selected_days":len(selected),"replicates":reps,"paths_per_scramble":2**power,
            "failed_contracts":failures,"aggregate":aggregate},cells


def run(panels,daily,out):
    days=json.loads(panels.read_text())
    results=json.loads(daily.read_text())
    fitmap={(r["date"],r["model"]):r for r in results["fits"]}
    # Explicit coverage check for the completed primary run.
    dates={d["date"] for d in days}
    covered={r["date"] for r in results["scores"]}|{r["date"] for r in results["failures"]}
    if dates!=covered:
        raise ValueError("calibration has not covered the complete prepared sample")
    selected=representative_test(days,fitmap)
    result={"quality":quality(days),"paired":paired_scores(results["scores"]),
            "stability":stability(results["fits"]),"expiry_sensitivity":expiry_sensitivity(selected,fitmap)}
    print("Quality, matched comparisons and expiry sensitivity complete",flush=True)
    result["qe_bridge"],cells=qe_bridge(selected,fitmap)
    out.mkdir(parents=True,exist_ok=True)
    (out/"qe_cells_PRIVATE.json").write_text(json.dumps(cells,indent=2,allow_nan=False)+"\n")
    (out/"diagnostics.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    # No private rows printed.
    print(json.dumps(result),flush=True)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--panels",required=True,type=Path)
    p.add_argument("--daily",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    run(a.panels,a.daily,a.out)


if __name__=="__main__":
    main()
