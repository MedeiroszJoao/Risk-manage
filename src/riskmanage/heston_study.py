"""Replication kernels for the European-call study. Times are in seconds."""

import math
import resource
from time import perf_counter as clock

import numpy as np
from scipy.special import ndtr
from scipy.stats import t

from .heston import HestonParameters, _qe_step
from .qmc import _brownian_bridge_increments as bridge, _sobol_normals

# v0, kappa, theta, xi, rho, K, T
CASES = {
    "safe": (0.04, 2.0, 0.05, 0.25, -0.65, 100, 0.5),
    "breach": (0.04, 1.5, 0.04, 0.5, -0.7, 100, 0.5),
    "boundary": (0.04, 2.0, 0.04, 0.4, 0.001, 110, 1.0),
    "positive": (0.04, 3.0, 0.06, 0.55, 0.5, 90, 2.0),
    "stress": (0.003, 0.65, 0.05, 0.95, -0.8, 100, 1.5),
    "short": (0.04, 4.0, 0.04, 0.32, -0.3, 105, 0.125),
}


def contract(case):
    v, k, theta, xi, rho, strike, maturity = CASES[case]
    return HestonParameters(100.0, v, k, theta, xi, rho, 0.03, 0.01), strike, maturity


def interval(values, family=1):
    y = np.asarray(values)
    sd = y.std(ddof=1)
    se = sd / math.sqrt(len(y))
    return y.mean(), sd, se, t.ppf(1 - 0.025 / family, len(y) - 1) * se


def evaluate(p, strike, maturity, zv, zs=None, *, euler=False):
    """Integrate the orthogonal stock shock analytically when zs is absent."""
    n, steps = zv.shape
    dt = maturity / steps
    v = np.full(n, p.variance0, dtype=float)
    logf = np.full(n, math.log(p.spot) + (p.risk_free_rate - p.dividend_yield) * maturity)
    total = np.zeros(n)
    for j, z in enumerate(zv.T):
        if euler:
            pos = np.maximum(v, 0.0)
            noise = np.sqrt(pos * dt)
            logf += (
                noise * (p.correlation * z + math.sqrt(1 - p.correlation**2) * zs[:, j])
                - 0.5 * pos * dt
            )
            v += p.mean_reversion * (p.long_run_variance - pos) * dt + p.vol_of_variance * noise * z
        else:
            v, shift, residual = _qe_step(v, z, p, dt, 1.5)
            logf += shift
            if zs is None:
                total += residual
            else:
                logf += np.sqrt(residual) * zs[:, j] - 0.5 * residual
    start = clock()
    f = np.exp(logf)
    df = math.exp(-p.risk_free_rate * maturity)
    payoff = np.maximum(f - strike, 0.0)
    if zs is None:
        live = total > 0
        s = np.sqrt(total[live])
        d = (logf[live] - math.log(strike)) / s + 0.5 * s
        payoff[live] = f[live] * ndtr(d) - strike * ndtr(d - s)
    result = df * payoff, df * f
    if not all(np.isfinite(x).all() for x in result):
        raise ArithmeticError("nonfinite payoff")
    return (*result, clock() - start) if zs is not None and not euler else result


def _beta(y, x):
    var = x.var()
    return float(np.mean((y - y.mean()) * (x - x.mean())) / var) if var > 0 else 0.0


def _pair(x):
    a, b = np.split(x, 2)
    return 0.5 * (a + b)


def temporal(root, case, rep, n, grids):
    """One independent scramble pair (pilot, valuation); grids coupled within each."""
    start = clock()
    p, k, T = contract(case)
    target = p.spot * math.exp(-p.dividend_yield * T)
    fine = max(grids)
    if n < 32 or n & (n - 1) or any(fine % g for g in grids):
        raise ValueError("require dyadic n >= 32 and nested grids")
    key = [root, 1, list(CASES).index(case), rep]

    # Pilot uses a quarter of the valuation budget, including reflections.
    def generate(role, size):
        z = _sobol_normals(fine, size.bit_length() - 2, np.random.default_rng(key + [role]))
        return bridge(z, T)

    def sample(z, g):
        factor = fine // g
        coarse = z.reshape(len(z), g, factor).sum(2) / math.sqrt(factor)
        y, x = evaluate(p, k, T, np.concatenate((coarse, -coarse)))
        return _pair(y), _pair(x)

    pilot = generate(0, n // 4)
    betas = [_beta(*sample(pilot, g)) for g in grids]
    middle = clock()
    z = generate(1, n)
    rows = []
    for g, b in zip(grids, betas, strict=True):
        y, x = sample(z, g)
        error = x.mean() - target
        rows.append(
            dict(
                case=case,
                rep=rep,
                steps=g,
                n=n,
                raw=y.mean(),
                stock_error=error,
                beta=b,
                price=y.mean() - b * error,
            )
        )
    elapsed = clock() - start
    for row in rows:
        row.update(joint_s=elapsed, joint_pilot_s=middle - start)
    return rows


def benchmark(root, case, rep, n, g, method):
    """One independent estimate, paired raw/CV. Time the incremental pilot explicitly."""
    start = clock()
    p, k, T = contract(case)
    target = p.spot * math.exp(-p.dividend_yield * T)
    key = [
        root,
        2,
        list(CASES).index(case),
        rep,
        n,
        g,
        ["MC", "AV", "Sobol", "BB", "FTE"].index(method),
    ]

    def sample(role, size):
        rng = np.random.default_rng(key + [role])
        if method in ("Sobol", "BB"):
            z = _sobol_normals(2 * g, size.bit_length() - 1, rng)
            zv, zs = np.split(z, 2, axis=1)
            if method == "BB":
                zv, zs = bridge(zv, T), bridge(zs, T)
        else:
            z = rng.standard_normal((size // 2 if method == "AV" else size, 2 * g))
            if method == "AV":
                z = np.concatenate((z, -z))
            zv, zs = np.split(z, 2, axis=1)
        ready = clock()
        if method == "FTE":
            y, x = evaluate(p, k, T, zv, zs, euler=True)
            pay = None
        else:
            y, x, pay = evaluate(p, k, T, zv, zs)
        if method == "AV":
            y, x = _pair(y), _pair(x)
        return y, x, ready, pay

    prep = clock()
    y, x, ready, pay = sample(1, n)
    raw, error = y.mean(), x.mean() - target
    end = clock()
    pilot = n // 4
    b = _beta(*sample(0, pilot)[:2])
    adjusted = raw - b * error
    finish = clock()
    return dict(
        case=case,
        rep=rep,
        n=n,
        steps=g,
        method=method,
        raw=raw,
        stock_error=error,
        price=adjusted,
        beta=b,
        prep_s=prep - start,
        sequence_s=ready - prep,
        simulation_s=end - ready - (pay or 0),
        payoff_s=pay,
        pilot_s=finish - end,
        total_s=finish - start,
        worker_peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
