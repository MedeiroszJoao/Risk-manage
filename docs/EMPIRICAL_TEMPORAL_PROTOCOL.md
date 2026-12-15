# Temporal calibration and practical identification — frozen exploratory extension

Parent: PR #15, commit 8dc8b4e417dcab31c22e8883b3c710b74fcff787. Existing final period was examined in PR15:
this is a new exploratory protocol on the same sample, not a virgin test or
confirmatory out-of-sample study. No trading strategy or physical-measure
forecast is claimed. Source: HistoricalData.net, https://historicaldata.net/samples.html.
Private panels and daily model results remain local.

## Method frozen before execution

For x=(log v0, log kappa, log theta, log xi, atanh rho), minimize mean
soft-L1 price loss on PR15 training quotes, plus
lambda/2 * ||W(x-x_previous)||^2, W=diag(.25,1,1,1,1). (The first
day has no penalty.) Use the same natural parameter box as PR15. The variance
state is penalized less strongly than structural parameters. Candidate lambda
=0,1,10,100 fixed before execution. Two starts, analytic Jacobian, trust-region
least squares on an exactly equivalent pseudo-residual; no stochastic model
for parameter evolution is assumed.

Analytic differentiation of the stable affine representation and Lewis
quadrature in log/Fisher coordinates, checked against central differences
for three parameter regimes. This is direct calculus, not a claim of new
Heston gradients. Every fit is checked against refined Fourier grid at .02
half-spread units; no certified integration bound.

The first 76 dates develop all candidate recursive states, the next 25 evaluate
every candidate's one-session-ahead price forecast on the fixed PR15 holdout
quotes, selecting minimum **mean daily spread RMSE** (ties prefer smaller lambda).
Only selected lambda and lambda=0 run on the final 26 dates, with fixed rule and
no retuning. Each day predict before fitting, then update using only that day's
training quotes. No observed target-day price, spot, discount or forward enters
strict forecast construction. It freezes all five previously calibrated
parameters and previous spot, interpolates previous day's rates and implied
carry to the known target maturities. Target contract availability, moneyness
grid and scoring spreads are selected ex post; not a tradable strategy or
fully prospective universe. A secondary conditional reprice uses current
forwards and discounts, isolating part of surface drift. Same-day reserved
quote evaluation is separate. The forecast concerns risk-neutral pricing
with persistence of inputs, not the physical dynamics of underlying returns.

Report price and spread RMSE, bid-ask hit, mean daily RMSE, paired descriptive
block bootstrap (5/10 days, 2000 reps), and median absolute natural-coordinate
daily parameter movement. Do not infer independent quote Gaussian errors.
Three fixed final dates (indices 101,114,126 zero-based): profile mean soft-L1
training loss for Feller .25,.35,.45,.5,.6,2/3,.8,1,1.25,1.5, optimizing other
four parameters subject to box constraints using SLSQP and analytic gradient.
Compare held-out price errors, not likelihood-ratio confidence regions.
No p-values or profile confidence intervals: quote dependence and unknown
noise law invalidate naive likelihood interpretation. Profiles use final
dates only as descriptive diagnostics, never for tuning lambda.

## Reproduction

    python -m riskmanage.empirical_temporal --panels reports/generated/empirical/panels_PRIVATE.json --out reports/generated/empirical/temporal

References: Cui, del Baño Rollin & Germano (2017), *Full and fast calibration
of the Heston stochastic volatility model*, EJOR 263(2), 625–638,
https://arxiv.org/abs/1511.08718; Guillaume & Schoutens (2010), *Model and
calibration risks for the Heston model*,
https://research.tue.nl/p/en/research-outputs/model-and-calibration-risks-for-the-heston-model;
*Regularization effect on model calibration*, Journal of Risk,
https://www.risk.net/journal-of-risk/7922226/regularization-effect-on-model-calibration.
Regularization trades fit against stability; predictive benefit is empirical,
not guaranteed. No new prior-art claim.
