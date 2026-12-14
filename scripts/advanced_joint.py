"""Prospective out-of-sample check of historical grid and replication choices."""

import math
from pathlib import Path
import numpy as np
import pandas as pd
from riskmanage.heston_study import benchmark

BASE = Path("reports/heston/results")


def repeats(bias, sd, tol):
    if abs(bias) >= tol:
        return None
    return max(8, math.ceil(sd**2 / (tol**2 - bias**2) - 1e-12))


def design():
    pilot = pd.read_csv(BASE / "efficiency.csv")
    levels = pd.read_csv(BASE / "temporal.csv").set_index(["case", "steps"])
    selected = []
    for case in ["safe", "breach"]:
        for method in ["MC+CV", "BB"]:
            for tol in [0.01, 0.002]:
                choices = []
                for r in pilot.query("case==@case and method==@method").itertuples():
                    bound = levels.loc[(case, r.steps), "abs_bound"] + 1e-7
                    reps = repeats(bound, r.sd, tol)
                    if reps:
                        choices.append(
                            dict(
                                case=case,
                                method=method,
                                tol=tol,
                                g=r.steps,
                                n=r.n,
                                reps=reps,
                                reference=r.ref,
                                pilot_sd=r.sd,
                                bound=bound,
                                projected_s=r.seconds * reps,
                            )
                        )
                selected.append(min(choices, key=lambda row: row["projected_s"]))
    return pd.DataFrame(selected)


def run(out, seed):
    plan = design()
    plan.to_csv(out / "design.csv", index=False)
    rows = []
    for case, m, g, n in plan[["case", "method", "g", "n"]].drop_duplicates().values:
        for rep in range(64):
            rows.append(benchmark(seed, case, rep, n, g, m.split("+")[0]))
    raw = pd.DataFrame(rows)
    raw.to_csv(out / "raw.csv.gz", index=False)
    summary = []
    rng = np.random.default_rng([seed, 4])
    for r in plan.itertuples(index=False):
        d = raw[
            (raw.case == r.case)
            & (raw.steps == r.g)
            & (raw.n == r.n)
            & (raw.method == r.method.split("+")[0])
        ]
        cv = r.method.endswith("CV")
        x = (d.price if cv else d.raw).to_numpy() - r.reference
        cost = (d.total_s if cv else d.total_s - d.pilot_s).to_numpy()
        # independent whole-estimate resampling, preserving cost and error pairs
        idx = rng.integers(0, len(x), (4000, len(x)))

        def rmse(z):
            return np.sqrt(z.mean(-1) ** 2 + z.var(-1, ddof=1) / r.reps)

        lo, hi = np.quantile(rmse(x[idx]), [0.025, 0.975])
        summary.append(
            dict(
                **r._asdict(),
                bias=x.mean(),
                se=x.std(ddof=1) / 8,
                plugin=rmse(x),
                lo=lo,
                hi=hi,
                seconds=cost.mean() * r.reps,
            )
        )
    pd.DataFrame(summary).to_csv(out / "projections.csv", index=False)
