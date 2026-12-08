# Replicated QE-M time-discretization study

## Objective

Separate three quantities that a single Monte Carlo run can blur together:

1. **Within-run Monte Carlo sampling error**, conditional on a fixed QE-M time grid.
2. **Uncertainty in the estimated discretization bias**, measured across independent replications at the same grid.
3. **Observed error relative to an independent Fourier price reference**, including both bias and finite-sample dispersion.

The experiment uses two synthetic Heston regimes from the high-precision Fourier fixture: one satisfying and one violating the Feller condition. It is a numerical-method study, not market calibration or evidence of model adequacy.

## Design

For each parameter regime and time-step count:

- Price the same ATM, short-maturity European call used in the high-precision fixture.
- Run multiple independent QE-M replications.
- Use antithetic pairs within each replication.
- Estimate the discounted-stock control-variate coefficient from an independent pilot sample in each replication.
- Use a separate deterministic SeedSequence child stream for every replication.
- Compare each replication with the fixed high-precision Lewis price.

The time-step grid is configurable. The default is 8, 16, 32, 64, 128 and 256 steps. The default is 20 independent replications per grid point and 20,000 valuation paths per replication.

## Estimators and uncertainty

Let P(j,n) be the price estimate from independent replication j with n time steps, and let P* be the high-precision Fourier reference.

The estimated grid-specific bias is

    b_hat(n) = mean_j(P(j,n)) - P*.

Its replication-based standard error is

    SE(b_hat(n)) = sample_sd_j(P(j,n)) / sqrt(R).

The reported t interval for b_hat(n) measures Monte Carlo uncertainty in the estimated bias across independent replications. It does not include or eliminate the bias itself.

Each individual QE-M replication also reports its own Student-t interval. That interval is conditional on the chosen time grid and realized pilot-estimated control-variate coefficient; it excludes pilot-beta estimation uncertainty, discretization bias, parameter uncertainty and model risk. Independent replication dispersion captures the variation from re-estimating beta in each pilot.

The replication RMSE is

    RMSE(n) = sqrt(mean_j((P(j,n) - P*)^2)).

It is decomposed exactly, up to floating-point rounding, as

    RMSE(n)^2 = b_hat(n)^2 + mean_j((P(j,n) - mean_j(P(j,n)))^2).

The second term is the empirical within-grid dispersion of replication estimates. It is a diagnostic, not a pure asymptotic variance estimator.

The report also compares the empirical standard error of the replication mean with the standard error predicted by aggregating each run's reported standard error. Agreement is a useful implementation diagnostic; disagreement can indicate underestimated within-run uncertainty, too few replications, or non-normal finite-sample behavior. Interval coverage is reported as a success count and a two-sided 95% Wilson score interval; a small replication count produces a correspondingly wide coverage interval.

## Why this is stronger than the original convergence table

The previous benchmark changed the time grid and seed once per grid point. That produced a useful exploratory table, but one price difference per grid point could not reliably distinguish discretization bias from random Monte Carlo variation.

This study uses independent replications at every grid point and reports:

- mean price and estimated bias versus the independent reference;
- a replication-based standard error and t interval for that bias;
- mean and RMS within-run standard errors;
- empirical versus predicted standard error of the replication mean;
- RMSE and its bias/dispersion decomposition;
- empirical coverage of individual run-level intervals, with a Wilson interval to expose finite-replication uncertainty;
- discounted-stock martingale error for each replication.

No monotone convergence claim is made merely because a finite set of estimates happens to move toward the reference. Bias estimates must be interpreted relative to their replication uncertainty.

## Reproduction

From the repository root:

~~~bash
python scripts/run_heston_qem_replicated_convergence.py \
  --paths 20000 \
  --pilot-paths 2048 \
  --replicates 20 \
  --steps 8 16 32 64 128 256 \
  --seed 20261208 \
  --output reports/generated/heston_qem_replicated_convergence.json
~~~

The script reads tests/fixtures/heston_fourier_reference.json; it does not regenerate the reference or depend on mpmath at runtime. Every replication seed and its principal diagnostics are included in the output JSON.

A fast CI smoke run uses fewer paths, replications and time steps. It checks report structure and finite numerical outputs; it is not a statistically powered convergence study.

## Interpretation limits

- The parameters and option cases are synthetic.
- The Fourier reference is independent of the production QE-M simulation but shares the Heston model assumptions.
- Replication-based bias intervals are approximate t intervals and can be unstable with too few replications.
- Run-level standard errors rely on the estimator's sampling assumptions; empirical coverage should be assessed with materially more replications than the CI smoke configuration.
- The independent pilot adds computational cost but avoids estimating the control-variate coefficient on the valuation sample.
- The study does not include Heston calibration uncertainty, market-data uncertainty, model risk, jumps, stochastic rates, or discretization of a calibrated surface.
- The experiment does not establish weak order by itself. A convergence-rate claim requires a sufficiently wide stable asymptotic regime, adequate replication precision, and sensitivity analysis to path count and parameter regime.

## Evidence status

This study adds a reproducible framework for separating sampling error and time-grid effects. The full default experiment must be run and its output inspected before asserting a numerical convergence order or a production-grade error bound.
