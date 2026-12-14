"""Paper I. Disjoint nets by budget and purpose."""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
import resource
import numpy as np
import pandas as pd
from riskmanage.heston_study import _beta, _pair, contract, evaluate, bridge, _sobol_normals

CASES = ["safe", "breach"]
METHODS = ["MC", "AV", "Sobol", "BB", "Interleave", "Cond", "CondBB"]
PILOT = 926123


def slope(x, y):
    return float(np.clip(_beta(y, x), -4.0, 4.0))


def dim(m):
    return 8 if m.startswith("Cond") else 16


def payoff(m, c, z):
    p, k, T = contract(CASES[c])
    zv, zs = z[:, :8], z[:, 8:]
    if m == "Interleave":
        zv, zs = z[:, ::2], z[:, 1::2]
    if m in ("BB", "CondBB", "Interleave"):
        zv = bridge(zv, T)
        if dim(m) == 16:
            zs = bridge(zs, T)
    y, x = evaluate(p, k, T, zv, None if dim(m) == 8 else zs)
    x -= p.spot * np.exp(-p.dividend_yield * T)
    return y, x


def draw(m, c, p, seed, role, r):
    start = perf_counter()
    rng = np.random.default_rng([seed, 71, METHODS.index(m), c, p, role, r])
    if m in ("MC", "AV"):
        z = rng.standard_normal((2 ** (p - (m == "AV")), 16))
        if m == "AV":
            z = np.concatenate([z, -z])
    else:
        z = _sobol_normals(dim(m), p, rng)
    prep = perf_counter() - start
    y, x = payoff(m, c, z)
    if m == "AV":
        y, x = _pair(y), _pair(x)
    a, b = y.mean(), x.mean()
    elapsed = perf_counter() - start
    beta = slope(x, y) if role == 0 and r == 0 else 0
    return (
        a,
        b,
        beta,
        prep,
        elapsed,
        perf_counter() - start - elapsed,
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )


def nets(out, seed, pilot=False):
    records = []
    jobs = [
        (m, c, p)
        for m in METHODS
        for c in range(2)
        for p in ([8, 12] if pilot else [8, 10, 12, 14, 16, 18])
    ]
    np.random.default_rng([seed, 72]).shuffle(jobs)
    tasks = [
        (m, c, p, seed, role, r)
        for m, c, p in jobs
        for role, n in [(0, 12), (1, 24)]
        for r in range(6 if pilot else n)
    ]
    with ProcessPoolExecutor(3) as pool:
        for args, row in zip(tasks, pool.map(worker, tasks), strict=True):
            m, c, p, _, role, r = args
            records.append((m, CASES[c], p, role, r, *row))
    df = pd.DataFrame(records, columns="method case p role rep y x beta prep cost fit rss".split())
    df.to_csv(out / ("pilot.csv.gz" if pilot else "nets.csv.gz"), index=False)


def worker(args):
    return draw(*args)


def sensitivity(out, seed):
    rows = []
    for c in range(2):
        for m in METHODS[2:]:
            d = dim(m)
            for block in range(8):
                rng = np.random.default_rng([seed, 73, c, METHODS.index(m), block])
                a, b = rng.standard_normal((2, 4096, d))
                f = payoff(m, c, a)[0]

                def closed(cols):
                    z = b.copy()
                    z[:, cols] = a[:, cols]
                    return 1 - np.mean((f - payoff(m, c, z)[0]) ** 2) / (2 * f.var(ddof=1))

                # Covariance against singleton hybrids, centered using independent b.
                fb = payoff(m, c, b)[0]
                one = 0.0
                for i in range(d):
                    z = b.copy()
                    z[:, i] = a[:, i]
                    one += np.mean((f - f.mean()) * (payoff(m, c, z)[0] - fb)) / f.var(ddof=1)
                order = sum(1 - closed(np.delete(np.arange(d), i)) for i in range(d))
                for k in range(1, d + 1):
                    rows.append((CASES[c], m, block, d, k, closed(slice(k)), one, order))
    pd.DataFrame(rows, columns="case method block d k prefix singleton mean_order".split()).to_csv(
        out / "anova.csv.gz", index=False
    )


def cover_job(args):
    c, p, seed, r = args
    return draw("BB", c, p, seed, 2, r)[0]


def coverage(out, seed):
    tasks = [(c, p, seed, r) for c in range(2) for p in (8, 10) for r in range(80 * 24)]
    with ProcessPoolExecutor(3) as pool:
        raw = list(pool.map(cover_job, tasks, chunksize=8))
    pd.DataFrame(
        [(CASES[c], p, r, y) for (c, p, _, r), y in zip(tasks, raw, strict=True)],
        columns=["case", "p", "rep", "y"],
    ).to_csv(out / "outer.csv.gz", index=False)


def run(out, seed):
    nets(out, seed)
    coverage(out, seed)
    sensitivity(out, seed)


if __name__ == "__main__":
    nets(Path("reports/advanced/sampling"), PILOT, True)
