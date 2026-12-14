# Matched computational budgets

[All 156 cells](../../reports/heston/results/efficiency.csv) · [Raw observations](../../reports/heston/benchmark/rows.csv.gz)

Each cell below has 40 independent replicates of 4096 valuations at eight steps.
Controlled estimates add 1024 fresh pilot valuations. Raw and controlled estimates
share the valuation draws. Time includes sequence and transformation, simulation,
payoff and any pilot. Variance × time uses seconds and is scaled by 10⁶ here.
Lower is better for an equal grid target. Comparing raw against raw or controlled
against controlled also equalizes total evaluations.

| Estimator | SD 3.20 | ms 3.20 | Var·s ×10⁶ | SD 0.48 | ms 0.48 | Var·s ×10⁶ |
|---|---:|---:|---:|---:|---:|---:|
| MC | .14192 | 4.19 | 84.30 | .11018 | 5.25 | 63.78 |
| MC + CV | .07167 | 5.93 | 30.45 | .06151 | 7.63 | 28.85 |
| AV | .09540 | 3.13 | 28.44 | .06331 | 5.14 | 20.59 |
| AV + CV | .09672 | 4.58 | 42.81 | .06474 | 7.44 | 31.19 |
| Sobol | .02561 | 8.38 | 5.50 | .02736 | 10.67 | 7.99 |
| Sobol + CV | .02505 | 14.26 | 8.95 | .02608 | 18.68 | 12.70 |
| BB | .00575 | 9.60 | .318 | .01073 | 13.05 | 1.502 |
| BB + CV | .00498 | 17.31 | .429 | .00961 | 20.32 | 1.875 |

The observed MC-to-bridge cost-adjusted ratios were 265 and 42.5 without controls.
For the same two raw bridge cells, plug-in cost for SE ≤0.005 was 0.0192 and
0.0653 worker seconds versus 3.37 and 2.55 for raw MC. These are projections
from ceil(variance / 0.005²) replications, excluding scheduling. They do not
provide a defensible interval with one or two replicates. Amortized one-second
SD is √(variance × seconds). This compares equal expected time under linear repetition,
without stopping a path-dependent computation on the clock.

![Sensitivity at N=4096](../../reports/heston/results/sensitivity.png)

For Sobol+CV the primary cases move from 16 to 256 Gaussian coordinates as steps
rise from 8 to 128. In the breached case, bridge+CV cost-adjusted advantage over
chronological+CV falls from 6.77 to about 4.2. In the satisfied case, at 128 steps
chronological+CV has variance × seconds about 0.000223 versus 0.000214 for MC+CV.
For the stress case at 32 steps the bridge+CV product 0.000121 exceeds AV+CV's
0.000107. Rankings near ties should be treated cautiously.

At 32 steps, FTE+CV stress bias was 0.46974 [0.44452, 0.49496] pointwise, while
bridge+CV QE-M gave 0.00597 [−0.00737, 0.01931]. Single-replication RMSE was 0.47615
versus 0.04161 at mean costs 9.16 versus 69.35 ms. Both discretization and sampling
differ. Compare AV+CV QE-M (RMSE 0.05927, 30.91 ms) for a pseudo-random alternative.
The six-case screen supplies no simultaneous equivalence claim.

The benchmark used 116,736,000 valuations plus 29,184,000 pilot evaluations,
262.17 aggregate worker seconds (65.41 pilot), 44.02 elapsed seconds with six workers.
Peak worker high-water RSS was 181240 KiB on Linux, cumulative within a worker.
The three component clocks after preparation include normal generation/bridge, state
recursion plus reductions, and terminal payoff respectively. Pilot time also includes
beta and adjustment. Individual process timings vary with contention. No speed ratio
is a hardware-independent constant.
