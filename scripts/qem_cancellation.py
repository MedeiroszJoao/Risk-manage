"""Check the fractional weak error case in docs/asymptotics/REVIEW.md."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np

from riskmanage.heston_study import contract


def cancellation(n, degree):
    from advanced_weak import operator

    p, _, T = contract("breach")
    p = replace(p, long_run_variance=1 / 24)
    k, xi = p.mean_reversion, p.vol_of_variance
    if 4 * k * p.long_run_variance != xi**2:
        raise ValueError("Expected the delta=1 case.")
    h = T / n
    d = np.exp(-k * h)
    c = xi**2 * (-np.expm1(-k * h)) / (4 * k)
    matrix, v, _, _ = operator(p, h, degree, 1.6)
    layer = d * v < c
    weights = np.zeros_like(v)
    weights[-1] = 1
    visits = 0.0
    for _ in range(n):
        visits += weights[layer].sum()
        weights = matrix.T @ weights
    cT = xi**2 * (-np.expm1(-k * T)) / (4 * k)
    exact = np.exp(-10 * p.variance0 * np.exp(-k * T) / (1 + 20 * cT)) / np.sqrt(1 + 20 * cT)
    bias = weights @ np.exp(-10 * v) - exact
    return dict(
        n=n,
        degree=degree,
        h=h,
        bias=bias,
        scaled=bias / h**2.5,
        visits=visits,
        scaled_visits=visits * np.sqrt(h),
        mass_error=weights.sum() - 1,
    )


def run():
    path = Path("reports/asymptotics/cancellation.csv")
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w") as f:
        for n in (16, 32, 64, 128, 256, 512):
            for degree in (12, 16):
                result = cancellation(n, degree)
                if n == 16 and degree == 12:
                    writer = csv.DictWriter(f, fieldnames=result, lineterminator="\n")
                    writer.writeheader()
                writer.writerow(result)


if __name__ == "__main__":
    run()
