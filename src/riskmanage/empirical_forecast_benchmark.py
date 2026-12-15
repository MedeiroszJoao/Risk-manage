"""Supplementary causal nonparametric baseline on the same fixed sample.

No future observations enter price prediction. This benchmark is exploratory,
not used in the pre-frozen regularization selection.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .empirical_calibration import Panel, black, decode
from .empirical_temporal import previous_inputs, freeze_score, loss, aggregate
from .empirical_diagnostics import block_interval


def sticky_smile(prev, forecast):
    """Interpolate prior training implied vols in log-moneyness, then maturity.

    Flat extrapolation of implied volatility outside observed knots.
    Nonparametric baseline, no guarantee of static arbitrage freedom.
    """
    ts=[]; smiles=[]
    for i,t in enumerate(prev.ts):
        m=(prev.idx==i)&prev.train&np.isfinite(prev.market_iv)
        if not m.any():
            continue
        kk=prev.k[m]; vv=prev.market_iv[m]
        order=np.argsort(kk)
        smiles.append(np.interp(forecast.k,kk[order],vv[order]))
        ts.append(t)
    if len(ts)<2:
        raise ValueError("insufficient previous smile coverage")
    vols=np.array([np.interp(t,ts,[s[j] for s in smiles])
                   for j,t in enumerate(forecast.t)])
    return black(vols*vols*forecast.t,forecast.k,forecast.call)*forecast.df


def keys(day):
    return [(e["expiry"],q["strike"],q["kind"]) for e in day["expiries"] for q in e["quotes"]]


def run(panels,temporal,out):
    days=json.loads(panels.read_text())
    fitted=json.loads(temporal.read_text())
    states={(r["date"],r["lambda"]):np.asarray(r["x"]) for r in fitted["fits"]}
    rows=[]; overlaps=[]; matched=[]
    for i in range(1,len(days)):
        day,prior=days[i],days[i-1]
        if day["split"] not in ("validation","test"):
            continue
        actual=Panel(day,48); prev=Panel(prior,48)
        fc=Panel(previous_inputs(prior,day),48)
        h=~actual.train
        pred=sticky_smile(prev,fc)
        r=loss(actual,pred,h)
        rows.append({"date":day["date"],"split":day["split"],"lambda":0.,
                     "kind":"sticky_smile_forecast",**r})
        # Known prior contract universe. Measure overlap on the fixed PR15
        # target panel; missing quotes are not filled and not assumed missing at random.
        pkeys=keys(prior); ckeys=keys(day)
        lookup={key:j for j,key in enumerate(pkeys)}
        common=np.array([key in lookup for key in ckeys])
        common &= h
        prev_target=sum(k in set(ckeys) for k in pkeys)
        overlaps.append({"split":day["split"],"prior_selected":len(pkeys),
                         "prior_selected_matched":prev_target,"target_holdout":int(h.sum()),
                         "target_holdout_matched":int(common.sum())})
        if not common.any():
            continue
        persist=np.zeros_like(actual.mid)
        for j,key in enumerate(ckeys):
            if common[j]:persist[j]=prev.mid[lookup[key]]
        raw=freeze_score(actual,fc,states[(prior["date"],0.)])
        matched.append({"date":day["date"],"split":day["split"],"lambda":0.,
                        "kind":"quote_persistence_matched",**loss(actual,persist,common)})
        matched.append({"date":day["date"],"split":day["split"],"lambda":0.,
                        "kind":"heston_unregularized_matched",**loss(actual,raw,common)})
        matched.append({"date":day["date"],"split":day["split"],"lambda":0.,
                        "kind":"sticky_smile_matched",**loss(actual,pred,common)})
    paired=[]
    for split in ("validation","test"):
        baseline={r["date"]:r for r in rows if r["split"]==split}
        models=sorted({r["lambda"] for r in fitted["rows"] if r["split"]==split
                       and r["kind"]=="strict_forecast"})
        for lam in models:
            ref={r["date"]:r for r in fitted["rows"] if r["split"]==split
                 and r["lambda"]==lam and r["kind"]=="strict_forecast"}
            if baseline.keys()!=ref.keys():
                raise ValueError("incomplete benchmark coverage")
            if any(baseline[k]["n"]!=ref[k]["n"] for k in ref):
                raise ValueError("unequal benchmark quote counts")
            delta=np.array([baseline[d]["daily_spread_rmse"]-ref[d]["daily_spread_rmse"]
                            for d in sorted(ref)])
            paired.append({"split":split,"lambda":lam,"days":len(delta),
                           "mean_sticky_minus_heston_spread_rmse":float(delta.mean()),
                           "sticky_better_days":int(np.sum(delta<0)),
                           "block_intervals":{str(b):block_interval(delta,b) for b in (5,10)}})
    overlap_agg=[]
    for split in ("validation","test"):
        rr=[x for x in overlaps if x["split"]==split]
        overlap_agg.append({"split":split,"days":len(rr),
                            **{k:sum(x[k] for x in rr) for k in
                               ("prior_selected","prior_selected_matched","target_holdout","target_holdout_matched")}})
    summary={"scores":aggregate(rows+matched),"paired":paired,"overlap":overlap_agg,
             "notes":["Supplementary after protocol freeze; not used in selection.",
                      "Sticky smile uses only prior training implied vols and prior carry/spot.",
                      "Matched quote persistence on intersection; conditional on observation, no imputation."]}
    out.write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps(summary),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--panels",required=True,type=Path)
    p.add_argument("--temporal",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    run(a.panels,a.temporal,a.out)


if __name__=="__main__":
    main()
