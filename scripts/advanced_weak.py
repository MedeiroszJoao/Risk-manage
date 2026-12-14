"""Independent Nyström approximation of the ideal QE-M transition."""

import csv
from time import perf_counter
import numpy as np
from scipy.special import roots_legendre
from scipy.sparse import csr_matrix
from riskmanage.heston import heston_characteristic_function
from riskmanage.heston_study import contract


def operator(p, h, degree, radius):
    k, t, x, r = p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation
    d = np.exp(-k * h)
    loss = -np.expm1(-k * h)
    sigma = x * np.sqrt(loss / k) / 2
    # psi = psi(0) (1 - (d*v/m)**2). Split at the switch.
    edges = np.arange(0, radius, 3 * sigma)
    if x * x / (2 * k * t) > 1.5:
        b = np.sqrt(1 - 1.5 * 2 * k * t / x**2)
        edges = np.append(edges, np.sqrt(t * loss * b / (d * (1 - b))))
    edges = np.unique(np.append(edges, radius))
    z, w = roots_legendre(degree)
    dx = np.diff(edges)[:, None] / 2
    y = (edges[:-1, None] + dx * (z + 1)).ravel()
    weights = (dx * w).ravel()
    v = np.r_[0, y * y, p.variance0]
    m = d * v + t * loss
    psi = x * x * loss / k * (v * d + 0.5 * t * loss) / m**2
    low = psi <= 1.5
    a = m * (psi / 2) / (1 + np.sqrt(np.maximum(1 - psi / 2, 0)))
    mu = np.sqrt(np.maximum(0.0, m - a))
    rate = 2 / ((1 + psi) * m)
    A = (1 + k * h / 2) * r / x - r * r * h / 4
    M = np.empty_like(v)
    M[low] = -0.5 * np.log1p(-2 * A * a[low]) + A * mu[low] ** 2 / (1 - 2 * A * a[low])
    M[~low] = np.log1p(2 / (1 + psi[~low]) * A / (rate[~low] - A))
    start = np.searchsorted(y, np.where(low, mu - 10 * np.sqrt(a), 0))
    end = np.searchsorted(y, np.where(low, mu + 10 * np.sqrt(a), np.sqrt(49 / rate)))
    ptr = np.r_[0, np.cumsum(end - start)]
    i = np.repeat(np.arange(len(v)), end - start)
    j = start[i] + np.arange(len(i)) - ptr[i]
    s = np.sqrt(a[i])
    q = np.where(
        low[i],
        (np.exp(-0.5 * ((y[j] - mu[i]) / s) ** 2) + np.exp(-0.5 * ((y[j] + mu[i]) / s) ** 2))
        / (s * np.sqrt(2 * np.pi)),
        2 * y[j] * rate[i] ** 2 * m[i] * np.exp(-rate[i] * y[j] ** 2),
    )
    atom = np.where(low, 0, 1 - rate * m)
    rows = np.r_[i, np.where(~low)[0]]
    cols = np.r_[j + 1, np.zeros(sum(~low), dtype=int)]
    P = csr_matrix((np.r_[q * weights[j], atom[~low]], (rows, cols)), shape=(len(v), len(v)))
    return P, v, M, A


def propagate(p, T, g, u, degree, radius):
    h = T / g
    P, v, M, A = operator(p, h, degree, radius)
    # Endpoint A*v telescopes, leaving only residual variance and row drift.
    iu = 1j * u
    B = 0.25 * h * (1 - p.correlation**2) * (iu**2 - iu)
    left = np.exp(np.outer((p.risk_free_rate - p.dividend_yield) * h - M, iu) + np.outer(v, B))
    right = np.exp(np.outer(v, A * iu + B))
    mid = left * right
    f = right
    for _ in range(g - 1):
        f = mid * (P @ f)
    cf = left[-1] * (P[-1:] @ f)[0]
    density = np.zeros(len(v))
    density[-1] = 1
    PT = P.T
    for _ in range(g):
        density = PT @ density
    k, t, x = p.mean_reversion, p.long_run_variance, p.vol_of_variance
    d = np.exp(-k * T)
    c = x * x * (1 - d) / (2 * k)
    m = p.variance0 * d + t * (1 - d)
    exact = np.exp(-10 * p.variance0 * d / (1 + 10 * c)) * (1 + 10 * c) ** (-2 * k * t / x**2)
    return cf, dict(
        nodes=len(v),
        mass=density.sum() - 1,
        mean=density @ v - m,
        second=density @ (v * v) - m * m - c * (m + p.variance0 * d),
        laplace=density @ np.exp(-10 * v) - exact,
    )


def row(case, g, degree, radius, F):
    p, _, T = contract(case)
    start = perf_counter()
    u = np.array([3.0, -1j])
    if F:
        z, w = roots_legendre(F)
        half = 240 if F == 240 else 160
        freq = half * (1 + z)
        u = np.r_[u, freq - 0.5j]
    cf, info = propagate(p, T, g, u, degree, radius)
    diff = cf - heston_characteristic_function(u, T, p) * np.exp(-1j * u * np.log(p.spot))
    data = dict(
        case=case,
        g=g,
        degree=degree,
        radius=radius,
        F=F,
        **info,
        cos=diff[0].real,
        sin=diff[0].imag,
        forward=diff[1].real,
    )
    if F:
        for K in (90, 100, 110):
            val = (
                -np.exp(-p.risk_free_rate * T)
                * np.sqrt(p.spot * K)
                * half
                / np.pi
                * w
                * diff[2:]
                * np.exp(1j * freq * np.log(p.spot / K))
                / (freq**2 + 0.25)
            )
            data[f"call{K}"] = val.real.sum()
            data[f"digital{K}"] = np.real(val * (1j * freq - 0.5) / K).sum()
    data["elapsed"] = perf_counter() - start
    return data


def study(path, pilot):
    with path.open("w") as f:
        for case in ("safe", "breach"):
            for g in [8, 32, 256] if pilot else 2 ** np.arange(2, 12):
                for degree, radius, F in [
                    (8, 1.0, 96),
                    (11, 1.0, 128),
                    (11, 1.3, 128),
                    (14, 1.3, 160),
                    (14, 1.6, 240),
                ]:
                    if pilot and radius > 1.3:
                        continue
                    r = row(case, int(g), degree, radius, F if g <= 64 else 0)
                    if not f.tell():
                        writer = csv.DictWriter(f, fieldnames=r.keys())
                        writer.writeheader()
                    writer.writerow(r)
                    f.flush()


def run(out, seed):
    study(out / "weak.csv", False)
