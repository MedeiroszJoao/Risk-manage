from types import SimpleNamespace

import numpy as np

from riskmanage.empirical_calibration import black
from riskmanage.empirical_forecast_benchmark import sticky_smile


def test_sticky_constant_volatility():
    prior=SimpleNamespace(ts=np.array([.25,.5]),idx=np.array([0,0,1,1]),
                          train=np.ones(4,bool),market_iv=np.full(4,.2),
                          k=np.array([-.1,.1,-.1,.1]))
    target=SimpleNamespace(t=np.array([.2,.4,.7]),k=np.array([-.3,0.,.3]),
                           df=np.full(3,100.),call=np.array([False,True,True]))
    ref=100*black(.04*target.t,target.k,target.call)
    np.testing.assert_allclose(sticky_smile(prior,target),ref,atol=1e-10)
