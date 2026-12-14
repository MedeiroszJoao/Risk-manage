"""Post hoc fixed-design risk diagnostic using a deterministic grid bias."""

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    root = Path("reports/advanced")
    plan = pd.read_csv(root / "joint/confirm/projections.csv")
    grid = pd.read_csv(root / "weak/confirm/weak.csv").query("radius==1.6").set_index(["case", "g"])
    plan["det_bias"] = [grid.loc[(r.case, r.g), "call100"] for r in plan.itertuples()]
    # 64 validation replicates per independent selected design.
    plan["revised"] = np.hypot(plan.det_bias, 8 * plan.se / np.sqrt(plan.reps))
    plan.to_csv(root / "joint/check.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained", sharey=True)
    for ax, c in zip(axes, ["safe", "breach"], strict=True):
        for m, color in [("MC+CV", "#205278"), ("BB", "#b85323")]:
            h = plan[(plan.case == c) & (plan.method == m)]
            ax.loglog(h.seconds, h.revised, "o-", label=m, color=color)
            ax.scatter(h.seconds, h.tol, marker="x", color=color)
        ax.set(title=c, xlabel="Projected worker seconds")
        ax.grid(alpha=0.25)
        ax.legend()
    axes[0].set_ylabel("Projected continuous RMSE")
    fig.suptitle("Frozen allocations    •    circles show estimates, crosses show targets")
    fig.savefig(root / "joint/budget.png", dpi=150)


if __name__ == "__main__":
    main()
