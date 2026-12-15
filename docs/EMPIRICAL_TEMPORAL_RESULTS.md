# Temporal calibration and Feller identification — observed SPXW sample

**Status: EXPLORATORY_TEMPORAL_CHARACTERIZATION.** This is a completed
research experiment on the same HistoricalData.net July–December 2022
sample used by PR15; it is not a newly untouched confirmatory test.
See [frozen protocol](EMPIRICAL_TEMPORAL_PROTOCOL.md), source
[HistoricalData.net](https://historicaldata.net/samples.html), and
[aggregate evidence](../reports/empirical/temporal/).
Data, per-day fits and contract-level information remain on the user's Mac.
No live forecast, hedge result or regulatory model approval.

## Execution and numerical checks

430 successful daily-candidate fits (4 x 101 + 26), 1,282 daily score
records, and 30 fixed-Feller profile optimizations; 127 dates completed.
No execution interruption after the pre-execution identifier cleanup.
Maximum fixed-grid vs refined-grid price discrepancy across daily fits:
6.73524e-8 half-spread units. Analytical gradient checked against central
differences at three synthetic parameter vectors; robust residual
derivative and absence of dependence of forecast inputs on target-day
quotes/spot/curves also tested. These checks are not a certified global
quadrature or derivative error bound. The supplementary benchmark's
constant-volatility test also passed. Ruff and all 12 empirical tests
passed on the Mac. Total original repository test suite/CI pending at
time of writing; this extension was not independently replayed.

## Selection (validation, 25 dates, 1,059 holdout quotes)

| Lambda | Mean daily strict forecast spread RMSE | Median absolute change log(kappa) | Median absolute change log(theta) |
|---:|---:|---:|---:|
| 0 | 28.556401 | 0.142292 | 0.047884 |
| 1 | 28.633025 | 0.101323 | 0.039693 |
| 10 | 28.692023 | 0.037812 | 0.017353 |
| 100 | 28.728961 | 0.008383 | 0.010114 |

Lambda=0 was selected under the frozen rule. Penalization clearly reduced
parameter motion on validation (median absolute log-kappa change .1423
to .00838 at lambda=100), but did not improve the prespecified one-session
forecast criterion. Do not interpret the small forecast differences as
statistical evidence of universal inferiority. No alternate lambda was
evaluated in the final block because selected and baseline are the same.
No post-selection retuning or metric switch.

## Final block, 26 dates and 981 held-out observations

| Information set | Price RMSE | Pooled spread RMSE | Bid-ask hit |
|---|---:|---:|---:|
| conditional_forecast | 4.533683 | 11.427431 | 7.54% |
| same_day_holdout | 2.762904 | 6.433220 | 17.02% |
| strict_forecast | 11.360637 | 29.078929 | 5.91% |

The strict forecast has no target-day quotes, underlying close, forward
or discount in its pricing inputs, but is scored on a retrospectively
selected contract universe with target-day spreads. The conditional
forecast uses observed target-day forward/discount. These are nested
information comparisons, not an orthogonal decomposition of error;
the strict forecast freezes previous spot and implied carry/rates,
not a fitted physical-measure stochastic process. In particular this
does not validate the use of risk-neutral Heston dynamics as a forecast
of realized prices. Median Feller in final block .641941, 26/26 below
one and 17/26 below two thirds, consistent with PR15.

## Supplementary nonparametric and matched-contract benchmarks

Added separately without changing the primary penalty-selection rule.
The sticky-smile baseline interpolates only previous training implied
volatility across log-moneyness and tenor, using the same prior
spot/curve construction as strict Heston. No static-arbitrage guarantee
for this nonparametric interpolation. Empirical motivation:
Dumas, Fleming and Whaley (1998), *Implied Volatility Functions:
Empirical Tests*, https://doi.org/10.1111/0022-1082.00083;
rolling-origin guidance Tashman (2000),
https://doi.org/10.1016/S0169-2070(00)00065-0.

On all 981 final target quotes, sticky-smile price RMSE 11.169037 and
spread RMSE 29.658260 (Heston 11.360637 and 29.078929). Mean daily
spread RMSE difference sticky minus Heston -0.025092; 5-day block
descriptive interval [-.795261,.732396], 10-day [-.789967,.640207].
No clear predictive advantage for Heston or sticky smile. Different
weightings of daily and pooled loss may reverse the ordering.

Only 150 of 981 final holdout observations have a matching prior
selected contract (same expiry, strike and option type); 472/2729
prior selected contracts occur in the target panel. Missing overlap
is mainly a property of the sparse selected panel, not necessarily
absence of exchange quotes. The prior contract list is known before
the target day; intersection is conditional on target selection.
No missing-at-random assumption or imputation.

| Matched final observations (150) | Price RMSE | Spread RMSE | Bid-ask hit |
|---|---:|---:|---:|
| heston_unregularized_matched | 9.401743 | 16.963234 | 13.33% |
| quote_persistence_matched | 8.038583 | 15.497937 | 26.67% |
| sticky_smile_matched | 8.039776 | 15.389759 | 18.67% |

Simple observed quote persistence has lower monetary RMSE than Heston on
this intersection. Do not extend that comparison to the other 831 targets.
Quote persistence uses the previous observed mid even if it was not a
previous training quote (it is a valid available historical observation).

## Feller loss profile (three fixed final dates)

The mean excess robust loss is relative to each day's unconstrained
calibration. Reoptimize four coordinates, with exact Feller constraint
and feasible xi interval; not a profile likelihood. 30/30 fits completed,
minimum excess across individual profile fits .001285835, nonnegative.

| Fixed Feller | Mean excess training loss | Mean daily holdout spread RMSE |
|---:|---:|---:|
| 0.250000 | 2.978044 | 9.609455 |
| 0.350000 | 1.078721 | 7.363364 |
| 0.450000 | 0.446120 | 7.008663 |
| 0.500000 | 0.275784 | 6.569906 |
| 0.600000 | 0.058676 | 6.083975 |
| 0.666667 | 0.037044 | 5.868143 |
| 0.800000 | 0.222590 | 5.914638 |
| 1.000000 | 0.794901 | 6.590957 |
| 1.250000 | 1.511919 | 7.616657 |
| 1.500000 | 2.135853 | 8.643939 |

The mean profile is shallow near .6 and 2/3, and higher at 1. This
supports a practical-identification warning for regime selection near
the switching threshold; it is not a confidence set or a hypothesis
test. The selected three days are not a random sample of the entire
market. Neither the Feller estimate nor the profile identifies the
physical-measure diffusion. Do not choose a mathematical remainder
regime solely from a point estimate near a threshold.

## Reproduction

Run the frozen protocol's temporal command, then:

    python -m riskmanage.empirical_forecast_benchmark --panels reports/generated/empirical/panels_PRIVATE.json --temporal reports/generated/empirical/temporal/temporal_PRIVATE.json --out reports/generated/empirical/temporal/benchmark.json

Use the same user-held archive, PR15 panel hash and locked dependencies.
One full temporal run took 152.779 seconds on the user's Mac; not a
general performance benchmark. Evidence manifest lists local file hashes.
Remaining gates: new untouched periods, prospectively defined broader
contract universe and independently timestamped quotes; sensitivity to
discount/carry reconstruction and alternative economically justified
objectives; statistical model of observation dependence for uncertainty;
actual physical-dynamics forecasting and hedging validation. The current
negative regularization finding must be retained.
