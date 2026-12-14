# Time discretization • half-year ATM calls

[Protocol](NUMERICAL_RESEARCH_PROTOCOL.md) · [Levels](../../reports/heston/results/temporal.csv) · [Paired differences](../../reports/heston/results/paired.csv) · [Independent eight-step estimates](../../reports/heston/results/fixed.csv)

Each entry shows signed error and the nominal 95% simultaneous interval across the
14 levels and 12 differences. Units are **thousandths of one price unit**.

| Steps | Feller 3.20 | Feller 0.48 |
|---:|---:|---:|
| 8 | -0.573 [-0.755, -0.391] | -2.182 [-2.678, -1.686] |
| 16 | -0.190 [-0.382, 0.003] | -0.196 [-0.771, 0.379] |
| 32 | -0.052 [-0.273, 0.168] | 0.146 [-0.441, 0.733] |
| 64 | -0.013 [-0.241, 0.216] | 0.300 [-0.352, 0.952] |
| 128 | -0.006 [-0.240, 0.228] | 0.138 [-0.611, 0.888] |
| 256 | -0.010 [-0.247, 0.227] | 0.193 [-0.580, 0.965] |
| 512 | -0.010 [-0.253, 0.234] | 0.234 [-0.581, 1.049] |

Only the first level in each regime excludes zero simultaneously. All 14 intervals
fall strictly inside the ±0.01 price budget after the reference allowance.
At 512 steps the absolute upper endpoints are 0.000253 and 0.001049 (rounded up).
The finest four fail the resolution rule. Fitting a weak order would be unjustified.

The 8→16 mean price gains were 0.000384 [0.000306,0.000461] and
0.001986 [0.001472,0.002499]. The 16→32 difference also resolves for ratio 3.20.
Coupling reduced difference variance relative to independent resolutions by estimated
factors 2.18 to 371. The gain was much smaller near the accessible boundary.
The largest absolute conditional stock error across level means was under 0.00049.
The estimated coefficient interaction RMS was below 0.000007 throughout.

![Bias and continuous RMSE](../../reports/heston/results/weak.png)

Moving left refines time. The RMSE is for one conditional replication. More steps
can raise dispersion even while bias decreases. Its minimum is budget dependent.
These results refine the [earlier experiments](../HESTON_QEM_CONVERGENCE_RESULTS_2026-12-08.md)
through conditioning, randomization and pairing. No pathwise error was measured.
