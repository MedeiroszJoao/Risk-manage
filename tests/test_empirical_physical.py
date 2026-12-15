import numpy as np
import pytest
from scipy.stats import ncx2

from riskmanage.empirical_physical import cir_scale, expected_integral, loglik, fit_p, oracle_information, deltas
from riskmanage.empirical_calibration import Panel, encode


def test_cir_transition_likelihood():
    v=np.array([.04,.05,.035])
    h=np.array([1/365,3/365])
    k,a,xi=2.,.08,.4
    c=cir_scale(k,xi,h)
    expected=ncx2.logpdf(v[1:]/c,4*a/xi**2,np.exp(-k*h)*v[:-1]/c)-np.log(c)
    assert loglik(k,a,xi,v,h)==pytest.approx(expected.sum())


def test_integrated_variance():
    assert expected_integral(.04,2.,.08,.5)==pytest.approx(.02)
    assert expected_integral(.08,2.,.08,.5)>.02
    assert expected_integral(.01,2.,.08,.5)<.02


def test_proxy_fit_improves_likelihood():
    v=np.array([.04,.05,.035,.06,.045,.037])
    h=np.full(5,1/365)
    k=fit_p(.08,.4,v,h)
    assert .05<=k<=30
    assert loglik(k,.08,.4,v,h)>=loglik(2.,.08,.4,v,h)-1e-9

def test_oracle_information_equal_drifts():
    q={"common_q":{"xi":.4,"kappa":2.},
       "p_proxy":{"calendar_years":.5,"shared_intercept":.08,"kappa":2.}}
    x=oracle_information(q,{"state_log_variance":[np.log(.04)]})
    assert x["conditional_continuous_path_fisher_information"]==pytest.approx(.02/.16)
    assert x["conditional_path_kl_p_to_q"]==0
    assert x["equal_prior_minimum_testing_error_lower_bound"]==.5


def test_hedge_deltas_put_call_parity():
    # Same forward/strike/maturity, both call and put. Differentiated parity
    # checks the spot derivative and its common minimum-variance adjustment.
    q=[{"kind":kind,"strike":100.,"k":0.,"bid":5.,"ask":5.2,"mid":5.1,
        "strike_holdout":False} for kind in ("call","put")]
    day={"date":"2022-07-01","split":"development","expiries":[
        {"spot":100.,"forward":100.,"discount":.98,"t":.5,
         "maturity_holdout":False,"quotes":q}]}
    panel=Panel(day,48)
    bs,delta,mv,vega,_,_=deltas(panel,day,encode([.04,1.5,.04,.5,-.7]))
    assert bs[0]-bs[1]==pytest.approx(.98,abs=1e-10)
    assert delta[0]-delta[1]==pytest.approx(.98,abs=1e-8)
    assert mv[0]-mv[1]==pytest.approx(.98,abs=1e-8)
    assert vega[0]==pytest.approx(vega[1])
