# Heston QE-M replicated convergence — numerical results (2026-12-08)

## Executive result

Two independent replicated studies were run against the committed 50-decimal-digit Heston Fourier reference fixture. Across both Feller regimes and all six tested time grids, the 95% replication-based confidence intervals for the mean QE-M price bias include zero. This is **not proof that discretization bias is zero**. It means the bias was not statistically resolved at the Monte Carlo precision used in these experiments.

The observed RMSE is not monotone in the time-step count. Therefore, these experiments do not support an empirical weak-convergence order claim.

## Reference and model cases

Both studies use the same ATM European call reference:

- Spot and strike: 100
- Maturity: 0.5 years
- Risk-free rate: 3%; dividend yield: 1%
- Feller-satisfied regime: Feller ratio 3.20; high-precision call reference 6.2505213809733312
- Feller-violating regime: Feller ratio 0.48; high-precision call reference 5.6768460211254591

The price reference comes from the independently implemented high-precision Lewis inversion in [heston_fourier_reference.json](../tests/fixtures/heston_fourier_reference.json). The production Fourier price differs from that reference by approximately 3.64e-14 in the Feller-satisfied case and 2.58e-14 in the Feller-violating case.

## Study A — larger path count per replication

Configuration:

- 20 independent replications per parameter/grid point
- 20,000 valuation paths and 2,048 independent pilot paths per replication
- Time steps: 8, 16, 32, 64, 128, 256
- Two Feller regimes; 12 grid points in total
- Seed root: 20261208

All 12 95% t intervals for the estimated mean bias included zero. Coverage of the individual 95% run intervals ranged from 85% to 100%, but 20 replications produce wide Wilson intervals; this first study is treated as a preliminary replication check, not a reliable coverage calibration.

Run: [GitHub Actions research run #1](https://github.com/MedeiroszJoao/Risk-manage/actions/runs/47975118343)

Artifact SHA-256: `ebd4fcf44c129c0287f1fe7b4760528bbe8a9d39440a97df646279df3906e183`

## Study B — higher replication count

Configuration:

- 100 independent replications per parameter/grid point
- 5,000 valuation paths and 512 independent pilot paths per replication
- Time steps: 8, 16, 32, 64, 128, 256
- Two Feller regimes; 12 grid points and 1,200 independent replication-level estimates
- 6,000,000 valuation paths in total
- Seed root: 20261209
- 64-bit replication seeds derived from independent SeedSequence child streams

### Feller-satisfied regime

| Steps | Mean bias | SE of bias | 95% t interval for bias | RMSE | Run-interval coverage | 95% Wilson interval |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | +0.00596 | 0.00746 | [-0.00883, +0.02076] | 0.07443 | 96/100 (96%) | [0.902, 0.984] |
| 16 | -0.00222 | 0.00848 | [-0.01905, +0.01461] | 0.08443 | 94/100 (94%) | [0.875, 0.972] |
| 32 | -0.00473 | 0.00854 | [-0.02168, +0.01222] | 0.08512 | 93/100 (93%) | [0.863, 0.966] |
| 64 | -0.00269 | 0.00841 | [-0.01938, +0.01400] | 0.08373 | 93/100 (93%) | [0.863, 0.966] |
| 128 | -0.00468 | 0.00864 | [-0.02182, +0.01247] | 0.08608 | 96/100 (96%) | [0.902, 0.984] |
| 256 | +0.00052 | 0.00833 | [-0.01602, +0.01705] | 0.08291 | 97/100 (97%) | [0.915, 0.990] |

### Feller-violating regime

| Steps | Mean bias | SE of bias | 95% t interval for bias | RMSE | Run-interval coverage | 95% Wilson interval |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | +0.01055 | 0.00571 | [-0.00077, +0.02188] | 0.05775 | 96/100 (96%) | [0.902, 0.984] |
| 16 | +0.00043 | 0.00547 | [-0.01042, +0.01128] | 0.05442 | 97/100 (97%) | [0.915, 0.990] |
| 32 | +0.00188 | 0.00549 | [-0.00901, +0.01278] | 0.05467 | 97/100 (97%) | [0.915, 0.990] |
| 64 | +0.00105 | 0.00573 | [-0.01031, +0.01241] | 0.05698 | 97/100 (97%) | [0.915, 0.990] |
| 128 | +0.00047 | 0.00547 | [-0.01038, +0.01131] | 0.05439 | 95/100 (95%) | [0.888, 0.978] |
| 256 | +0.00717 | 0.00629 | [-0.00530, +0.01965] | 0.06296 | 94/100 (94%) | [0.875, 0.972] |

Run: [GitHub Actions 100-replication study](https://github.com/MedeiroszJoao/Risk-manage/actions/runs/47975642447)

Artifact SHA-256: `3a72f8237cbfabf6ddef1e319c896c7222ca48b58874cf50195b0ab0198693a4`

## Diagnostics

Across the 100-replication study:

- All 12 replication-based 95% bias intervals include zero.
- Individual 95% run-interval coverage ranges from 93% to 97%; every Wilson interval includes the nominal 95% coverage.
- The empirical standard error of the replication mean divided by the within-run-SE-based prediction ranges from 0.913 to 1.088. This is good agreement for the tested synthetic cases.
- The maximum absolute mean discounted-stock martingale relative error is 2.31e-4 (0.0231%).
- The maximum absolute estimated mean bias is approximately 0.0106 option-price units.
- The RMSE does not decline monotonically as the time step is refined.

The 20-replication and 100-replication studies are independent. Their bias estimates are broadly consistent relative to their combined replication uncertainty; the results do not show a stable monotone bias pattern.

## Interpretation

The evidence supports the following limited statements:

1. The production Fourier prices agree with the independent high-precision reference to near double-precision numerical limits for these cases.
2. QE-M run-level uncertainty estimates are broadly consistent with independent replication dispersion.
3. The tested QE-M price biases are not statistically distinguishable from zero at the available replication precision.
4. These results do not establish zero bias, a weak order, strong convergence, or a general error bound.

The next numerical step is not to declare convergence. It is to increase precision where the estimated bias is small relative to sampling error, assess sensitivity to the pilot size and variance-reduction coefficient, and then design a convergence-rate analysis with an adequately resolved bias signal.

## Scope limits

The parameter sets and option cases are synthetic. The Fourier reference and QE-M simulation share the Heston model assumptions; this is an independent numerical-method comparison, not independent model validation. The studies exclude market quote calibration, parameter uncertainty, model risk, market-data uncertainty, transaction costs, and model misspecification. The t and Wilson intervals are pointwise by parameter/grid combination; no family-wise multiple-comparison adjustment is applied.
