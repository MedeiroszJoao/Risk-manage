"""Restricted P/Q proxy inference and one-session index-proxy hedge evaluation.

HistoricalData.net data must stay local. Published reports contain aggregates.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from datetime import date
import io
import json
import math
from pathlib import Path
import time
import zipfile

import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.sparse import csr_matrix
from scipy.special import ndtr
from scipy.stats import ncx2

from .empirical_calibration import Panel, BOUNDS_LO, BOUNDS_HI, decode, encode
from .empirical_temporal import price_jacobian, robust_residual
from .empirical_diagnostics import block_interval

K_BOUNDS=(.05,30.)
N_BOOT=256


def pooled_q(panels, init):
    """Common four Q structural coordinates; separate state on each dev day.

    Equal-day robust loss; sparse analytic Jacobian with one state per date.
    """
    n=len(panels)
    lower=np.r_[np.full(n,BOUNDS_LO[0]),BOUNDS_LO[1:]]
    upper=np.r_[np.full(n,BOUNDS_HI[0]),BOUNDS_HI[1:]]
    starts=[np.r_[init[:,0],np.median(init[:,1:],axis=0)],
            np.r_[init[:,0],encode([.06,2.,.06,.5,-.7])[1:]]]
    idx=[]; cols=[]
    total=0
    for i,p in enumerate(panels):
        count=int(p.train.sum())
        idx.extend(np.repeat(np.arange(total,total+count),5))
        cols.extend(np.tile([i,n,n+1,n+2,n+3],count))
        total+=count
    idx=np.asarray(idx);cols=np.asarray(cols)
    cache={}
    def ev(z):
        if "z" in cache and np.array_equal(cache["z"],z):
            return cache["r"],cache["j"]
        rr=[];jj=[]
        for i,p in enumerate(panels):
            x=np.r_[z[i],z[n:]]
            price,jac=price_jacobian(p,x)
            m=p.train
            r=(price[m]-p.mid[m])/p.scale[m]
            u,du=robust_residual(r)
            norm=math.sqrt(n*len(r))
            rr.append(u/norm)
            jj.append((jac[m]/p.scale[m,None]*du[:,None]/norm).ravel())
        j=csr_matrix((np.concatenate(jj),(idx,cols)),shape=(total,n+4))
        r=np.concatenate(rr)
        cache.update(z=z.copy(),r=r,j=j)
        return r,j
    results=[]
    for z in starts:
        a=least_squares(lambda x:ev(x)[0],np.clip(z,lower+1e-9,upper-1e-9),
                        jac=lambda x:ev(x)[1],bounds=(lower,upper),x_scale="jac",
                        tr_solver="lsmr",tr_options={"atol":1e-10,"btol":1e-10},
                        max_nfev=100,ftol=1e-9,xtol=1e-9,gtol=1e-8)
        results.append(a)
    ok=[a for a in results if a.success]
    if not ok:
        raise ArithmeticError("no converged pooled Q fit")
    a=min(ok,key=lambda a:a.cost)
    return a.x[n:],a.x[:n],{"cost":float(a.cost),
           "starts":[{"success":bool(b.success),"nfev":int(b.nfev),
                      "cost":float(b.cost),"optimality":float(b.optimality)}
                     for b in results],"active_bounds":int(np.sum(a.active_mask!=0))}


def state_fit(panel,struct,initial):
    def obj(x):
        price=panel.prices(decode(np.r_[x,struct]))
        r=(price[panel.train]-panel.mid[panel.train])/panel.scale[panel.train]
        return float(np.mean(np.hypot(1,r)-1))
    # Fixed bounded scalar search plus explicit endpoints and previous state.
    a=minimize_scalar(obj,bounds=(BOUNDS_LO[0],BOUNDS_HI[0]),method="bounded",
                      options={"xatol":1e-10})
    if not a.success:
        raise ArithmeticError("variance state optimization failed")
    points=[a.x,BOUNDS_LO[0],BOUNDS_HI[0],initial]
    return min(points,key=obj)


def cir_scale(k,xi,h):
    return xi*xi*(-np.expm1(-k*h))/(4*k)


def loglik(k,a,xi,v,dt):
    c=cir_scale(k,xi,dt)
    d=4*a/(xi*xi)
    ll=ncx2.logpdf(v[1:]/c,d,np.exp(-k*dt)*v[:-1]/c)-np.log(c)
    return float(np.sum(ll)) if np.isfinite(ll).all() else -np.inf


def fit_p(a,xi,v,dt):
    fit=minimize_scalar(lambda z:-loglik(np.exp(z),a,xi,v,dt),
                        bounds=tuple(np.log(K_BOUNDS)),method="bounded",
                        options={"xatol":1e-9})
    candidates=[K_BOUNDS[0],K_BOUNDS[1],math.exp(fit.x)]
    k=max(candidates,key=lambda k:loglik(k,a,xi,v,dt))
    if not fit.success or not math.isfinite(loglik(k,a,xi,v,dt)):
        raise ArithmeticError("proxy transition likelihood failed")
    return k


def expected_integral(v,k,a,h):
    theta=a/k
    return theta*h+(v-theta)*(-np.expm1(-k*h))/k


def oracle_information(p, private):
    """Conditional continuous-path information, not option-data inference."""
    q, proxy = p["common_q"], p["p_proxy"]
    t, a, k = proxy["calendar_years"], proxy["shared_intercept"], proxy["kappa"]
    xi, kq = q["xi"], q["kappa"]
    v0 = math.exp(private["state_log_variance"][0])
    info = expected_integral(v0, k, a, t) / xi**2
    kl = (kq-k)**2*info/2
    tv = min(1., math.sqrt(kl/2))
    return {"conditional_continuous_path_fisher_information": float(info),
            "oracle_cramer_rao_sd_lower_bound": 1/math.sqrt(info),
            "conditional_path_kl_p_to_q": float(kl),
            "pinsker_tv_upper_bound": tv,
            "equal_prior_minimum_testing_error_lower_bound": (1-tv)/2,
            "scope": "Assumes known initial state, a and xi, continuous true variance observation, differentiable likelihood, admissible equivalent measures; conditional oracle, not an inference result for option proxies."}


def bootstrap_p(k,a,xi,v0,dt):
    """Oracle conditional parametric sensitivity, NOT a CI for latent data."""
    rng=np.random.default_rng(2026121502)
    out=[]
    for _ in range(N_BOOT):
        path=[v0]
        for h in dt:
            c=cir_scale(k,xi,h)
            path.append(c*rng.noncentral_chisquare(4*a/xi**2,
                                                  math.exp(-k*h)*path[-1]/c))
        out.append(fit_p(a,xi,np.asarray(path),dt))
    return np.asarray(out)


def physical(days,raw_fits):
    panels=[Panel(d,24) for d in days[:76]]
    init=np.asarray([raw_fits[d["date"]] for d in days[:76]])
    struct,dev_states,details=pooled_q(panels,init)
    p=decode(np.r_[dev_states[0],struct])
    _,kq,tq,xi,rho=p
    a=kq*tq
    states=[];free_losses=[];fixed_losses=[];max_grid=0.
    for i,d in enumerate(days):
        panel=Panel(d,24); refined=Panel(d,48)
        x0=dev_states[i] if i<76 else state_fit(panel,struct,states[-1])
        x=np.r_[x0,struct]
        # Development states were estimated jointly; validation/test states
        # use same-day TRAINING option quotes and frozen structural Q params.
        q=refined.prices(decode(x))
        max_grid=max(max_grid,float(np.max(np.abs(q-panel.prices(decode(x)))/panel.scale)))
        m=~panel.train
        fixed_losses.append(float(np.mean(((q-panel.mid)/panel.scale)[m]**2)))
        free_losses.append(float(np.mean(((refined.prices(decode(raw_fits[d["date"]]))-
                                           panel.mid)/panel.scale)[m]**2)))
        states.append(float(x0))
    if max_grid>.02:
        raise ArithmeticError("pooled Q quadrature gate failed")
    v=np.exp(states)
    times=np.array([(date.fromisoformat(d["date"])-date.fromisoformat(days[0]["date"])).days/365
                    for d in days])
    dt=np.diff(times)
    spot=np.array([np.median([e["spot"] for e in d["expiries"]]) for d in days])
    ret=np.diff(np.log(spot))
    kp=fit_p(a,xi,v[:76],dt[:75])
    draws=bootstrap_p(kp,a,xi,v[0],dt[:75])
    profile=[{"kappa_p":float(k),"excess_nll":float(loglik(kp,a,xi,v[:76],dt[:75])-
              loglik(k,a,xi,v[:76],dt[:75]))}
             for k in (.05,.1,.25,.5,1.,2.,4.,8.,16.,30.)]
    preds=[]; ewma=v[0]
    for i,h in enumerate(dt):
        # Previous extracted variance state is available at forecast origin.
        realized=ret[i]**2
        vals={"p_proxy":expected_integral(v[i],kp,a,h),
              "q_proxy":expected_integral(v[i],kq,a,h),
              "state_persistence":v[i]*h,"ewma94":ewma*h}
        for name,z in vals.items():
            preds.append({"split":days[i+1]["split"],"method":name,
                          "qlike":float(np.log(z)+realized/z),
                          "sq_integral_error":float((z-realized)**2),
                          "predicted":float(z),"realized":float(realized)})
        ewma=.94*ewma+.06*realized/h
    scores=[]
    for split in ("validation","test"):
        for method in ("p_proxy","q_proxy","state_persistence","ewma94"):
            rr=[x for x in preds if x["split"]==split and x["method"]==method]
            scores.append({"split":split,"method":method,"days":len(rr),
                           "mean_qlike":float(np.mean([x["qlike"] for x in rr])),
                           "rmse_integrated_variance":float(np.sqrt(np.mean([x["sq_integral_error"] for x in rr]))),
                           "ratio_total_forecast_realized":sum(x["predicted"] for x in rr)/sum(x["realized"] for x in rr)})
    h=30/365
    vrp=(expected_integral(v,kq,a,h)-expected_integral(v,kp,a,h))/h
    compare=[]
    for split in ("development","validation","test"):
        m=np.array([d["split"]==split for d in days])
        compare.append({"split":split,"days":int(m.sum()),
                        "mean_daily_mse_spread_common_q":float(np.mean(np.asarray(fixed_losses)[m])),
                        "mean_daily_mse_spread_free_q":float(np.mean(np.asarray(free_losses)[m])),
                        "model_30d_vrp_median":float(np.median(vrp[m])),
                        "model_30d_vrp_quantiles":np.quantile(vrp[m],[.1,.9]).tolist()})
    summary={"common_q":{"kappa":float(kq),"theta":float(tq),"xi":float(xi),"rho":float(rho),
                         "feller":float(2*a/xi**2),"optimizer":details,"max_grid_difference":max_grid},
             "p_proxy":{"kappa":float(kp),"theta":float(a/kp),"shared_intercept":float(a),
                        "sqrt_variance_risk_loading":float((kq-kp)/xi),
                        "development_transitions":75,"calendar_years":float(times[75]),
                        "at_bound":bool(kp in K_BOUNDS),
                        "excess_nll_q_vs_p":loglik(kp,a,xi,v[:76],dt[:75])-loglik(kq,a,xi,v[:76],dt[:75]),
                        "profile":profile,"oracle_bootstrap_reps":len(draws),
                        "oracle_kappa_quantiles":np.quantile(draws,[.025,.5,.975]).tolist(),
                        "oracle_risk_loading_quantiles":np.quantile((kq-draws)/xi,[.025,.5,.975]).tolist(),
                        "oracle_bound_hits":int(np.sum(np.isin(draws,K_BOUNDS)))},
             "scores":scores,"surface_and_vrp":compare,
             "interpretation":"Sequential plug-in with extracted variance as error-free proxy for transition likelihood. Not a joint latent-state likelihood, identified market price of risk, or confidence interval."}
    return summary,{"state_log_variance":states,"common_structure":struct.tolist()}


def match_quotes(z,prior,current):
    # Select universe at initiation, then match against the complete NEXT CSV,
    # not the next sparse calibration panel.
    want={q["contract"] for e in prior["expiries"] for q in e["quotes"]}
    found={}
    seen=set()
    with z.open("day_by_date/"+current["date"]+"_options.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline="")):
            key=r["contract"]
            if key not in want:
                continue
            if key in seen:
                raise ValueError("duplicate target contract")
            seen.add(key)
            if (r["underlying"],r["style"],r["settlement_time"])!=("SPXW","E","PM"):
                raise ValueError("contract metadata mismatch")
            try:
                b,a,s=float(r["bid"]),float(r["ask"]),float(r["underlying_close"])
            except (ValueError,TypeError):
                continue
            if not np.isfinite([b,a,s]).all() or b<0 or a<b or s<=0:
                continue
            found[key]=(b,a,s)
    return found


def deltas(panel,day,x):
    p=decode(x)
    v,_,_,xi,rho=p
    val,jac=price_jacobian(panel,x)
    spots=np.array([e["spot"] for e in day["expiries"]])[panel.idx]
    carry=np.array([math.log(e["forward"]/e["spot"])/e["t"]
                    for e in day["expiries"]])[panel.idx]
    # Exact scaling homogeneity; finite log-spot derivative with forward
    # proportional to spot and fixed carry/discount. Rebuild Fourier phase.
    phase=panel.phase.copy(); k=panel.k.copy(); df=panel.df.copy()
    h=1e-4
    prices=[]
    try:
        for shift in (h,-h):
            panel.k=k-shift
            panel.df=df*math.exp(shift)
            panel.phase=phase*np.exp(1j*shift*panel.u)
            prices.append(panel.prices(p))
    finally:
        panel.phase=phase;panel.k=k;panel.df=df
    delta=(prices[0]-prices[1])/(2*h*spots)
    mv=delta+rho*xi*jac[:,0]/(spots*v)
    vol=panel.market_iv
    sq=vol*np.sqrt(panel.t)
    d1=-panel.k/sq+sq/2
    bs=panel.df/spots*(ndtr(d1)-np.where(panel.call,0.,1.))
    vega=panel.df*np.exp(-d1*d1/2)/np.sqrt(2*np.pi)*np.sqrt(panel.t)
    return bs,delta,mv,vega/spots,spots,carry


def hedge_rows(days,raw_fits,archive):
    rows=[]; coverage=defaultdict(lambda:{"initiated":0,"matched":0,"invalid_iv":0,"expired":0})
    with zipfile.ZipFile(archive) as z:
        for i in range(len(days)-1):
            d,nxt=days[i],days[i+1]
            split=nxt["split"] # classify by realization date
            dt=(date.fromisoformat(nxt["date"])-date.fromisoformat(d["date"])).days/365
            panel=Panel(d,48)
            bs,dh,mv,vs,spots,carry=deltas(panel,d,raw_fits[d["date"]])
            found=match_quotes(z,d,nxt)
            qflat=[(e,q) for e in d["expiries"] for q in e["quotes"]]
            for j,(e,q) in enumerate(qflat):
                if panel.train[j]:
                    continue
                cov=coverage[split];cov["initiated"]+=1
                if date.fromisoformat(e["expiry"])<=date.fromisoformat(nxt["date"]):
                    cov["expired"]+=1
                    continue
                if not np.isfinite([bs[j],dh[j],mv[j],vs[j]]).all():
                    cov["invalid_iv"]+=1
                    continue
                if q["contract"] not in found:
                    continue
                b,ask,s1=found[q["contract"]]
                s0=spots[j]
                r=e["rate_proxy"];qyield=r-carry[j]
                # Index proxy, with dividend and financing approximated using
                # initiation carry/rates. Not a traded total-return asset.
                growth=math.exp(r*dt)
                X=s1-s0+s0*(math.expm1(qyield*dt)-math.expm1(r*dt))
                Y=(b+ask)/2-panel.mid[j]*growth
                cost=(ask-b)/2+(panel.ask[j]-panel.bid[j])/2*growth
                rows.append({"split":split,"date":nxt["date"],"X":float(X),"Y":float(Y),
                             "cost":float(cost),"bs":float(bs[j]),"heston":float(dh[j]),
                             "mv":float(mv[j]),"vega_spot":float(vs[j])})
                cov["matched"]+=1
            if i%25==0:print("Hedge match",i+1,"/126",flush=True)
    return rows,dict(coverage)


def hedge_report(rows,coverage):
    train=[r for r in rows if r["split"]=="development"]
    counts=defaultdict(int)
    for r in train:counts[r["date"]]+=1
    denom=sum((r["X"]*r["vega_spot"])**2/counts[r["date"]] for r in train)
    beta=sum((r["X"]*r["vega_spot"])*(r["Y"]-r["bs"]*r["X"])/counts[r["date"]]
             for r in train)/denom
    results=[]; paired=[]
    for split in ("development","validation","test"):
        rr=[r for r in rows if r["split"]==split]
        dates=sorted({r["date"] for r in rr})
        values={}
        for name in ("unhedged","bs","heston","mv","empirical_bs"):
            delta=np.array([0. if name=="unhedged" else
                  r["bs"]+beta*r["vega_spot"] if name=="empirical_bs" else r[name] for r in rr])
            pnl=np.array([r["Y"] for r in rr])-delta*np.array([r["X"] for r in rr])
            net=pnl-np.array([r["cost"] for r in rr])
            daily=np.array([np.mean(pnl[[r["date"]==d for r in rr]]**2) for d in dates])
            values[name]=daily
            results.append({"split":split,"method":name,"days":len(dates),"observations":len(rr),
                            "rmse":float(np.sqrt(np.mean(pnl*pnl))),"mean":float(np.mean(pnl)),
                            "std":float(np.std(pnl,ddof=1)),
                            "equal_day_rmse":float(np.sqrt(daily.mean())),
                            "roundtrip_option_cost_rmse":float(np.sqrt(np.mean(net*net))),
                            "roundtrip_option_cost_mean":float(np.mean(net))})
        for name in ("heston","mv","empirical_bs"):
            diff=values[name]-values["bs"]
            paired.append({"split":split,"method":name,"days":len(dates),
                           "mean_daily_mse_difference_vs_bs":float(diff.mean()),
                           "block_intervals":{str(b):block_interval(diff,b) for b in (5,10)}})
    return {"coverage":coverage,"empirical_beta":float(beta),"scores":results,"paired":paired,
            "scope":"Long option, short synthetic index exposure; indicative EOD P&L, not executable hedge. No futures/ETF basis or costs, quote synchronization or actual dividends."}


def run(panels,temporal,archive,out):
    start=time.perf_counter()
    days=json.loads(panels.read_text())
    if len(days)!=127 or [d["split"] for d in days]!=["development"]*76+["validation"]*25+["test"]*26:
        raise ValueError("unexpected frozen sample")
    data=json.loads(temporal.read_text())
    fits={r["date"]:np.array(r["x"]) for r in data["fits"] if r["lambda"]==0}
    if len(fits)!=127:
        raise ValueError("missing daily estimates")
    out.mkdir(parents=True,exist_ok=True)
    p,private=physical(days,fits)
    (out/"physical_PRIVATE.json").write_text(json.dumps(private,allow_nan=False))
    (out/"physical_summary.json").write_text(json.dumps(p,indent=2,allow_nan=False)+"\n")
    (out/"information_summary.json").write_text(json.dumps(oracle_information(p,private),indent=2,allow_nan=False)+"\n")
    print("Restricted P/Q proxy inference complete",flush=True)
    rows,cov=hedge_rows(days,fits,archive)
    h=hedge_report(rows,cov)
    (out/"hedge_PRIVATE.json").write_text(json.dumps(rows,allow_nan=False))
    (out/"hedge_summary.json").write_text(json.dumps(h,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"physical":p,"hedge":h,"elapsed_seconds":time.perf_counter()-start}),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--panels",type=Path,required=True)
    p.add_argument("--temporal",type=Path,required=True)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    run(a.panels,a.temporal,a.archive,a.out)


if __name__=="__main__":
    main()
