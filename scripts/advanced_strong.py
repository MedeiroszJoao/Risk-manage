"""Same-driver error proxies. Input axes: time, Brownian factor, path."""

import numpy as np
import pandas as pd
from riskmanage.heston import _qe_step
from riskmanage.heston_study import contract

CASES = ("short", "safe", "positive", "boundary", "breach", "stress")
GRIDS = (8, 16, 32, 64, 128, 256)
REFS = (512, 1024, 2048)
METRICS = ("V", "X", "S", "I", "supV", "supX", "joint", "nearV", "farV")


def block(z, n):
    ratio = len(z) // n
    return z.reshape(n, ratio, *z.shape[1:]).sum(axis=1) / np.sqrt(ratio)


def path(p, T, z, n, method):
    dt = T / n
    k, t, s, r = p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation
    if method == "implicit" and 4 * k * t <= s * s:
        raise ValueError("positive Lamperti repulsion required")
    raw = np.full(z.shape[2], p.variance0)
    x = np.zeros_like(raw)
    integrated = np.zeros_like(raw)
    result = np.empty((n, len(raw), 3))
    for j, (w, b) in enumerate(block(z, n)):
        v = raw.clip(min=0)
        drift = (p.risk_free_rate - p.dividend_yield) * dt
        if method == "qe":
            raw, shift, residual = _qe_step(v, w, p, dt, 1.5)
            x += drift + shift - 0.5 * residual + np.sqrt(residual) * b
            integrated += 0.5 * (raw + v) * dt
        else:
            x += drift - 0.5 * v * dt + np.sqrt(v * dt) * (r * w + np.sqrt(1 - r * r) * b)
            if method == "fte":
                raw = raw + k * (t - v) * dt + s * np.sqrt(v * dt) * w
            elif method == "implicit":
                a = 1 + 0.5 * k * dt
                c = (4 * k * t - s * s) * dt / 8
                y = np.sqrt(v) + 0.5 * s * np.sqrt(dt) * w
                d = np.hypot(y, np.sqrt(4 * a * c))
                raw = np.where(y >= 0, (y + d) / (2 * a), 2 * c / (d - y)) ** 2
            else:
                raise ValueError(method)
            integrated += v * dt
        result[j] = np.stack([raw.clip(min=0), x, integrated], axis=1)
    if not np.isfinite(result).all():
        raise ArithmeticError("non-finite state")
    return result


def gbm(seed, batches, size):
    rows = []
    for i in range(batches):
        z = np.random.default_rng([seed, 0, i]).standard_normal((256, size))
        exact = np.exp(0.06 - 0.045 + 0.3 * z.sum(0) / 16)
        for n in GRIDS:
            inc = 0.3 * block(z, n) / np.sqrt(n)
            euler = 1 + 0.06 / n + inc
            for name, a in [("euler", euler), ("milstein", euler + 0.5 * (inc**2 - 0.09 / n))]:
                rows.append((i, n, name, np.mean((a.prod(0) - exact) ** 2)))
    return pd.DataFrame(rows, columns=["batch", "n", "scheme", "mse"])


def discrepancies(q, ref, near):
    sub = ref[len(ref) // len(q) - 1 :: len(ref) // len(q)]
    dv, dx, di = np.abs(q[-1] - sub[-1]).T
    ds = 100 * np.abs(np.exp(q[-1, :, 1]) - np.exp(sub[-1, :, 1]))
    sv, sx = np.abs(q - sub).max(axis=0).T[:2]
    joint = np.maximum(sv / 0.04, sx / 0.2)
    return np.array([dv, dx, ds, di, sv, sx, joint, dv * near, dv * ~near])


def experiment(out, seed, batches, size):
    g = gbm(seed, batches, size)
    g.to_csv(out / "gbm.csv", index=False)
    rates = {
        name: -0.5 * np.polyfit(np.log(GRIDS), np.log(df.groupby("n").mse.mean()), 1)[0]
        for name, df in g.groupby("scheme")
    }
    if abs(rates["euler"] - 0.5) > 0.12 or abs(rates["milstein"] - 1) > 0.12:
        raise ArithmeticError(rates)
    rows = []
    for index, case in enumerate(CASES):
        p, _, T = contract(case)
        for rep in range(batches):
            z = np.random.default_rng([seed, 1, index, rep]).standard_normal((max(REFS), 2, size))
            levels = {n: path(p, T, z, n, "qe") for n in GRIDS}
            for method in ["fte", "implicit"] if p.feller_ratio > 0.5 else ["fte"]:
                refs = {n: path(p, T, z, n, method) for n in REFS}
                near = refs[max(REFS)][:, :, 0].min(0) < 0.005
                for n, q in {**levels, **refs}.items():
                    for m, r in refs.items():
                        if m <= n or (n in REFS and m != 2 * n):
                            continue
                        e = discrepancies(q, r, near)
                        rows.append(
                            [case, rep, method, m, n, near.sum(), size, *e.mean(1), *(e**2).mean(1)]
                        )
    raw = pd.DataFrame(
        rows,
        columns=["case", "rep", "method", "ref", "n", "near", "size"]
        + [f"{m}{p}" for p in (1, 2) for m in METRICS],
    )
    raw.to_csv(out / "batches.csv.gz", index=False)
    summarize(raw, seed).to_csv(out / "norms.csv", index=False)


def summarize(raw, seed):
    rng = np.random.default_rng([seed, 2])
    n = raw.rep.nunique()
    weights = np.vstack([np.ones(n) / n, rng.multinomial(n, [1 / n] * n, size=999) / n])
    rows = []
    for (case, method, ref), g in raw.groupby(["case", "method", "ref"]):
        levels = np.sort(g.n.unique())
        a = g.sort_values(["rep", "n"])
        near = weights @ a.near.values.reshape(n, -1) / a["size"].iloc[0]
        for metric in METRICS:
            for power in (1, 2):
                mom = weights @ a[metric + str(power)].values.reshape(n, -1)
                prob = {"nearV": near, "farV": 1 - near}.get(metric, np.ones_like(mom))
                if np.min(prob) <= 0:
                    continue
                norms = (mom / prob) ** (1 / power)
                for j, grid in enumerate(levels):
                    rows.append(
                        (
                            case,
                            method,
                            ref,
                            metric,
                            power,
                            str(grid),
                            prob[0, j],
                            norms[0, j],
                            *np.quantile(norms[1:, j], [0.025, 0.975]),
                        )
                    )
                for length in [6, 4]:
                    idx = slice(len(GRIDS) - length, len(GRIDS))
                    slope = -np.polyfit(np.log(levels[idx]), np.log(norms[:, idx].T), 1)[0]
                    rows.append(
                        (
                            case,
                            method,
                            ref,
                            metric,
                            power,
                            "rate" + str(length),
                            prob[0, 0],
                            slope[0],
                            *np.quantile(slope[1:], [0.025, 0.975]),
                        )
                    )
    return pd.DataFrame(
        rows,
        columns=[
            "case",
            "method",
            "ref",
            "metric",
            "power",
            "level",
            "fraction",
            "estimate",
            "lo",
            "hi",
        ],
    )


def run(out, seed):
    experiment(out, seed, 24, 256)
