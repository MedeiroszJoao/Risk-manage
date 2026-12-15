"""Independent global coefficient check via matrix exponentials and time quadrature."""

import runpy
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad_vec
from scipy.linalg import expm

from riskmanage.heston_study import contract

coefficient = runpy.run_path(str(Path(__file__).parents[1] / "scripts/qem_expansion.py"))[
    "coefficient"
]


@pytest.mark.parametrize("case", ["safe", "breach"])
@pytest.mark.parametrize(("q", "t"), [(3j, 0), (0.5 + 3j, -2 + 1j)])
def test_coefficient_direct_integral(case, q, t):
    p, _, T = contract(case)
    k, a, x, r = p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation
    d, b, v = x * x / 2, p.risk_free_rate - p.dividend_yield, p.variance0
    matrix = np.array([[r * x * q - k, (q * q - q) / 2], [-d, 0]])
    # The radial Riccati estimate bounds the continuous log of the denominator.
    assert matrix[0, 0].real < 0
    assert d * (abs(t) * T + abs(matrix[0, 1]) * T * T / 2) < 1

    def raw(q, t, value):
        eta = t + r * q / x
        j = q * (k * r / x - 0.5) + (1 - r * r) * q * q / 2
        mu = k * (a - value)
        return (
            j * (-k * mu + 2 * d * mu * eta + 2 * d * d * value * eta * eta - d * j * value) / 12
            + x**6 * (1 - 4 * k * a / x**2) * eta**3 / 48
        )

    total = expm(T * matrix) @ [t, 1]
    phi = np.exp(q * b * T + v * total[0] / total[1]) * total[1] ** (-k * a / d)

    def integrand(s):
        suffix = expm((T - s) * matrix) @ [t, 1]
        prefix = expm(s * matrix)
        den = total[1] / suffix[1]
        weighted_v = v * np.linalg.det(prefix) / den**2 - k * a * prefix[1, 0] / (d * den)
        return phi * (raw(q, suffix[0] / suffix[1], weighted_v) - q * raw(1, 0, weighted_v))

    expected, error = quad_vec(integrand, 0, T, epsabs=1e-13, epsrel=1e-12)
    assert error < 1e-11
    assert coefficient(p, T, q, t)[0] == pytest.approx(expected, rel=1e-10, abs=1e-13)
