"""Run from project root after copying the scientific bundles."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path("reports/advanced/weak")
data = pd.read_csv(root / "confirm/weak.csv")
rows = []
fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
for j, (case, group) in enumerate(data.groupby("case")):
    for metric in [
        "laplace",
        "cos",
        "sin",
        "call90",
        "call100",
        "call110",
        "digital90",
        "digital100",
        "digital110",
    ]:
        a = group.dropna(subset=[metric])
        assert (a.groupby("g").size() == 5).all()
        final = a[a.radius == 1.6]
        all_bias = a[metric].to_numpy().reshape(-1, 5)
        bias = all_bias[:, -1]
        error = np.maximum(5e-13, 2 * np.abs(np.diff(all_bias[:, -3:])).max(1))
        b = np.abs(bias[-4:])
        e = error[-4:]
        rates = np.log2(b[:-1] / b[1:])
        ok = (
            np.all(b > 10 * e)
            and np.all(bias[-4:] * bias[-1] > 0)
            and rates.min() > 0
            and np.ptp(rates) <= 0.20
            and final[["mass", "forward"]].abs().max().max() <= 1e-9
        )
        rich = ok and metric in ("cos", "sin", "laplace") and max(abs(rates - 2)) <= 0.1
        rows.append(
            dict(
                case=case,
                test=metric,
                g=final.g.iloc[-1],
                bias=bias[-1],
                sensitivity=e[-1],
                accepted=ok,
                local1=rates[0],
                local2=rates[1],
                local3=rates[2],
                order=np.log2(b[0] / b[-1]) / 3 if ok else None,
                lower=np.log2((b[0] - e[0]) / (b[-1] + e[-1])) / 3 if ok else None,
                upper=np.log2((b[0] + e[0]) / (b[-1] - e[-1])) / 3 if ok else None,
                richardson=(4 * bias[-1] - bias[-2]) / 3 if rich else None,
            )
        )
        if metric.startswith("digital"):
            continue
        ax = axes[int(metric.startswith("call")), j]
        ax.loglog(final.g, np.abs(bias), "-o", label=metric, ms=4)
        ax.set(title=case, xlabel="Time steps", ylabel="Absolute weak bias")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)
pd.DataFrame(rows).to_csv(root / "orders.csv", index=False)
fig.savefig(root / "bias.png", dpi=130)
