"""Independent cell-integrated approximation to the QE microscopic invariant ratio.
Not a certified enclosure. Overflow is placed into the last cell.
"""
import numpy as np
from scipy.special import ndtr
from scipy.linalg import solve
from scipy.integrate import quad


def kernel_ratio(radius: int, cells_per_unit: int) -> tuple[float, float, float]:
    edges = np.linspace(0, radius, radius*cells_per_unit+1)
    r = np.r_[0., (edges[:-1]+edges[1:])/2]
    # Separate atom at zero; integrate each continuous destination cell exactly.
    p = np.zeros((len(r), len(r)))
    inside = r < 1
    y = 1 + r[inside]**2
    w = 2/(1+4/y-2/y**2)
    survival = np.exp(-w[:,None]*edges[None,:]**2/y[:,None])
    p[inside,0] = 1-w
    p[inside,1:] = w[:,None]*(survival[:,:-1]-survival[:,1:])
    rr = r[~inside,None]
    # use survival in upper tail to avoid CDF cancellation
    s = ndtr(rr-edges[None,:]) + ndtr(-rr-edges[None,:])
    p[~inside,1:] = s[:,:-1]-s[:,1:]
    p[:,-1] += 1-p.sum(axis=1)
    # invariant occupation normalized by pi({0})=1
    pi = np.r_[1., solve(np.eye(len(r)-1)-p[1:,1:].T,p[0,1:])]
    g = np.zeros_like(r)
    g[inside] = 8-y**3/2-6/y
    drift = 2*(np.exp(-r*r/2)/np.sqrt(2*np.pi)-r*ndtr(-r))
    drift[inside] = np.sqrt(np.pi*w*y/4)-r[inside]
    return float(pi@g/(pi@drift)), float(pi@g), float(pi@drift)


def prediction(ratio: float, k=1.5, xi=.5, v0=.04, T=.5, lam=10.) -> float:
    sig=xi/2
    def c(s): return sig**2*(-np.expm1(-k*s))/k
    def integrand(t):
        s=T-t
        a=(1+2*c(s)*lam)**(-.5)
        b=lam*np.exp(-k*s)/(1+2*c(s)*lam)
        density=np.exp(-np.exp(-k*t)*v0/(2*c(t)))/np.sqrt(2*np.pi*c(t))
        return a*b**3*sig**2*density
    # Integrate with t=z^2, including the integrable singularity for v0=0.
    val=quad(lambda z: 2*z*integrand(z*z),0,np.sqrt(T),epsabs=1e-11,epsrel=1e-11)[0]
    return sig**5/6*ratio*val


if __name__=='__main__':
    print('radius,cells_per_unit,ratio,pi_G,pi_D,predicted_C')
    for radius in (6,10,16):
        for resolution in ((16,32,64) if radius == 6 else (16,32,64,128,256)):
            ratio,g,d=kernel_ratio(radius,resolution)
            print(f'{radius},{resolution},{ratio:.12g},{g:.12g},{d:.12g},{prediction(ratio):.12g}')
