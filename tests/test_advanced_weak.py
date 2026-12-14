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


@pytest.mark.parametrize("case", ["safe", "breach"])
@pytest.mark.parametrize("initial", [0.0, 0.04])
def test_two_step_laplace_adaptive(case, initial):
    """Independent first-shock integration followed by analytic conditional transform."""
    import math
    from dataclasses import replace
    from scipy.integrate import quad

    p, _, T = contract(case)
    p = replace(p, variance0=initial)
    k, theta, xi = p.mean_reversion, p.long_run_variance, p.vol_of_variance
    d = math.exp(-k * T / 2)

    def transition(v):
        m = theta + (v - theta) * d
        psi = xi**2 * (1 - d) * (v * d + theta * (1 - d) / 2) / (k * m * m)
        if psi <= 1.5:
            t = 2 / psi
            b2 = t - 1 + math.sqrt(t * (t - 1))
            return True, m / (1 + b2), b2
        atom = (psi - 1) / (psi + 1)
        return False, (1 - atom) / m, atom

    def second(v):
        quadratic, a, b = transition(v)
        if quadratic:
            return math.exp(-10 * a * b / (1 + 20 * a)) / math.sqrt(1 + 20 * a)
        return b + (1 - b) * a / (a + 10)

    low, a, b = transition(initial)
    if low:
        expected = quad(
            lambda z: (
                second(a * (math.sqrt(b) + z) ** 2) * math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
            ),
            -12,
            12,
            epsabs=1e-13,
            epsrel=1e-13,
            limit=300,
        )[0]
    else:
        expected = (
            b * second(0)
            + (1 - b)
            * quad(
                lambda x: second(x / a) * math.exp(-x), 0, 60, epsabs=1e-13, epsrel=1e-13, limit=300
            )[0]
        )
    P, v, _, _ = op["operator"](p, T / 2, 18, 1.6)
    actual = (P @ (P @ np.exp(-10 * v)))[-1]
    assert abs(actual - expected) < 2e-11
