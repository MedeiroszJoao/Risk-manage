# Restricted physical-measure proxy and empirical index-hedge protocol

Status: exploratory; protocol frozen before execution. Parent PR16.
Source: HistoricalData.net, July–December 2022 options sample. Data are licensed
and remain local. This is the same examined sample, not a new confirmatory test.

## Restricted P/Q experiment

Estimate constant Q structural parameters (kappa_Q, theta_Q, xi, rho) and
one separate latent-state proxy per development date (76 days), from the
existing training option panels only. Equal-date mean soft-L1 normalized
price residuals, original box bounds, two fixed starts from development
daily fits and default structural parameters, sparse analytic Jacobian.
For later dates freeze structural Q estimates; extract a scalar variance
proxy from each day's training quotes only. Compare same-day holdout
spread MSE to free daily calibration, and verify refined quadrature.

Under the restricted affine variance risk loading lambda_v sqrt(V),
with dW_Q=dW_P+lambda_v sqrt(V)dt, impose a=kappa_Q theta_Q=kappa_P theta_P
and common xi. Then kappa_Q=kappa_P+xi lambda_v. This imposes a common
Feller index and is a modeling restriction, not a finding. Estimate kappa_P
on the 75 development transitions by exact noncentral chi-square CIR
transition *proxy likelihood*, holding a, xi fixed, range [.05,30].
The extracted states are not observed V; treating them as exact is
an errors-in-variables approximation. This is NOT joint P/Q likelihood,
a consistent estimator under arbitrary measurement error, or identification
of a true risk premium. No physical equity drift or correlated return
likelihood is estimated. Report profile losses, boundary hits, 256 oracle
parametric paths with same time gaps conditional on fitted parameters,
and corresponding quantiles. Oracle bootstrap omits state extraction and
Q uncertainty, is not a CI for observed-data latent inference.
Frozen estimates evaluated on next-session integrated variance forecasts
using previous extracted state; compare Q dynamics, persistence, EWMA(.94).
Squared log return is a noisy proxy for integrated variance, not realized
intraday variance; QLIKE log(pred)+r^2/pred, calendar-day ACT/365, no
return-drift correction. Model-implied 30-day annualized variance risk
premium = (E_Q integral V - E_P integral V)/(30/365), not model-free
variance swap premium or traded return. Report conditional aggregate only.

## Hedge experiment

At initiation use PR15 holdout contracts (predefined before next CSV),
previous daily unconstrained Q fit from PR16 lambda=0, and prior option
mid-implied Black volatility (known at initiation). Match against FULL next
day archive by contract identifier, require valid bid/ask and underlying
close, same SPXW European PM, exclude expiry on/before target. Do not select
on next day's moneyness/volume/spread threshold; report missing matches.
Use target date to assign split, development outcomes only to estimate
one constant empirical coefficient beta. No validation/test refitting.
Compare unhedged, Black delta, Heston partial delta, Heston instantaneous
minimum-variance delta = C_S+rho xi C_v/S, and Black delta plus
beta*Black_vega/S. Fit beta by equal-day squared P&L loss in development.
Heston delta is central log-spot difference holding carry and variance
constant; C_v from analytic log-v derivative divided by v.
Long option, short synthetic index exposure:
X=S1-S0+S0(expm1(q dt)-expm1(r dt)); Y=C1-C0 exp(r dt); error=Y-delta X.
Use r and inferred dividend yield q=r-log(F/S)/T at initiation for carry.
Also subtract round-trip option half-spread cost, no underlying cost.
Index is not directly tradable; these are indicative EOD index-proxy
hedging diagnostics, not executable P&L, actual dividend/funding cash
flows, or futures/ETF replication. Unknown quote synchrony and unobserved
basis are major limitations. All methods evaluated on same matched
contracts. Report pooled and equal-day RMSE, mean and SD, descriptive
5/10-day circular block bootstrap intervals for daily MSE differences
vs Black. Cross-sectional dependence and short horizon preclude strong
inference. No claim of optimal policy or investment advice.

References: Ait-Sahalia and Kimmel, Maximum likelihood estimation of
stochastic volatility models (2007), https://www.nber.org/papers/w10579;
Chernov and Ghysels (2000), https://doi.org/10.1016/S0304-405X(00)00046-5;
Broadie, Chernov and Johannes (2007), https://doi.org/10.1111/j.1540-6261.2007.01241.x;
Hull and White (2017), https://doi.org/10.1016/j.jbankfin.2017.05.006.
These motivate joint latent inference and minimum variance hedging,
not equivalence of our restricted proxy procedure with their estimators.
Cboe index settlement and non-tradability: https://optionsfacts.cboe.com/.

Run locally with pinned environment:
    python -m riskmanage.empirical_physical --panels reports/generated/empirical/panels_PRIVATE.json --temporal reports/generated/empirical/temporal/temporal_PRIVATE.json --archive ~/Downloads/options_sample_2022H2.zip --out reports/generated/empirical/physical

Publish only aggregate statistics, no quote-level/state paths.
