"""Dimension >= 4/3: all-quadratic QE, singular third-cumulant remainder.
Diagnostic only: Monte Carlo of the positive occupation reward, not pricing MC.
"""
import argparse
import csv
import math
import sys

import numpy as np
from scipy.integrate import quad
from scipy.special import exp1


def profile(y, delta):
    """Stable 1-a/c and positive residual Delta3/c^3 - 8(1-delta)."""
    e = (delta-1)/(np.hypot(y-1, np.sqrt(delta-1))+y-1)
    return e, 12*(delta-1)*e+4*e**3


def critical_constant(v0, k=1.5, xi=.5, T=.5, lam=10.):
    scale=xi**2/4

    def c(t):
        return scale*(-np.expm1(-k*t))/k

    def weight(t):
        s=T-t
        den=1+2*c(s)*lam
        return den**-1*(lam*np.exp(-k*s)/den)**3

    if v0 == 0:
        return scale**3*weight(0)/4
    def integrand(t):
        return weight(t)*np.exp(-np.exp(-k*t)*v0/(2*c(t)))/(2*c(t))
    return scale**4*quad(integrand,0,T,epsabs=1e-11,epsrel=1e-10)[0]


def central_proxy(n, k=1.5, xi=.5, T=.5, lam=10.):
    """Exact-CIR inverse-moment proxy at delta=2, v0=0; not the QE reward."""
    h=T/n
    scale=xi**2/4
    c=scale*(-np.expm1(-k*h))/k
    t=np.arange(n)*h
    s=T-(np.arange(n)+1)*h
    cs=scale*(-np.expm1(-k*s))/k
    B=lam*np.exp(-k*s)/(1+2*cs*lam)
    den=1+2*scale*(-np.expm1(-k*(s+h)))/k*lam
    B1=lam*np.exp(-k*(s+h))/den
    a=2*scale*(-np.expm1(-k*t[1:]))/k
    z=c*(B1[1:]+1/a)
    inv=np.r_[1/c,np.exp(z)*exp1(z)/a]
    return float(c**4*np.sum(B**3*inv/den)/(h**3*np.log(1/h)**2))


def experiment(delta, v0, n, paths, seed, k=1.5, xi=.5, T=.5, lam=10.):
    if delta < 4/3 or delta > 2 or n < 2 or paths < 2:
        raise ValueError('diagnostic regime requires 4/3 <= delta <= 2')
    h=T/n
    d=np.exp(-k*h)
    scale=xi**2/4
    c=scale*(-np.expm1(-k*h))/k
    v=np.full(paths,v0,dtype=float)
    reward=np.zeros(paths)
    rng=np.random.default_rng(seed)
    nu=delta/2
    for j in range(n):
        y=d*v/c+delta
        e,g=profile(y,delta)
        s=T-(j+1)*h
        cs=scale*(-np.expm1(-k*s))/k
        den=1+2*cs*lam
        B=lam*np.exp(-k*s)/den
        # P_{s+h} f, not P_s f, from the exact one-step transform ratio.
        den1=1+2*scale*(-np.expm1(-k*(s+h)))/k*lam
        cont=den1**(-nu)*np.exp(-lam*np.exp(-k*(s+h))*v/den1)
        reward += (c**3/6)*B**3*cont*g
        x=1-e
        v=c*(np.sqrt(y-x)+np.sqrt(x)*rng.standard_normal(paths))**2
    log=math.log(1/h)
    if delta == 2:
        normalizer=h**3*log**(2 if v0==0 else 1)
        prediction=critical_constant(v0,k,xi,T,lam)
    else:
        normalizer=h**(2+nu)
        prediction=float('nan')
    val=reward/normalizer
    return (delta,v0,n,paths,seed,float(val.mean()),float(val.std(ddof=1)/np.sqrt(paths)),prediction)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--paths',type=int,default=16384)
    parser.add_argument('--max-steps',type=int,default=2048)
    args=parser.parse_args()
    writer=csv.writer(sys.stdout)
    writer.writerow(['delta','v0','steps','paths','seed','normalized_singular_reward','se','critical_limit'])
    for i,(delta,v0) in enumerate([(1.5,.04),(2.,.04),(2.,0.)]):
        for n in [64,256,1024,2048,8192]:
            if n<=args.max_steps:
                writer.writerow(experiment(delta,v0,n,args.paths,91307+10000*i+n))
                sys.stdout.flush()


if __name__=='__main__':
    main()
