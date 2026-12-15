"""Synthetic checks for the local-only empirical calibration path."""
import math
import numpy as np
from riskmanage.empirical_data import rate_proxy, quote
from riskmanage.empirical_calibration import Panel, black, implied, encode, decode, feller, pava
from riskmanage.heston import HestonParameters, heston_prices_fourier_batch


def fixture():
    exp=[]
    for i,t in enumerate([.1,.3,.7,1.]):
        qs=[]
        for k in [-.2,-.1,-.04,.04,.1,.2]:
            kind="call" if k>=0 else "put"
            qs.append(dict(k=k,strike=100*math.exp(k),kind=kind,mid=2.,bid=1.9,ask=2.1,
                           strike_holdout=k in [-.1,.1]))
        exp.append(dict(t=t,discount=.99,forward=100.,quotes=qs,maturity_holdout=i==2))
    return dict(date="2000-01-03",split="development",expiries=exp)


def test_panel_reference():
    panel=Panel(fixture(),48)
    p=[.04,1.5,.04,.5,-.7]
    values=panel.prices(p)
    params=HestonParameters(1.,*p,0.,0.)
    for i,t in enumerate(panel.ts):
        inds=panel.idx==i
        ref=heston_prices_fourier_batch(np.exp(panel.k[inds]),t,params,
                  ["call" if c else "put" for c in panel.call[inds]])["prices"]*panel.df[inds]
        np.testing.assert_allclose(values[inds],ref,atol=1e-5,rtol=1e-5)
    assert np.all(panel.train | panel.strike_test | panel.maturity_test)
    assert not np.any(panel.train & panel.maturity_test)


def test_black_inverse():
    k=np.array([-.2,-.1,0,.1,.2]);t=np.full(5,.5);call=k>=0
    values=black(.2**2*t,k,call)
    np.testing.assert_allclose(implied(values,k,t,call),.2,atol=1e-8)
    np.testing.assert_allclose(pava([1,3,2,4]),[1,2.5,2.5,4])


def test_parameterization():
    p=[.04,1.5,.04,.5,-.7]
    np.testing.assert_allclose(decode(encode(p)),p)
    assert feller(decode(encode(p,True),True))>=1


def test_quote_and_rate():
    row=dict(strike="100",bid="2",ask="2.2",underlying_close="99",
             bid_size="1",ask_size="2",type="call",contract="test")
    assert quote(row)["mid"]==2.1
    assert quote({**row,"bid":"0"}) is None
    assert abs(rate_proxy([1,2,3,4,5,6,7],.25)-.02)<1e-12
