"""Rebuild all published tables and figures from verified stage bundles."""

import argparse
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from riskmanage.evidence import verify_evidence_bundle
from riskmanage.heston_study import interval


def read(root, stage, count):
    path = root / stage
    if not verify_evidence_bundle(path / "manifest.json")["valid"]:
        raise ValueError(f"Invalid evidence in {path}")
    df = pd.read_csv(path / "rows.csv.gz")
    if len(df) != count or df.isna().any().any():
        raise ValueError("Incomplete stage")
    if stage != "reference":
        key = ["case", "steps", "rep", "n"] + (["method"] if stage == "benchmark" else [])
        if df.duplicated(key).any():
            raise ValueError("Repeated design key")
        np.testing.assert_allclose(df.price, df.raw - df.beta * df.stock_error, rtol=1e-14)
    return df


def stats(group, ref):
    error = group.price - ref
    b, sd, se, half = interval(error)
    mz, _, sz, _ = interval(group.stock_error)
    return dict(
        price=group.price.mean(),
        ref=ref,
        bias=b,
        lo=b - half,
        hi=b + half,
        sd=sd,
        se=se,
        var=sd**2,
        rmse=np.sqrt(np.mean(error**2)),
        stock_error=mz,
        stock_se=sz,
        beta=group.beta.mean(),
        beta_sd=group.beta.std(),
        pilot_interaction_rms=np.sqrt(
            np.mean(((group.beta - group.beta.mean()) * group.stock_error) ** 2)
        ),
    )


def family(values):
    m, _, _, h = interval(values, 26)
    upper = abs(m) + h
    return dict(
        sim_lo=m - h,
        sim_hi=m + h,
        abs_bound=upper,
        equivalent=upper < 0.01 - 1e-7,
        resolved=abs(m) > h,
    )


def slopes(bench):
    rng = np.random.default_rng(916000)
    for (c, m), df in bench[bench.steps == 8].groupby(["case", "method"]):
        for col in ["raw", "price"]:
            cells = df.pivot(index="n", columns="rep", values=col)
            x = np.log(cells.index.to_numpy())
            y = cells.to_numpy()
            sample = np.stack([rng.choice(row, size=(2000, len(row))).std(1, ddof=1) for row in y])
            for length in (6, 3):
                observed = np.polyfit(x[-length:], np.log(y.std(1, ddof=1)[-length:]), 1)[0]
                dist = np.polyfit(x[-length:], np.log(sample[-length:]), 1)[0]
                lo, hi = np.quantile(dist, [0.025, 0.975])
                yield dict(
                    case=c,
                    method=m + ("+CV" if col == "price" else ""),
                    levels=length,
                    slope=observed,
                    lo=lo,
                    hi=hi,
                )


def tables(root):
    refs = read(root, "reference", 6).set_index("case").ref
    temporal = read(root, "temporal", 560)
    fixed = read(root, "fixed", 128)
    bench = read(root, "benchmark", 3120)
    proxy = {c: stats(g, refs[c]) for c, g in fixed.groupby("case")}
    levels, diffs, rows = [], [], []
    for c, g in temporal.groupby("case"):
        prev = None
        for s, h in g.groupby("steps"):
            h = h.sort_values("rep")
            v = h.price.to_numpy()
            if not np.array_equal(h.rep, np.arange(40)):
                raise ValueError("misaligned replications")
            levels.append(
                dict(case=c, steps=s, dt=0.5 / s, **stats(h, refs[c]), **family(v - refs[c]))
            )
            if prev is not None:
                d = v - prev
                m, sd, se, half = interval(d)
                diffs.append(
                    dict(
                        case=c,
                        fine=s,
                        delta=m,
                        sd=sd,
                        se=se,
                        lo=m - half,
                        hi=m + half,
                        **family(d),
                        paired_vrf=(v.var() + prev.var()) / d.var(),
                    )
                )
            prev = v
    for (c, s, n), block in bench.groupby(["case", "steps", "n"]):
        base = block[block.method == "MC"].raw.var()
        for m, h in block.groupby("method"):
            if sorted(h.rep) != list(range(40)):
                raise ValueError("missing replication")
            for cv in [False, True]:
                data = h if cv else h.assign(price=h.raw, beta=0.0)
                a = stats(data, refs[c])
                cost = (h.total_s - (0 if cv else h.pilot_s)).mean()
                row = dict(
                    case=c,
                    steps=s,
                    n=n,
                    method=m + ("+CV" if cv else ""),
                    **a,
                    evals=n + n // 4 if cv else n,
                    seconds=cost,
                    prep=h.prep_s.mean(),
                    sequence=h.sequence_s.mean(),
                    simulation=h.simulation_s.mean(),
                    payoff=h.payoff_s.mean(),
                    pilot=h.pilot_s.mean() if cv else 0.0,
                    worker_peak_kib=h.worker_peak_rss.max(),
                    variance_seconds=a["var"] * cost,
                    amortized_sd_1s=np.sqrt(a["var"] * cost),
                    cost_se005=np.ceil(a["var"] / 0.005**2) * cost,
                    vrf_mc=base / a["var"] if np.isfinite(base) and m != "FTE" else np.nan,
                    cv_vrf=h.raw.var() / a["var"],
                )
                if s == 8:
                    p = proxy[c]
                    row.update(
                        grid_dev=a["price"] - p["price"],
                        grid_proxy_se=p["se"],
                        grid_dev_se=np.hypot(a["se"], p["se"]),
                        grid_rmse_proxy=np.sqrt(np.mean((data.price - p["price"]) ** 2)),
                    )
                rows.append(row)
    return dict(
        temporal=pd.DataFrame(levels),
        paired=pd.DataFrame(diffs),
        fixed=pd.DataFrame.from_dict(proxy, orient="index").rename_axis("case").reset_index(),
        efficiency=pd.DataFrame(rows),
        slopes=pd.DataFrame(slopes(bench)),
    )


