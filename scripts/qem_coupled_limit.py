"""Nested two-level diagnostic. Integrate the independent stock Brownian motion exactly."""

import csv
from pathlib import Path

import numpy as np
from riskmanage.heston import _qe_step
from riskmanage.heston_study import contract


def sample(n, paths=4096, seed=441216):
    p, _, T = contract("safe")
    rng = np.random.default_rng([seed, n])
    h = T / n
    vc = np.full(paths, p.variance0)
    vf = vc.copy()
    shift = np.zeros(paths)
    orth = np.zeros(paths)
    for _ in range(n):
        a, b = rng.normal(size=(2, paths))
        vc, mc, rc = _qe_step(vc, (a + b) / np.sqrt(2), p, h, 1.5)
        vf, ma, ra = _qe_step(vf, a, p, h / 2, 1.5)
        vf, mb, rb = _qe_step(vf, b, p, h / 2, 1.5)
        shift += mc - ma - mb - (rc - ra - rb) / 2
        orth += (np.sqrt(rc / 2) - np.sqrt(ra)) ** 2 + (np.sqrt(rc / 2) - np.sqrt(rb)) ** 2
    obs = (shift**2 + orth) / h
    limit = (1 - p.correlation**2) * p.vol_of_variance**2 * T / 32
    return dict(
        n=n,
        paths=paths,
        seed=seed,
        target=limit,
        normalized=obs.mean(),
        se=obs.std(ddof=1) / np.sqrt(paths),
        orthogonal=orth.mean() / h,
        variance_rms_over_h=np.sqrt(np.mean((vc - vf) ** 2)) / h,
    )


if __name__ == "__main__":
    with Path("reports/asymptotics/coupled.csv").open("w") as f:
        for n in (8, 16, 32, 64, 128, 256, 512):
            data = sample(n)
            if n == 8:
                writer = csv.DictWriter(f, fieldnames=data, lineterminator="\n")
                writer.writeheader()
            writer.writerow(data)
