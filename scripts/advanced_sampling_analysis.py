"""Reconstruct paper I tables. Never resample individual net points."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binom, kurtosis, skew, t
from advanced_sampling import slope


def rates(ps, observed, boot):
    # WLS conditional on the measured bootstrap precision of each log SD.
    w = 1 / boot.var(axis=1, ddof=1)

    def fit(idx):
        z = ps[idx] - np.average(ps[idx], weights=w[idx])
        a = -z * w[idx] / sum(z * z * w[idx])
        return a @ observed[idx], a @ boot[idx]

    rows = []
    for label, idx in [("all", slice(None)), ("tail", slice(-3, None))] + [
        (f"{ps[i]}-{ps[i + 1]}", slice(i, i + 2)) for i in range(len(ps) - 1)
    ]:
        val, sample = fit(idx)
        rows.append((label, val, *np.quantile(sample, [0.025, 0.975])))
    stable = abs(rows[0][1] - rows[1][1]) <= 0.15 and max(r[2] for r in rows[2:]) <= min(
        r[3] for r in rows[2:]
    )
    return [(*row, stable) for row in rows]


def report_nets(df, rng, folder):
    results = []
    power = []
    costs = {}
    for (case, m), table in df.groupby(["case", "method"]):
        records = {"raw": [], "path": [], "net": []}
        for p, g in table.groupby("p"):
            train = g[g.role == 0]
            val = g[g.role == 1]
            if sorted(train.rep) != list(range(12)) or sorted(val.rep) != list(range(24)):
                raise ValueError("incorrect counts")
            boot = rng.integers(24, size=(4000, 24))
            for kind, beta, extra in [
                ("raw", 0.0, 0),
                ("path", train.beta.iloc[0], 1),
                ("net", slope(train.x.to_numpy(), train.y.to_numpy()), 12),
            ]:
                y = (val.y - beta * val.x).to_numpy()
                pilot = (train.cost + train.fit).iloc[:extra].sum() / 24
                time = val.cost.to_numpy() + pilot
                sd = np.std(y, ddof=1)
                boots = y[boot].std(axis=1, ddof=1)
                costs[case, m, p, kind] = (sd**2 * time.mean(), boots**2 * time[boot].mean(1))
                records[kind].append((p, np.log2(sd), np.log2(boots)))
                r = 2 ** (18 - p)
                results.append(
                    (
                        case,
                        m,
                        p,
                        kind,
                        beta,
                        y.mean(),
                        sd,
                        sd / np.sqrt(24),
                        time.mean(),
                        pilot,
                        sd**2 * time.mean(),
                        val.prep.mean(),
                        val.rss.max(),
                        sd / np.sqrt(r) if r >= 4 and kind == "raw" else np.nan,
                    )
                )
        for kind, values in records.items():
            levels, obs, boot = map(np.array, zip(*values, strict=True))
            power.extend((case, m, kind, *r) for r in rates(levels, obs, boot))
    ratios = []
    for c in ("safe", "breach"):
        for m, a, n, b in [
            ("BB", "raw", "CondBB", "raw"),
            ("CondBB", "path", "CondBB", "net"),
            ("BB", "path", "BB", "net"),
            ("BB", "raw", "Interleave", "raw"),
        ]:
            x, bx = costs[c, m, 12, a]
            y, by = costs[c, n, 12, b]
            ratios.append((c, m, a, n, b, x / y, *np.quantile(bx / by, [0.0125, 0.9875])))
    pd.DataFrame(
        ratios, columns="case numerator type1 denominator type2 ratio low high".split()
    ).to_csv(folder / "ratios.csv", index=False)
    pd.DataFrame(power, columns="case method type levels alpha low high stable".split()).to_csv(
        folder / "rates.csv", index=False
    )
    cells = pd.DataFrame(
        results,
        columns="case method p type beta mean sd se seconds pilot variance_seconds prep rss_kib se_fixed_budget".split(),
    )
    cells.to_csv(folder / "cells.csv", index=False)
    return cells


def coverage(df, rng, folder):
    target = pd.read_csv("reports/heston/results/fixed.csv").set_index("case")
    rows = []
    for (case, p), g in df.groupby(["case", "p"]):
        ref = target.loc[case, "price"]
        eps = 2 * target.loc[case, "se"]
        for r in (8, 24):
            vals = g.y.to_numpy().reshape(80, 24)[:, :r]
            center = vals.mean(1)
            se = vals.std(1, ddof=1) / np.sqrt(r)
            boot = np.take_along_axis(
                vals[:, None, :], rng.integers(r, size=(80, 999, r)), axis=2
            ).mean(2)
            med = np.sort(vals, axis=1)
            k = int(binom.ppf(0.025, r, 0.5))
            for kind, (lower, u) in [
                ("t", (center - t.ppf(0.975, r - 1) * se, center + t.ppf(0.975, r - 1) * se)),
                ("normal", (center - 1.959964 * se, center + 1.959964 * se)),
                ("percentile", np.quantile(boot, [0.025, 0.975], axis=1)),
                ("median", (med[:, k], med[:, -1 - k])),
            ]:
                hits = [np.mean((lower <= ref + d) & (u >= ref + d)) for d in (-eps, 0, eps)]
                q = hits[1]
                z = 1.959964
                mid = (q + z * z / 160) / (1 + z * z / 80)
                h = z * np.sqrt(q * (1 - q) / 80 + z * z / (4 * 80**2)) / (1 + z * z / 80)
                v = vals.ravel()
                rows.append(
                    (
                        case,
                        p,
                        r,
                        kind,
                        *hits,
                        mid - h,
                        mid + h,
                        (u - lower).mean(),
                        skew(v),
                        kurtosis(v),
                        np.max(np.abs(v - v.mean())) / v.std(),
                        se.std() / se.mean(),
                    )
                )
    pd.DataFrame(
        rows,
        columns="case p R method minus coverage plus lo hi width skew excess max_z se_cv".split(),
    ).to_csv(folder / "coverage.csv", index=False)


def dimensions(df, folder):
    rows = []
    for (c, m), g in df.groupby(["case", "method"]):
        index = g.groupby("k").prefix.mean()
        k = next(i for i in index.index if index[i] >= 0.99)
        order = g.groupby("block").mean_order.first()
        one = g.groupby("block").singleton.first()
        rows.append(
            (
                c,
                m,
                len(index),
                index[1],
                index[2],
                k,
                one.mean(),
                one.sem(),
                order.mean(),
                order.sem(),
                min(len(index), max(1, np.ceil(100 * (order.mean() - 1)))),
            )
        )
    pd.DataFrame(
        rows,
        columns="case method nominal first two trunc99 singleton singleton_se mean_order order_se super99_upper_plugin".split(),
    ).to_csv(folder / "dimensions.csv", index=False)


def plot(df, folder):
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), layout="constrained")
    for j, case in enumerate(["safe", "breach"]):
        for m, g in df.query("case==@case and type=='raw'").groupby("method"):
            for i, x in enumerate([2.0**g.p, g.seconds]):
                axes[i, j].loglog(x, g.sd, ".-", label=m)
                axes[i, j].grid(alpha=0.2)
                axes[i, j].set(
                    xlabel=["Points per estimate", "Worker seconds per estimate"][i],
                    ylabel="Sampling SD",
                )
        axes[0, j].set_title(case)
    axes[0, 0].legend(fontsize=8, ncol=2)
    fig.savefig(folder / "sampling.png", dpi=125)
    plt.close(fig)


def main(root, folder, seed):
    folder.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng([seed, 74])
    cells = report_nets(pd.read_csv(root / "nets.csv.gz"), rng, folder)
    coverage(pd.read_csv(root / "outer.csv.gz"), rng, folder)
    dimensions(pd.read_csv(root / "anova.csv.gz"), folder)
    plot(cells, folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--seed", type=int, default=817101)
    args = parser.parse_args()
    main(args.root, args.folder, args.seed)
