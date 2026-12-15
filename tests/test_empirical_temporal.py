import math
from copy import deepcopy

import numpy as np
import pytest

from riskmanage.empirical_calibration import Panel, encode, decode
from riskmanage.empirical_temporal import price_jacobian, robust_residual, previous_inputs


def day(d):
    exp=[]
    for j,expiry in enumerate(["2022-08-19","2022-12-16"]):
        from datetime import date
        t=(date.fromisoformat(expiry)-date.fromisoformat(d)).days/365
        f=100*math.exp(.01*t)
        qs=[dict(strike=k,k=math.log(k/f),kind="call" if k>=f else "put",
                 mid=2.,bid=1.8,ask=2.2,strike_holdout=False) for k in [85.,95.,105.,115.]]
        exp.append(dict(expiry=expiry,t=t,discount=math.exp(-.02*t),forward=f,
                        spot=100.,rate_proxy=.02,maturity_holdout=j==1,quotes=qs))
    return dict(date=d,split="development",expiries=exp)


@pytest.mark.parametrize("p",[[.04,1.5,.04,.5,-.7],[.08,.6,.12,.8,-.8],[.01,6.,.05,.06,.3]])
def test_analytic_gradient(p):
    panel=Panel(day("2022-07-01"),48)
    x=encode(p)
    values,j=price_jacobian(panel,x)
    np.testing.assert_allclose(values,panel.prices(p),atol=1e-9,rtol=1e-9)
    for i in range(5):
        h=np.zeros(5);h[i]=1e-5
        ref=(panel.prices(decode(x+h))-panel.prices(decode(x-h)))/(2e-5)
        np.testing.assert_allclose(j[:,i],ref,atol=2e-6,rtol=5e-5)


def test_robust_residual_derivative():
    x=np.array([-10.,-1.,0.,1.,10.])
    r,j=robust_residual(x)
    np.testing.assert_allclose(r*r,2*(np.hypot(1,x)-1))
    ref=(robust_residual(x+1e-5)[0]-robust_residual(x-1e-5)[0])/2e-5
    np.testing.assert_allclose(j,ref,atol=1e-9)


def test_forecast_inputs_no_current_quote_or_spot_leakage():
    prev=day("2022-07-01");cur=day("2022-07-05")
    mutated=deepcopy(cur)
    for e in mutated["expiries"]:
        e.update(spot=9999.,forward=9999.,discount=.1,rate_proxy=.99)
        for q in e["quotes"]:q.update(mid=1000.,bid=999.,ask=1001.,k=5.)
    assert previous_inputs(prev,cur)==previous_inputs(prev,mutated)
    with pytest.raises(ValueError):
        previous_inputs(cur,prev)
