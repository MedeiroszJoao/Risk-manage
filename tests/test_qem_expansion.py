"""Independent checks for the signed coefficient and one-step boundary profile."""

from pathlib import Path
import runpy
import numpy as np
import pytest
from scipy.integrate import quad
from riskmanage.heston_study import contract

scripts = Path(__file__).parents[1] / "scripts"
expansion = runpy.run_path(str(scripts / "qem_expansion.py"))
coef = expansion["coefficient"]


@pytest.mark.parametrize("case", ["safe", "breach"])
def test_variance_laplace_exact_scalar_formula(case):
    p, _, T = contract(case)
    k, t, x = p.mean_reversion, p.long_run_variance, p.vol_of_variance

    def D(s):
        return -10 * np.exp(-k * s) / (1 + 5 * x * x * (1 - np.exp(-k * s)) / k)

    exact = np.exp(p.variance0 * D(T)) / (1 + 5 * x * x * (1 - np.exp(-k * T)) / k) ** (
        2 * k * t / x**2
    )
    predicted = x**6 * (1 - 4 * k * t / x**2) / 48 * exact * quad(lambda s: D(s) ** 3, 0, T)[0]
    assert coef(p, T, 0, -10)[0] == pytest.approx(predicted, abs=1e-13)
    assert max(abs(coef(p, T, [0, 1]))) < 1e-14


@pytest.mark.parametrize("case", ["safe", "breach"])
def test_mode_vs_independent_operator(case):
    p, _, T = contract(case)
    row = runpy.run_path(str(scripts / "advanced_weak.py"))["row"](case, 256, 14, 1.6, 0)
    assert row["cos"] / (T / 256) ** 2 == pytest.approx(coef(p, T, 3j)[0].real, rel=0.02)
    with pytest.raises(ValueError):
        coef(p, T, 2)


def test_affine_split():
    p, _, T = contract("safe")
    split = expansion["split_laplace"]
    assert split(p, T, 64) / split(p, T, 128) == pytest.approx(4, rel=0.002)
    with pytest.raises(ValueError):
        split(contract("breach")[0], T, 8)


def test_layer_counterexample():
    mp = pytest.importorskip("mpmath").mp
    check = runpy.run_path(str(scripts / "qem_precision.py"))["check"]
    with mp.workdps(80):
        for state in ("fixed", "0"):
            branch, gap, k3, _, _, err = check(
                mp.mpf(1), mp.mpf("1e-12"), state, mp.mpc(0), mp.mpc(-10)
            )
            assert gap < 1e-35 and err < 1e-10
            if state == "fixed":
                assert branch == "quadratic" and abs(k3) < 1e-35
            else:
                assert branch == "exponential" and float(k3) == pytest.approx(-1.5 / 16**3)
