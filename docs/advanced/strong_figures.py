"""Regenerate coupled discrepancies and stability diagnostics."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[2] / "reports/advanced/strong"
data = pd.read_csv(root / "confirm/norms.csv")
fig, axes = plt.subplots(2, 3, figsize=(11, 6), layout="constrained", sharex=True)
diagnostics = []
for case, ax in zip(
    ["short", "safe", "positive", "boundary", "breach", "stress"], axes.flat, strict=True
):
    t = (
        data.query('case==@case and metric=="V" and power==2')
        .set_index(["method", "ref", "level"])
        .sort_index()
    )
    for method, col in [("fte", "#185685"), ("implicit", "#c05621")]:
        if method not in t.index.get_level_values(0):
            continue
        h = t.loc[method, 2048]
        g = np.array([8, 16, 32, 64, 128, 256])
        vals = h.loc[g.astype(str)]
        ax.loglog(g, vals.estimate, "o-", color=col, label=method)
        ax.fill_between(g, vals.lo, vals.hi, color=col, alpha=0.2)
        ratio = h.loc["1024", "estimate"] / h.loc["256", "estimate"]
        ax.axhline(h.loc["1024", "estimate"], ls=":", color=col)
        six = h.loc["rate6"]
        family = (
            abs(
                t.loc[("implicit", 2048, "rate6"), "estimate"]
                - t.loc[("fte", 2048, "rate6"), "estimate"]
            )
            if "implicit" in t.index.get_level_values(0)
            else np.nan
        )
        last = abs(h.loc["rate4", "estimate"] - six.estimate)
        alt = abs(t.loc[(method, 1024, "rate6"), "estimate"] - six.estimate)
        diagnostics.append(
            (
                case,
                method,
                six.estimate,
                six.lo,
                six.hi,
                ratio,
                last,
                alt,
                family,
                ratio > 0.25 or last > 0.1 or alt > 0.1 or family > 0.1,
            )
        )
    ax.set_title(case)
    ax.grid(alpha=0.2)
    ax.set_xticks(g, g)
axes[0, 0].legend(fontsize=8)
fig.supxlabel("QE steps · dotted lines show reference changes from 1024 to 2048 steps")
fig.supylabel("Terminal variance RMS discrepancy")
fig.savefig(root / "strong.png", dpi=130)
pd.DataFrame(
    diagnostics,
    columns="case method slope lo hi refinement_ratio last_change alt_change family_change unstable".split(),
).to_csv(root / "stability.csv", index=False)
