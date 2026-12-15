"""Empirical SPXW Heston calibration, conditional holdouts, local-only outputs."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.optimize import least_squares
from scipy.special import ndtr
from numpy.polynomial.legendre import leggauss

from riskmanage.heston import HestonParameters, heston_prices_fourier_batch
from riskmanage.volatility_surface import ssvi_total_variance, ssvi_static_arbitrage_certificate

BOUNDS_LO = np.array([np.log(.0001), np.log(.05), np.log(.002), np.log(.01), np.arctanh(-.995)])
BOUNDS_HI = np.array([np.log(1.), np.log(20.), np.log(1.), np.log(4.), np.arctanh(.995)])
DEFAULT = np.array([.06, 2., .06, .5, -.7])
ALT = np.array([.09, 5., .09, 1., -.85])


def encode(p, constrained=False):
    p = np.asarray(p, float)
    x = np.r_[np.log(p[:4]), np.arctanh(p[4])]
    if constrained:
        limit = min(4., np.sqrt(2*p[1]*p[2]))
        x[3] = (p[3]-.01)/(limit-.01)
    lo, hi = bounds(constrained)
    return np.clip(x, lo+1e-7, hi-1e-7)


def bounds(constrained):
    lo, hi = BOUNDS_LO.copy(), BOUNDS_HI.copy()
    if constrained:
        lo[3], hi[3] = 0., 1.
    return lo, hi


def decode(x, constrained=False):
    p = np.r_[np.exp(x[:4]), np.tanh(x[4])]
    if constrained:
        p[3] = .01+x[3]*(min(4., np.sqrt(2*p[1]*p[2]))-.01)
    return p


def feller(p):
    return float(2*p[1]*p[2]/p[3]**2)


def grid(order):
    # Dense near zero and progressively wider panels, refine both order and cutoff.
    edges = [0,1,4,12,28,56,112,224,448,896,1792]
    if order >= 48:
        edges.append(3584)
    x,w = leggauss(order)
    u = np.concatenate([(b-a)/2*x+(a+b)/2 for a,b in zip(edges,edges[1:])])
    weights = np.concatenate([(b-a)/2*w for a,b in zip(edges,edges[1:])])
    return u, weights


class Panel:
    def __init__(self, day, order=24):
        self.day = day
        self.ts = np.array([e["t"] for e in day["expiries"]])
        rows = [(i,e,q) for i,e in enumerate(day["expiries"]) for q in e["quotes"]]
        self.idx = np.array([i for i,_,_ in rows])
        self.t = self.ts[self.idx]
        self.k = np.array([q["k"] for _,_,q in rows])
        self.strike = np.array([q["strike"] for _,_,q in rows])
        self.df = np.array([e["discount"]*e["forward"] for _,e,_ in rows])
        self.call = np.array([q["kind"]=="call" for _,_,q in rows])
        self.mid = np.array([q["mid"] for _,_,q in rows])
        self.bid = np.array([q["bid"] for _,_,q in rows])
        self.ask = np.array([q["ask"] for _,_,q in rows])
        self.scale = np.maximum((self.ask-self.bid)/2,.25)
        self.maturity_test = np.array([e["maturity_holdout"] for _,e,_ in rows])
        self.strike_test = np.array([q["strike_holdout"] for _,_,q in rows]) & ~self.maturity_test
        self.train = ~(self.maturity_test | self.strike_test)
        self.market_iv = implied(self.mid/self.df,self.k,self.t,self.call)
        self.u, w = grid(order)
        self.phase = np.exp(-1j*self.k[:,None]*self.u)*(w/(self.u**2+.25))
        self.order = order

    def prices(self, p):
        # Same affine g representation as the production Heston CF, expressed
        # under unit forward and zero carry; batched over maturity and frequency.
        v,kappa,theta,xi,rho = p
        u = self.u-.5j
        iu = 1j*u
        beta = kappa-rho*xi*iu
        d = np.sqrt(beta*beta+xi*xi*(u*u+iu))
        g = (beta-d)/(beta+d)
        em = np.exp(-self.ts[:,None]*d)
        c = kappa*theta/(xi*xi)*((beta-d)*self.ts[:,None]-2*np.log((1-g*em)/(1-g)))
        dc = (beta-d)/(xi*xi)*(-np.expm1(-self.ts[:,None]*d))/(1-g*em)
        cf = np.exp(c+dc*v)
        integral = np.real(np.einsum("ij,ij->i",self.phase,cf[self.idx]))
        call = 1-np.exp(self.k/2)*integral/np.pi
        val = np.where(self.call,call,call-1+np.exp(self.k))*self.df
        if not np.isfinite(val).all():
            raise ArithmeticError("nonfinite fixed Fourier prices")
        return val

    def masks(self):
        return {"train":self.train,"strike_holdout":self.strike_test,
                "maturity_holdout":self.maturity_test}


def black(w,k,call):
    w = np.maximum(w,1e-16)
    sq = np.sqrt(w)
    d1 = -k/sq+.5*sq
    d2 = d1-sq
    return np.where(call,ndtr(d1)-np.exp(k)*ndtr(d2),
                    np.exp(k)*ndtr(-d2)-ndtr(-d1))


def implied(price,k,t,call):
    hi = np.full_like(k,5.)
    lo = np.zeros_like(k)
    upper = np.where(call,1.,np.exp(k))
    valid = (price>0)&(price<upper)&(price<black(hi**2*t,k,call))
    for _ in range(38):
        m = (hi+lo)/2
        small = black(m*m*t,k,call)<price
        lo = np.where(small,m,lo)
        hi = np.where(small,hi,m)
    return np.where(valid,(lo+hi)/2,np.nan)


def fit_heston(panel, constrained, previous=None, max_nfev=60):
    lo, hi = bounds(constrained)
    starts = [encode(DEFAULT,constrained),
              encode(previous if previous is not None else ALT,constrained)]
    train = panel.train
    def residual(x):
        return ((panel.prices(decode(x,constrained))-panel.mid)/panel.scale)[train]
    trials = []
    for start in starts:
        try:
            a = least_squares(residual,start,bounds=(lo,hi),jac="2-point",
                              loss="soft_l1",f_scale=1.,x_scale="jac",max_nfev=max_nfev)
            trials.append(a)
        except (ValueError,ArithmeticError,FloatingPointError):
            continue
    successful = [a for a in trials if a.success]
    if not successful:
        raise ArithmeticError("no converged Heston start")
    fit = min(successful,key=lambda a:a.cost)
    p = decode(fit.x,constrained)
    # SVD of raw spread-scaled price sensitivity in natural log/Fisher coordinates,
    # not robust-loss-scaled solver Jacobian or a covariance estimator.
    x = np.r_[np.log(p[:4]),np.arctanh(p[4])]
    jac = []
    for j in range(5):
        step = np.zeros(5); step[j]=1e-4
        jac.append(((panel.prices(decode(x+step))-panel.prices(decode(x-step)))/
                    (2e-4*panel.scale))[train])
    singular = np.linalg.svd(np.array(jac).T,compute_uv=False)
    info = {"params":p.tolist(),"feller":feller(p),"cost":float(fit.cost),
            "nfev":int(sum(a.nfev for a in trials)),
            "converged_starts":len(successful),"starts":len(starts),
            "bound_active":bool(np.any(np.isclose(fit.x,lo,atol=1e-5)) or
                                np.any(np.isclose(fit.x,hi,atol=1e-5))),
            "jac_condition":float(singular[0]/max(singular[-1],1e-15))}
    return p,info


def pava(values):
    # Equal-expiry isotonic projection, not a fitted market discount curve.
    blocks=[]
    for v in values:
        blocks.append([float(v),1])
        while len(blocks)>1 and blocks[-2][0]>blocks[-1][0]:
            b,n=blocks.pop(); a,m=blocks.pop()
            blocks.append([(a*m+b*n)/(m+n),m+n])
    return np.concatenate([np.full(n,v) for v,n in blocks])


def fit_surfaces(panel):
    times=[]; vals=[]
    for i,t in enumerate(panel.ts):
        m=(panel.idx==i)&panel.train&np.isfinite(panel.market_iv)
        if not m.any():
            continue
        kk=panel.k[m]; ww=panel.market_iv[m]**2*t
        # Only training strikes; interpolation of implied total variance at k=0.
        times.append(t); vals.append(float(np.interp(0.,kk,ww)))
    if len(times)<2:
        raise ArithmeticError("insufficient training ATM anchors")
    values=pava(vals)
    theta=np.interp(panel.t,times,values)
    base=black(theta,panel.k,panel.call)*panel.df
    def prices(x):
        rho,beta,gamma=x
        w=ssvi_total_variance(panel.k,theta,rho,beta/(1+abs(rho)),gamma)
        return black(w,panel.k,panel.call)*panel.df
    def res(x):return ((prices(x)-panel.mid)/panel.scale)[panel.train]
    fits=[least_squares(res,start,bounds=([-.999,1e-5,.0001],[.999,2.,.5]),
                        loss="soft_l1",max_nfev=80,x_scale="jac")
          for start in [[-.7,1.2,.2],[-.3,.5,.4]]]
    ok=[a for a in fits if a.success]
    if not ok:
        raise ArithmeticError("SSVI did not converge")
    a=min(ok,key=lambda a:a.cost)
    rho,beta,gamma=a.x
    cert=ssvi_static_arbitrage_certificate(values,rho,beta/(1+abs(rho)),gamma)
    if not cert["certified_static_arbitrage_free"]:
        raise ArithmeticError("SSVI sufficient certificate failed")
    return base,prices(a.x)


def score(panel,values,mask):
    r=(values-panel.mid)[mask]
    norm=(r/panel.scale[mask])
    model_iv=implied(values[mask]/panel.df[mask],panel.k[mask],panel.t[mask],panel.call[mask])
    ivr=100*(model_iv-panel.market_iv[mask])
    valid=np.isfinite(ivr)
    return {"n":len(r),"sq_price":float(r@r),"abs_price":float(np.abs(r).sum()),
            "sq_spread":float(norm@norm),"hit":int(np.sum((values[mask]>=panel.bid[mask])&
                                                        (values[mask]<=panel.ask[mask]))),
            "iv_n":int(valid.sum()),"sq_iv":float(ivr[valid]@ivr[valid])}


def reference_check(panel,values,p):
    # Independent adaptive production Lewis integrator, representative strikes.
    v,k,theta,xi,rho=p
    params=HestonParameters(1.,v,k,theta,xi,rho,0.,0.)
    diff=[]
    for i,t in enumerate(panel.ts):
        indices=np.flatnonzero(panel.idx==i)
        inds=indices[[0,len(indices)//2,-1]]
        ref=heston_prices_fourier_batch(np.exp(panel.k[inds]),float(t),params,
                                       ["call" if panel.call[j] else "put" for j in inds],
                                       epsabs=1e-10,epsrel=1e-10)["prices"]*panel.df[inds]
        diff.extend(np.abs(ref-values[inds])/panel.scale[inds])
    return max(diff)


def valid_prices(panel,values):
    upper=panel.df*np.where(panel.call,1.,np.exp(panel.k))
    return np.isfinite(values).all() and np.all(values>=-1e-6) and np.all(values<=upper+1e-6)


def summarize(records,info,failures,elapsed):
    groups=defaultdict(list)
    for row in records:
        groups[(row["split"],row["model"],row["partition"])].append(row)
    result=[]
    for (split,model,part),rr in sorted(groups.items()):
        n=sum(r["n"] for r in rr); ivn=sum(r["iv_n"] for r in rr)
        result.append({"split":split,"model":model,"partition":part,"days":len(rr),"quotes":n,
                       "price_rmse":math.sqrt(sum(r["sq_price"] for r in rr)/n),
                       "spread_rmse":math.sqrt(sum(r["sq_spread"] for r in rr)/n),
                       "iv_rmse_vol_points":math.sqrt(sum(r["sq_iv"] for r in rr)/ivn) if ivn else None,
                       "iv_valid":ivn,"bidask_hit":sum(r["hit"] for r in rr)/n,
                       "mean_daily_rmse":float(np.mean([math.sqrt(r["sq_price"]/r["n"]) for r in rr]))})
    diagnostics=[]
    for split in ("development","validation","test"):
        for model in ("heston_free","heston_feller"):
            rr=[r for r in info if r["split"]==split and r["model"]==model]
            if rr:
                fs=np.array([r["feller"] for r in rr])
                diagnostics.append({"split":split,"model":model,"days":len(rr),
                                    "feller_below_one":int(np.sum(fs<1-1e-10)),
                                    "feller_below_two_thirds":int(np.sum(fs<2/3)),
                                    "feller_quantiles":np.quantile(fs,[.1,.5,.9]).tolist(),
                                    "jac_condition_median":float(np.median([r["jac_condition"] for r in rr])),
                                    "active_bounds":sum(r["bound_active"] for r in rr),
                                    "max_refinement_spread_units":max(r["refinement"] for r in rr),
                                    "adaptive_checks":sum("adaptive_check" in r for r in rr),
                                    "max_adaptive_spread_units":max((r["adaptive_check"] for r in rr if "adaptive_check" in r),default=None)})
    return {"scores":result,"diagnostics":diagnostics,"failures":dict(Counter(f["model"] for f in failures)),
            "elapsed_seconds":elapsed,"limitations":["Conditional on observed same-day parity forwards, not a trading forecast.",
            "EOD timestamps absent; no synchrony claim. Treasury par yields used as zero-rate proxies.",
            "Finite-grid Fourier refinement/adaptive checks are sensitivity tests, not certified bounds.",
            "No inference of parameter confidence from local SVD; no raw or daily model outputs are public."]}


def run(panels,out,max_days=None):
    start=time.perf_counter()
    days=json.loads(panels.read_text())
    if max_days is not None:
        days=days[:max_days]
    records=[]; info=[]; failures=[]; prev={}; seen_splits=set()
    out.mkdir(parents=True,exist_ok=True)
    def add(day,panel,name,values,parts=None):
        if not valid_prices(panel,values):
            raise ArithmeticError("model prices violate bounds")
        for part,mask in (parts or panel.masks()).items():
            if mask.any():
                records.append({"date":day["date"],"split":day["split"],"model":name,
                                "partition":part,**score(panel,values,mask)})
    for i,day in enumerate(days):
        panel=Panel(day,24); refined=Panel(day,48)
        audit_ref=day["split"] not in seen_splits
        for name,constrained in (("heston_free",False),("heston_feller",True)):
            if name in prev:
                try:
                    # Prior frozen parameters; current reference forwards allowed.
                    v=refined.prices(prev[name])
                    add(day,panel,name+"_previous",v,{"conditional_next_surface":~panel.train})
                except (ValueError,ArithmeticError,FloatingPointError) as e:
                    failures.append({"date":day["date"],"model":name+"_previous","error":str(e)})
            try:
                p,detail=fit_heston(panel,constrained,prev.get(name))
                coarse=panel.prices(p); vals=refined.prices(p)
                diff=float(np.max(np.abs(vals-coarse)/panel.scale))
                if diff>.02:
                    p,detail=fit_heston(refined,constrained,p)
                    vals=refined.prices(p)
                    finer=Panel(day,72)
                    diff=float(np.max(np.abs(finer.prices(p)-vals)/panel.scale))
                    vals=finer.prices(p)
                if diff>.02:
                    raise ArithmeticError("Fourier refinement tolerance exceeded")
                detail["refinement"]=diff
                if audit_ref:
                    detail["adaptive_check"]=float(reference_check(panel,vals,p))
                    if detail["adaptive_check"]>.02:
                        raise ArithmeticError("adaptive pricing discrepancy")
                add(day,panel,name,vals)
                info.append({"date":day["date"],"split":day["split"],"model":name,**detail})
                prev[name]=p
            except (ValueError,ArithmeticError,FloatingPointError) as e:
                failures.append({"date":day["date"],"model":name,"error":str(e)})
                prev.pop(name,None)
        try:
            bs,ssvi=fit_surfaces(panel)
            add(day,panel,"black_term",bs);add(day,panel,"ssvi",ssvi)
        except (ArithmeticError,ValueError,FloatingPointError) as e:
            failures.append({"date":day["date"],"model":"surface_baselines","error":str(e)})
        seen_splits.add(day["split"])
        if (i+1)%10==0 or i==0 or i+1==len(days):
            print("Calibrated days",i+1,"/",len(days),"failures",len(failures),
                  "elapsed",round(time.perf_counter()-start,1),flush=True)
        # Atomic local-only progress checkpoints.
        tmp=out/"daily_PRIVATE.tmp"
        tmp.write_text(json.dumps({"scores":records,"fits":info,"failures":failures},allow_nan=False))
        tmp.replace(out/"daily_PRIVATE.json")
    summary=summarize(records,info,failures,time.perf_counter()-start)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps(summary),flush=True)
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--panels",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--max-days",type=int)
    a=p.parse_args()
    run(a.panels,a.out,a.max_days)


if __name__=="__main__":
    main()
