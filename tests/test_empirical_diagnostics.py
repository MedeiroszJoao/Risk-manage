"""Independent small LP and paired-resampling tests."""
import numpy as np
from riskmanage.empirical_diagnostics import spread_feasible, block_interval


def test_feasible_and_infeasible_intervals():
    # Three strikes, converted all to calls for a pure vertical/butterfly test.
    expiry={"discount":1.,"forward":100.,
            "quotes":[{"strike":90.,"kind":"call","bid":12.,"ask":13.},
                      {"strike":100.,"kind":"call","bid":5.,"ask":6.},
                      {"strike":110.,"kind":"call","bid":1.,"ask":2.}]}
    assert spread_feasible(expiry)
    expiry["quotes"][1]["bid"]=14.
    expiry["quotes"][1]["ask"]=15.
    assert not spread_feasible(expiry)


def test_block_interval_constant():
    np.testing.assert_allclose(block_interval([2.]*26,5),[2.,2.])
