# Empirical SPXW calibration — first observed-data study

**Status: EMPIRICALLY_CHARACTERIZED, restricted historical EOD calibration study.**
Not a market-risk approval, executable-quote validation, or external replication.
Source: [HistoricalData.net](https://historicaldata.net/samples.html), free
2022 H2 options sample. Source license restricts redistribution; only aggregate
non-reconstructive results and code are committed. Raw archive, prepared quote
panels, daily estimates and QE contract-level results remain on the user's machine.
See the [protocol](EMPIRICAL_CALIBRATION_PROTOCOL.md) and
[public aggregates](../reports/empirical/).

## Coverage and integrity

127 of 127 files matched manifest SHA-256, bytes, schema and counts (4,294,301 rows).
SPXW European PM: 1,635,844 rows; 445,469 excluded by maturity; 88,904 by quote
filters; 1,101,471 pass initial quote filter. The fixed target-grid selection
retained 961 expiry panels and 14,820 quotes across all 127 dates.
There are 76/25/26 development/validation/test dates. No individual quote
timestamps in this sample; two dates use carried-forward Treasury par yields.
These are zero-rate proxies, not bootstrapped discount curves. File integrity
does not independently authenticate market accuracy.

## Primary results

All 127 daily surfaces for Heston free, Heston constrained, SSVI and Black term
completed; 254 Heston fits, 254 surface/Black benchmark fits, no recorded primary
failures. The final 26-date block contains 560 reserved strikes and 421 reserved
maturity quotes (interior maturity holdout, not extrapolation). Price RMSE in
index points; IV RMSE in volatility percentage points.

| Model | Strike price RMSE | Strike IV RMSE | Strike bid-ask hit | Maturity price RMSE | Maturity IV RMSE | Maturity bid-ask hit |
|---|---:|---:|---:|---:|---:|---:|
| heston_free | 3.3745 | 1.1312 | 20.36% | 1.6250 | 0.7419 | 12.59% |
| heston_feller | 4.5452 | 1.3246 | 12.86% | 1.8405 | 1.2788 | 9.74% |
| ssvi | 2.2482 | 1.0715 | 10.18% | 1.5877 | 1.2086 | 9.74% |
| black_term | 23.5841 | 5.1949 | 0.00% | 14.8643 | 4.7861 | 0.48% |

SSVI has lower strike-holdout price and spread RMSE, but free Heston has higher
hit rate; free Heston has lower maturity IV RMSE. There is no universal
dominance. All these errors can be economically substantial relative to quotes.
On the same-date holdout the free Heston strike spread RMSE is 7.1151; on the
prior-parameter reprice conditional on current-day forwards the combined
holdout spread RMSE is 11.4274 and price RMSE is 4.5337. This is not a true
trading forecast. It demonstrates degradation when parameters are frozen.

## Feller and identifiability

127/127 free fits have Feller index below one; 115/127 below 2/3; 59/127
below one-half; none exactly one-half. All constrained fits lie numerically
at the boundary (largest reported index 1.000000000016515).
Median free index across blocks: .4622, .5805, .6419.
Only 12 fits lie in the all-quadratic interval [2/3,1), while the majority
are in regimes for which the general fractional-remainder theory is still
open. Exact dimension-one results cannot be transferred to nearby fits.
These are conditional risk-neutral estimates, not proof of the physical
variance process or true index. Test median raw Jacobian condition number
72.02; 19 leave-one-training-expiry-out fits on three selected dates, no
failures, index range [.5065,.7304]; three cross 2/3, none cross one.
The sensitivity is not an identified confidence interval.

## Microstructure and paired comparisons

All 961 selected finite grids admit a convex nonincreasing call-price vector
inside the bid-ask intervals at the parity proxy. This is restricted to the
selected grids and assumes the constructed forward/discount. On the denser
eligible mid-quote grid there are six slope-bound violations and 18,180 convexity
violations across selected expiries. These do not prove executable arbitrage:
quotes are asynchronous and spreads matter. Median parity interval coverage
is 100% in each block. In matched test dates the SSVI-minus-free-Heston mean
daily strike spread-RMSE difference is -2.4554 (block-5 descriptive interval
[-3.4229,-1.4633]; block-10 [-3.1074,-1.7515]). Constrained-minus-free for
maturity holdout +1.2010 (block-5 [.7795,1.7770]); for strike holdout +.2249
(block-5 [-.0581,.6153]). Treat these short-block intervals as descriptive,
not universal/statistically confirmed ordering.

## Calibrated QE-M

Six prespecified contracts from three final dates, 16 scrambles of 4,096 points
each, three nested grids. 18 cells, 1,179,648 path-grid evaluations and
66,060,288 variance time updates. No failed contracts. Median absolute estimated
QE-Fourier difference and median randomization SE in index points:

| Steps | Median abs estimated bias | Median SE | Bias resolved (nominal simultaneous intervals) |
|---:|---:|---:|---:|
| 8 | 0.001470 | 0.009443 | 0/6 |
| 32 | 0.002454 | 0.012952 | 0/6 |
| 128 | 0.005207 | 0.011128 | 0/6 |

Median absolute Fourier-to-market residual 2.38584 and median half-spread .525
for these six contracts. The largest absolute nominal interval endpoints are
.14095, .11534 and .14563 for grids 8,32,128. The estimated numerical differences
are much smaller than model-to-market errors in these cases, but the bias is
statistically unresolved; do not infer a universal bound or order or
post-hoc equivalence. No full option payoff extension of the fractional theory
has been tested here.

## Reproduction and remaining gates

Local Python 3.11.18, NumPy 2.4.6, SciPy 1.17.1.
Primary run 71.798s; second full local run 78.175s
(measured on the user's Mac, not a performance benchmark). 1,776 score rows,
254 Heston fits and zero failures in each. Exact equality of private daily
JSON failed; no categorical differences. Maximum aggregate differences:
price RMSE 4.9284e-6 index points, IV RMSE 6.6370e-7 vol points, spread RMSE
2.9728e-6 units. Largest absolute fitted Feller difference 1.1714e-6.
No predeclared replay tolerance; report observed differences, not bitwise or
external replication. The local manifest records inputs, code versions and
hashes; private hashes are not raw records. Numerical refinement of fitted
prices was checked on every fit and adaptive cross-checks on one session per
split. These are diagnostics, not certified integration bounds.

Run the three commands in the protocol against the user-held sample.
No downloaded data is required for the synthetic tests. Six targeted tests
and Ruff passed locally before report publication. The remaining empirical
gates include independent vendor/market-data comparison, quote timestamp and
discount-curve sensitivity, longer market-regime coverage, better
bid-ask fit and parameter uncertainty accounting for dependent quote errors,
regularized temporal calibration, true chronological forecasts, empirical
hedging and validated QE-M payoff corrections. This stage is complete as an
initial calibration and conditional cross-sectional study, not as full
market or regulatory model validation.
