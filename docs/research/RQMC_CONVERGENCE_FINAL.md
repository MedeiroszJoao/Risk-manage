# Sampling convergence at eight steps

[Slopes with 2,000 bootstrap resamples](../../reports/heston/results/slopes.csv) · [Fixed-grid proxy](../../reports/heston/results/fixed.csv)

Eight-step conditional price estimates using 64 new scrambles are 6.24992550 (SE 0.00000265)
and 5.67464538 (SE 0.00002483). The respective continuous values are 6.25052138
and 5.67684602. `grid_dev_se` combines independent proxy and direct-estimator variances
of the means. `grid_rmse_proxy` includes residual proxy error. Sampling slopes instead
use between-replication SD, which centers on each cell's own mean.

| Method | Feller 3.20 slope [95%] | Feller 0.48 slope [95%] |
|---|---:|---:|
| MC | −0.501 [−0.535, −0.464] | −0.520 [−0.557, −0.484] |
| Sobol chronological | −0.610 [−0.648, −0.575] | −0.615 [−0.649, −0.581] |
| Sobol bridge | −0.830 [−0.862, −0.799] | −0.702 [−0.742, −0.660] |
| Sobol bridge + control | −0.798 [−0.833, −0.758] | −0.707 [−0.749, −0.665] |

Descriptive OLS slopes use log SD against log valuation points, 256–262144.
Percentile intervals resample 40 independent whole estimates per budget. The bridge
without control gives −0.852 and −0.608 on the last three levels alone. The latter
interval [−0.727, −0.506] is wide. Extrapolation to arbitrary dimensions is unwarranted.

![Sampling and elapsed time](../../reports/heston/results/sampling.png)

At the largest N with bridge and control, SD was 0.000183 and 0.000630 while continuous
RMSE was 0.000640 and 0.002294. The eight-step bias limits further progress against
the continuous target. Points are connected in increasing N, and measured time can
occasionally decrease. The SE of the 40-run mean is smaller than plotted SD by √40.
