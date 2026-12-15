import numpy as np
import pytest
from scipy.stats import ncx2

from riskmanage.empirical_physical import cir_scale, expected_integral, loglik, fit_p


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
