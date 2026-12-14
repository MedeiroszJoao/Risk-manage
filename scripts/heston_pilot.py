"""Independent design pilot, without using the estimates to set margins."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.stats import t

from riskmanage.heston_study import temporal, benchmark

GRIDS = [8, 16, 32, 64, 128, 256, 512]
SEED = 914001


def job(i):
    c, r = divmod(i, 10)
    case = ["safe", "breach"][c]
    return temporal(SEED, case, r, 4096, GRIDS), [
        benchmark(SEED, case, r, 4096, 8, m) for m in ["MC", "AV", "Sobol", "BB"]
    ]


if __name__ == "__main__":
    start = perf_counter()
    with ProcessPoolExecutor(4) as pool:
        runs = list(pool.map(job, range(20)))
    results = {}
    for c in ["safe", "breach"]:
        samples = [a for a, b in runs if a[0]["case"] == c]
        x = np.array([[r["price"] for r in a] for a in samples])
        sd = x.std(0, ddof=1)
        diff = np.diff(x, axis=1).std(0, ddof=1)

        # Design envelope: half of one bp on spot 100; estimate at unchanged N.
        def required(s):
            return int(np.ceil((s * t.ppf(1 - 0.025 / 26, 39) / 0.005) ** 2))

        results[c] = dict(
            sd=sd.tolist(),
            diff_sd=diff.tolist(),
            required_R=[required(s) for s in np.r_[sd, diff]],
            seconds_per_joint_rep=np.mean([a[0]["joint_s"] for a in samples]),
            bench={
                m: dict(
                    sd=np.std(
                        [
                            r["price"]
                            for a, b in runs
                            for r in b
                            if r["case"] == c and r["method"] == m
                        ],
                        ddof=1,
                    ),
                    seconds=np.mean(
                        [
                            r["total_s"]
                            for a, b in runs
                            for r in b
                            if r["case"] == c and r["method"] == m
                        ]
                    ),
                )
                for m in ["MC", "AV", "Sobol", "BB"]
            },
        )
    print(results)
    Path("reports/generated").mkdir(parents=True, exist_ok=True)
    Path("reports/generated/pilot.json").write_text(
        json.dumps(
            dict(seed=SEED, elapsed=perf_counter() - start, summary=results, runs=runs),
            allow_nan=False,
        )
    )