def figures(out, temporal, efficiency, **unused):
    plt.rcParams.update(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.22,
            "axes.axisbelow": True,
            "font.size": 10,
            "axes.prop_cycle": matplotlib.cycler(
                color=["#1d4967", "#bb5520", "#2c8568", "#793e80"]
            ),
        }
    )

    def save(fig, name):
        fig.savefig(out / (name + ".png"), dpi=155, bbox_inches="tight")
        plt.close(fig)

    fig, axs = plt.subplots(2, 2, figsize=(10, 6.6), layout="constrained")
    for j, c in enumerate(["safe", "breach"]):
        h = temporal[temporal.case == c]
        ax = axs[0, j]
        ax.axhline(0, color="0.3", lw=0.8)
        ax.errorbar(
            h.dt, h.bias, yerr=h.sim_hi - h.bias, fmt="o-", capsize=3, label="Simultaneous 95%"
        )
        ax.errorbar(
            h.dt,
            h.bias,
            yerr=h.hi - h.bias,
            fmt="none",
            ecolor="#bf5929",
            lw=3,
            label="Pointwise 95%",
        )
        ax.set(
            title=["Feller ratio 3.20", "Feller ratio 0.48"][j],
            ylabel="Signed price bias",
            xscale="log",
        )
        ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
        ax.legend(fontsize=8)
        axs[1, j].loglog(h.dt, h.rmse, "o-")
        axs[1, j].set(xlabel="Step length (years)", ylabel="RMSE vs continuous price")
    save(fig, "weak")
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.5), layout="constrained")
    for j, c in enumerate(["safe", "breach"]):
        for i, method in enumerate(["MC", "AV", "Sobol", "BB"]):
            for suffix, style in [("", "--"), ("+CV", "-")]:
                m = method + suffix
                h = efficiency.query("case==@c and steps==8 and method==@m").sort_values("n")
                for ax, x, y in [(axs[0, j], "n", "sd"), (axs[1, j], "seconds", "rmse")]:
                    ax.loglog(h[x], h[y], style, marker=".", color=f"C{i}", label=m)
        axs[0, j].set(title=f"{c} · 8 steps", xlabel="Valuation points", ylabel="Replication SD")
        axs[1, j].set(xlabel="Seconds per estimate", ylabel="RMSE vs continuous price")
    axs[0, 0].legend(ncol=2, fontsize=8)
    save(fig, "sampling")
    fig, axs = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    e = efficiency[efficiency.n == 4096]
    for c in ["safe", "breach"]:
        t = e[e.case == c].pivot(index="steps", columns="method", values="variance_seconds")
        for suffix, line in [("", "-o"), ("+CV", "--s")]:
            axs[0].loglog(t.index, t["Sobol" + suffix] / t["BB" + suffix], line, label=c + suffix)
    axs[0].set(xlabel="Steps", ylabel="Sobol / BB variance × time")
    axs[0].legend(fontsize=8)
    for m in ["MC", "AV", "Sobol", "BB"]:
        t = e[(e.method == m + "+CV") & e.case.isin(["safe", "breach"])]
        axs[1].semilogy([f"{r.case[0]}{r.steps}" for r in t.itertuples()], t.cv_vrf, "o", label=m)
    axs[1].set(ylabel="Raw / controlled variance", xlabel="Regime (b, s) and steps")
    axs[1].legend(fontsize=8)
    for m in ["AV+CV", "BB+CV", "FTE+CV"]:
        t = e[(e.method == m) & (e.steps == 32)]
        axs[2].semilogy(t.case, t.rmse, "o", label=m)
    axs[2].tick_params(axis="x", labelrotation=40)
    axs[2].set(ylabel="Continuous RMSE · 32 steps")
    axs[2].legend(fontsize=8)
    for ax in axs[:2]:
        ax.axhline(1, color="0.4", lw=0.9)
    save(fig, "sensitivity")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    result = tables(args.root)
    args.out.mkdir(parents=True, exist_ok=False)
    for name, df in result.items():
        df.to_csv(args.out / (name + ".csv"), index=False)
    figures(args.out, **result)
    with (args.out / "SHA256SUMS").open("w") as f:
        for path in sorted(args.out.iterdir()):
            if path.name != "SHA256SUMS":
                print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, sep="  ", file=f)
