"""Independent algebra checks via operator products on polynomial times exponential."""

from fractions import Fraction as F
from itertools import product
from math import factorial
from pathlib import Path
import runpy

import pytest

from riskmanage.heston_study import contract


symbol = runpy.run_path(str(Path(__file__).parents[1] / "scripts/qem_expansion.py"))["symbol"]


def raw(p, q, t, v):
    k, theta, xi, rho = map(
        lambda a: F(str(a)),
        (p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation),
    )
    d, c = xi**2 / 2, rho / xi
    z = t + c * q
    j = (k * c - F(1, 2)) * q + (1 - rho**2) * q**2 / 2

    def evaluate(word):
        # Coefficients of the polynomial after factoring exp(z v).
        a = [F(1)]
        for letter in reversed(word):
            if letter == "W":
                a = [F(0)] + [j * x for x in a]
                continue
            b = [F(0)] * (len(a) + 1)
            for i, x in enumerate(a):
                if i:
                    b[i - 1] += x * (i * k * theta + i * (i - 1) * d)
                b[i] += x * (k * theta * z - k * i + 2 * d * i * z)
                b[i + 1] += x * (-k * z + d * z**2)
            a = b
        return sum(x * v**i for i, x in enumerate(a))

    strang = sum(
        evaluate("W" * lft + "A" * mid + "W" * rgt)
        / (factorial(lft) * factorial(mid) * factorial(rgt) * 2 ** (lft + rgt))
        for lft, mid, rgt in product(range(4), repeat=3)
        if lft + mid + rgt == 3
    )
    exact = sum(evaluate(word) for word in product("AW", repeat=3)) / 6
    mu = k * (theta - v)
    assert strang - exact == j * (-k * mu + 2 * d * mu * z + 2 * d**2 * v * z**2 - d * v * j) / 12
    return strang - exact + xi**6 * (1 - 4 * k * theta / xi**2) * z**3 / 48


@pytest.mark.parametrize("case", ["safe", "breach"])
def test_independent_word_product(case):
    p, _, _ = contract(case)
    for q, t, v in product([F(0), F(1, 2), F(1)], [F(-3), F(0)], [F(1, 25), F(1, 3)]):
        expected = raw(p, q, t, v) - q * raw(p, F(1), F(0), v)
        assert symbol(p, float(q), float(t), float(v)) == pytest.approx(
            float(expected), abs=2e-13, rel=2e-13
        )


def test_exact_cumulant_reduction():
    # Rational parameterization enforces equal variance without a numerical square root.
    for m, a, s in [(8, F(3, 4), F(1)), (7, F(1), F(1)), (7, F(21, 20), F(1))]:
        delta = (a**2 - 2 * m * (a - s)) / s**2
        assert delta > 0 and m > delta * s and m > a
        assert 24 * m * (a**2 - s**2) - 16 * (a**3 - delta * s**3) == (
            -4 * a**3 + 12 * a**2 * s - 12 * delta * a * s**2 + 4 * delta * s**3
        )
