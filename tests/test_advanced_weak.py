import runpy
from pathlib import Path
import numpy as np
import pytest
from riskmanage.heston_study import contract

op = runpy.run_path(str(Path(__file__).parents[1] / "scripts/advanced_weak.py"))


@pytest.mark.parametrize("case", ["safe", "breach"])
def test_discrete_forward_and_cir(case):
    p, _, T = contract(case)
    out = op["propagate"](p, T, 16, np.array([0.0, -1j]), 12, 1.5)
    assert out[0][0] == pytest.approx(1.0, abs=1e-10)
    assert out[0][1] == pytest.approx(np.exp(0.02 * T), abs=1e-10)
    assert abs(out[1]["mean"]) < 1e-10
    assert abs(out[1]["second"]) < 1e-10
