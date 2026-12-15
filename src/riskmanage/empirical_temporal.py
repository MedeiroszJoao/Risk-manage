"""Causal temporal calibration and Feller profile diagnostics (local data only)."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.optimize import least_squares, minimize

from .empirical_calibration import (Panel, DEFAULT, ALT, BOUNDS_LO, BOUNDS_HI,
                                    decode, encode, feller, valid_prices)
from .empirical_diagnostics import block_interval

PENALTIES = (0., 1., 10., 100.)
WEIGHTS = np.array([.25, 1., 1., 1., 1.])
PROFILE = (.25,.35,.45,.5,.6,2/3,.8,1.,1.25,1.5)


def price_jacobian(panel, x):
    """Differentiate the affine transform in log/Fisher coordinates.

    No complex-step applied to the real-valued Lewis integrand. Continuous
    branch of complex log is assumed locally, as in the base characteristic
    function; comparisons with central differences and adaptive pricing follow.
    """
    v,k,theta,xi,rho=decode(x)
    u=panel.u-.5j
    iu=1j*u
    U=u*u+iu
    beta=k-rho*xi*iu
    db=np.zeros((len(u),5),complex)
    db[:,1]=k
    db[:,3]=-rho*xi*iu
    db[:,4]=-xi*(1-rho*rho)*iu
    sx=np.array([0.,0.,0.,2.,0.])
    d=np.sqrt(beta*beta+xi*xi*U)
    dd=(beta[:,None]*db+.5*xi*xi*U[:,None]*sx)/d[:,None]
    a,b=beta-d,beta+d
    da,bb=db-dd,db+dd
    g=a/b
    dg=(da-g[:,None]*bb)/b[:,None]
    t=panel.ts[:,None]
    E=np.exp(-t*d)
    dE=-t[:,:,None]*E[:,:,None]*dd[None,:,:]
    N=1-g*E
    dN=-dg[None,:,:]*E[:,:,None]-g[None,:,None]*dE
    L=np.log(N/(1-g))
    dL=dN/N[:,:,None]+dg[None,:,:]/(1-g)[None,:,None]
    pref=k*theta/(xi*xi)
    C=pref*(a*t-2*L)
    dC=pref*(da[None,:,:]*t[:,:,None]-2*dL)+C[:,:,None]*np.array([0.,1.,1.,-2.,0.])
    D=(a/(xi*xi))*(1-E)/N
    dD=((da-a[:,None]*sx)[None,:,:]*(1-E)[:,:,None]
        -a[None,:,None]*dE)/(xi*xi*N[:,:,None])-D[:,:,None]*dN/N[:,:,None]
    exponent=C+D*v
    de=dC+dD*v
    de[:,:,0]+=D*v
    cf=np.exp(exponent)
    ii=panel.idx
    integral=np.real(np.einsum("ij,ij->i",panel.phase,cf[ii]))
    deriv=np.real(np.einsum("ij,ijk->ik",panel.phase,(cf[:,:,None]*de)[ii]))
    coef=np.exp(panel.k/2)/np.pi
    call=1-coef*integral
    prices=np.where(panel.call,call,call-1+np.exp(panel.k))*panel.df
    jac=-(panel.df*coef)[:,None]*deriv
    if not np.isfinite(prices).all() or not np.isfinite(jac).all():
        raise ArithmeticError("nonfinite Fourier gradient")
    return prices,jac


def robust_residual(r):
    # Residual whose squared norm equals twice sum of soft-L1 losses.
    s=np.hypot(1.,r)
    return r*np.sqrt(2/(s+1)),np.sqrt((s+1)/2)/s


def fit(panel, lam, prior=None, max_nfev=80):
    mask=panel.train
    n=int(mask.sum())
    if n<6:
        raise ValueError("too few training quotes")
    anchor=None if prior is None else np.asarray(prior)
    reg=0. if anchor is None else lam
    starts=[encode(DEFAULT),encode(ALT) if anchor is None else anchor.copy()]
    cache={}
    def evaluate(x):
        if "x" not in cache or not np.array_equal(cache["x"],x):
            val,jac=price_jacobian(panel,x)
            r=(val[mask]-panel.mid[mask])/panel.scale[mask]
            rr,drr=robust_residual(r)
            j=jac[mask]/panel.scale[mask,None]
            result=rr/math.sqrt(n)
            jacobian=drr[:,None]*j/math.sqrt(n)
            if reg:
                result=np.r_[result,math.sqrt(reg)*WEIGHTS*(x-anchor)]
                jacobian=np.vstack([jacobian,math.sqrt(reg)*np.diag(WEIGHTS)])
            cache.update(x=x.copy(),res=result,jac=jacobian)
        return cache["res"],cache["jac"]
    trials=[]
    for st in starts:
        try:
            opt=least_squares(lambda x:evaluate(x)[0],st,jac=lambda x:evaluate(x)[1],
                              bounds=(BOUNDS_LO,BOUNDS_HI),x_scale="jac",max_nfev=max_nfev,
                              ftol=1e-9,xtol=1e-9,gtol=1e-9)
            if opt.success:
                trials.append(opt)
        except (ArithmeticError,ValueError,FloatingPointError):
            pass
    if not trials:
        raise ArithmeticError("no successful regularized calibration")
    opt=min(trials,key=lambda z:z.cost)
    return opt.x,float(opt.cost)


def calibrated(panel,refined,lam,prior):
    x,cost=fit(panel,lam,prior)
    p=decode(x)
    vals=refined.prices(p)
    err=float(np.max(np.abs(vals-panel.prices(p))/panel.scale))
    if err>.02:
        raise ArithmeticError("refinement gate failed")
    if not valid_prices(panel,vals):
        raise ArithmeticError("price bounds failed")
    return x,vals,err,cost


def previous_inputs(previous,current):
    """Construct price inputs without current-day quote values, spot or curves.

    Only current contract specs (strike, expiration, kind) and target date
    enter the forecast. Target inclusion is ex-post sample selection.
    """
    prev=previous["expiries"]
    ts=np.array([e["t"] for e in prev])
    spot=float(np.median([e["spot"] for e in prev]))
    rates=np.array([e["rate_proxy"] for e in prev])
    carries=np.array([math.log(e["forward"]/e["spot"])/e["t"] for e in prev])
    d=date.fromisoformat(current["date"])
    prev_date=date.fromisoformat(previous["date"])
    if d<=prev_date:
        raise ValueError("forecast must advance chronologically")
    exp=[]
    for e in current["expiries"]:
        t=(date.fromisoformat(e["expiry"])-d).days/365
        if t<=0:
            raise ValueError("expired contract")
        r=float(np.interp(t,ts,rates))
        carry=float(np.interp(t,ts,carries))
        f=spot*math.exp(carry*t)
        # Panel requires quote fields; inject constants, never current values.
        qs=[{"strike":q["strike"],"kind":q["kind"],"k":math.log(q["strike"]/f),
             "mid":1.,"bid":.9,"ask":1.1,"strike_holdout":q["strike_holdout"]}
            for q in e["quotes"]]
        exp.append({"t":t,"discount":math.exp(-r*t),"forward":f,
                    "maturity_holdout":e["maturity_holdout"],"quotes":qs})
    return {"date":current["date"],"split":current["split"],"expiries":exp}


def loss(panel,values,mask):
    if not mask.any():
        raise ValueError("empty evaluation set")
    e=(values-panel.mid)[mask]
    z=e/panel.scale[mask]
    return {"n":int(mask.sum()),"sq_price":float(e@e),"sq_spread":float(z@z),
            "daily_price_rmse":float(np.sqrt(np.mean(e*e))),
            "daily_spread_rmse":float(np.sqrt(np.mean(z*z))),
            "hit":int(np.sum((values[mask]>=panel.bid[mask])&(values[mask]<=panel.ask[mask])))}


def freeze_score(panel,forecast,params):
    p=decode(params)
    val=forecast.prices(p)
    # Verify both intrinsic and upper bound under *forecast* inputs.
    lower=forecast.df*np.where(forecast.call,np.maximum(1-np.exp(forecast.k),0),
                               np.maximum(np.exp(forecast.k)-1,0))
    if not valid_prices(forecast,val) or np.any(val<lower-1e-6):
        raise ArithmeticError("forecast price bound violation")
    return val


def profile_fit(panel,x0,target):
    """Optimize mean soft-L1 price loss at fixed Feller ratio.

    Linear constraint on log(kappa)+log(theta) enforces xi bounds.
    SLSQP uses analytic derivative from the affine transform.
    """
    mask=panel.train
    use=[0,1,2,4]
    lo=BOUNDS_LO[use]; hi=BOUNDS_HI[use]
    def expand(z):
        x=np.insert(z,3,.5*(math.log(2/target)+z[1]+z[2]))
        return x
    def obj(z):
        x=expand(z); p,j=price_jacobian(panel,x)
        r=(p[mask]-panel.mid[mask])/panel.scale[mask]
        J=j[mask]/panel.scale[mask,None]
        grad=np.mean((r/np.hypot(1,r))[:,None]*J,axis=0)
        g=grad[use].copy();g[1:3]+=.5*grad[3]
        return float(np.mean(np.hypot(1,r)-1)),g
    def constraint(z):
        xi_log=expand(z)[3]
        return np.array([xi_log-BOUNDS_LO[3],BOUNDS_HI[3]-xi_log])
    def constraint_jac(z):
        return np.array([[0.,.5,.5,0.],[0.,-.5,-.5,0.]])
    sols=[]
    for start in (x0[use],encode(DEFAULT)[use]):
        opt=minimize(obj,start,jac=True,bounds=list(zip(lo,hi)),method="SLSQP",
                     constraints={"type":"ineq","fun":constraint,"jac":constraint_jac},
                     options={"maxiter":120,"ftol":1e-10})
        if opt.success and min(constraint(opt.x))>=-1e-8:
            sols.append(opt)
    if not sols:
        raise ArithmeticError("profile fit failed")
    best=min(sols,key=lambda a:a.fun)
    x=expand(best.x)
    if abs(feller(decode(x))-target)>1e-9:
        raise ArithmeticError("profile constraint failed")
    return float(best.fun),x


def aggregate(rows):
    out=[]
    groups=defaultdict(list)
    for r in rows:
        groups[r["split"],r["lambda"],r["kind"]].append(r)
    for (split,lam,kind),rr in sorted(groups.items()):
        n=sum(r["n"] for r in rr)
        out.append({"split":split,"lambda":lam,"kind":kind,"days":len(rr),"quotes":n,
                    "price_rmse":math.sqrt(sum(r["sq_price"] for r in rr)/n),
                    "spread_rmse":math.sqrt(sum(r["sq_spread"] for r in rr)/n),
                    "mean_daily_price_rmse":float(np.mean([r["daily_price_rmse"] for r in rr])),
                    "mean_daily_spread_rmse":float(np.mean([r["daily_spread_rmse"] for r in rr])),
                    "bidask_hit":sum(r["hit"] for r in rr)/n})
    return out


def stability(fits):
    out=[]
    groups=defaultdict(list)
    for row in fits:groups[row["split"],row["lambda"]].append(row)
    for (split,lam),rr in sorted(groups.items()):
        x=np.array([r["x"] for r in rr])
        nu=np.array([feller(decode(z)) for z in x])
        out.append({"split":split,"lambda":lam,"days":len(rr),
                    "median_abs_log_fisher_move":np.median(np.abs(np.diff(x,axis=0)),axis=0).tolist(),
                    "median_feller":float(np.median(nu)),"below_one":int(np.sum(nu<1)),
                    "below_two_thirds":int(np.sum(nu<2/3)),
                    "max_refinement_spread_units":max(r["refinement"] for r in rr)})
    return out


def run(path,out):
    start=time.perf_counter()
    days=json.loads(path.read_text())
    if len(days)!=127 or [d["split"] for d in days]!=["development"]*76+["validation"]*25+["test"]*26:
        raise ValueError("expected complete frozen PR15 sample")
    if any(a["date"]>=b["date"] for a,b in zip(days,days[1:])):
        raise ValueError("dates out of order")
    rows=[]; fits=[]; states={}; chosen=None; profile_rows=[]
    out.mkdir(parents=True,exist_ok=True)
    for i,day in enumerate(days):
        split=day["split"]
        if split=="test" and chosen is None:
            # Each candidate must have completed the same 25 validation dates.
            val=[r for r in rows if r["split"]=="validation" and r["kind"]=="strict_forecast"]
            scores={penalty:np.mean([r["daily_spread_rmse"] for r in val if r["lambda"]==penalty]) for penalty in PENALTIES}
            if any(sum(r["lambda"]==penalty for r in val)!=25 for penalty in PENALTIES):
                raise ArithmeticError("incomplete validation coverage")
            chosen=min(PENALTIES,key=lambda penalty:(scores[penalty],penalty))
            print("Frozen selection",chosen,"validation scores",scores,flush=True)
        active=PENALTIES if split!="test" else tuple(sorted({0.,chosen}))
        panel=Panel(day,24); refined=Panel(day,48)
        hold=~panel.train
        forecast=Panel(previous_inputs(days[i-1],day),48) if i else None
        # Predict before observing current-day calibration target.
        for lam in active:
            prior=states.get(lam)
            if prior is not None:
                pred=freeze_score(panel,forecast,prior)
                conditional=freeze_score(panel,refined,prior)
                for kind,val in (("strict_forecast",pred),("conditional_forecast",conditional)):
                    rows.append({"date":day["date"],"split":split,"lambda":lam,"kind":kind,
                                 **loss(panel,val,hold)})
            x,values,err,cost=calibrated(panel,refined,lam,prior)
            states[lam]=x
            rows.append({"date":day["date"],"split":split,"lambda":lam,"kind":"same_day_holdout",
                         **loss(panel,values,hold)})
            fits.append({"date":day["date"],"split":split,"lambda":lam,"x":x.tolist(),
                         "refinement":err,"cost":cost})
        if i in (101,114,126):
            x0=states[0.]
            base=price_jacobian(panel,x0)[0]
            r=(base[panel.train]-panel.mid[panel.train])/panel.scale[panel.train]
            minimum=float(np.mean(np.hypot(1,r)-1))
            for target in PROFILE:
                c,x=profile_fit(panel,x0,target)
                values=refined.prices(decode(x))
                if np.max(np.abs(panel.prices(decode(x))-values)/panel.scale)>.02:
                    raise ArithmeticError("profile quadrature discrepancy")
                profile_rows.append({"date":day["date"],"target":target,"mean_loss":c,
                                     "excess_loss":c-minimum,
                                     "holdout_spread_rmse":loss(panel,values,hold)["daily_spread_rmse"]})
        if i%10==0 or i==126:
            print("Temporal day",i+1,"/127","elapsed",round(time.perf_counter()-start,1),flush=True)
        # private checkpoint (no partial output misrepresented as full study)
        tmp=out/"temporal_PRIVATE.tmp"
        tmp.write_text(json.dumps({"rows":rows,"fits":fits,"profiles":profile_rows},allow_nan=False))
        tmp.replace(out/"temporal_PRIVATE.json")
    paired=[]
    if chosen!=0:
        for kind in ("strict_forecast","conditional_forecast","same_day_holdout"):
            base={r["date"]:r for r in rows if r["split"]=="test" and r["lambda"]==0 and r["kind"]==kind}
            alt={r["date"]:r for r in rows if r["split"]=="test" and r["lambda"]==chosen and r["kind"]==kind}
            if base.keys()!=alt.keys() or len(base)!=26:
                raise ArithmeticError("unequal test coverage")
            delta=np.array([alt[d]["daily_spread_rmse"]-base[d]["daily_spread_rmse"] for d in sorted(base)])
            paired.append({"kind":kind,"days":len(delta),"mean_alt_minus_unregularized":float(delta.mean()),
                           "block_intervals":{str(b):block_interval(delta,b) for b in (5,10)},
                           "days_regularized_lower":int(np.sum(delta<0))})
    profiles=[]
    for target in PROFILE:
        rr=[r for r in profile_rows if r["target"]==target]
        profiles.append({"feller":target,"days":len(rr),
                         "mean_excess_train_loss":float(np.mean([r["excess_loss"] for r in rr])),
                         "min_excess_train_loss":min(r["excess_loss"] for r in rr),
                         "mean_holdout_spread_rmse":float(np.mean([r["holdout_spread_rmse"] for r in rr]))})
    summary={"selected_lambda":chosen,"candidate_lambdas":list(PENALTIES),
             "scores":aggregate(rows),"stability":stability(fits),"paired":paired,
             "profiles":profiles,"profile_fits":len(profile_rows),"completed_days":len(days),
             "elapsed_seconds":time.perf_counter()-start}
    (out/"temporal_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps(summary),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--panels",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    run(a.panels,a.out)


if __name__=="__main__":
    main()
