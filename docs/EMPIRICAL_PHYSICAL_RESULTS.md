# Restricted P/Q proxy inference and empirical hedge diagnostics

**EXPLORATORY_PHYSICAL_AND_HEDGE_CHARACTERIZATION.** Same previously examined
HistoricalData.net July–December 2022 archive, not a new confirmatory sample.
[Protocol](EMPIRICAL_PHYSICAL_PROTOCOL.md); [aggregates](../reports/empirical/physical/).
Licensed quotes, daily states and fits stay local.

## Common Q and conditional P inference

Common Q structure and separate variance proxy for 76 development sessions
estimated from training quotes only. Both optimization starts converged;
no active bounds; cost difference 1.4e-10. Maximum refined-grid price
discrepancy 9.71e-9 half-spread units (not a certified bound).
Freeze Q structure on later dates and extract v0 from daily training quotes.

| Parameter | Q | P proxy |
|---|---:|---:|
| kappa | 2.36863507 | 2.52320301 |
| theta | 0.08747929 | 0.08212043 |
| xi | 0.92601905 | common by assumption |
| Feller | 0.48327415 | common by assumption |

With a common intercept a=kappa*theta and dW_Q=dW_P+lambda_v sqrt(V)dt,
kappa_Q=kappa_P+xi lambda_v. Conditional lambda_v estimate
-0.16691658 is NOT an identified risk
premium. Only 75 transitions over .298630 years. Proxy log likelihood
gain versus kappa_P=kappa_Q: .000253243. 256 oracle parametric paths,
68 estimates at bounds [.05,30]; kappa quantiles [.05,5.24748,30].
These are conditional simulation diagnostics, not latent-state confidence
intervals. No joint return-option likelihood, equity drift estimate or
measurement-error model. Q structural and state uncertainty omitted.

## Conditional information diagnostic

For truly observed continuous V with fixed known a, xi and v0, the score
for kappa is -integral sqrt(V)/xi dW. Under regularity and valid likelihood
differentiation, Ito isometry yields I=E[integral V dt]/xi^2.
Cramer-Rao SD lower bound for regular unbiased estimators: 1/sqrt(I).
Under admissible equivalent measures, Girsanov gives conditional
KL(P_k||P_kQ)=(k-kQ)^2 I/2. Pinsker TV <= sqrt(KL/2); equal-prior
simple-hypothesis minimum error (1-TV)/2. Classical inequalities,
not new theory. At the fitted proxy values, treating initial state
and other coefficients as known:
I=0.024744491,
SD lower bound 6.357125,
KL=0.000295588, TV <=
0.01215706, minimum error >=
0.49392147.
Counterfactual variance-path information only, not a bound for all
option or correlated-return data. Sign of lambda_v is not reliably identified.

## Specification and variance forecasting

| Split | Common Q holdout spread MSE | Free daily Q | Ratio |
|---|---:|---:|---:|
| development | 61.697999 | 42.859868 | 1.4395 |
| validation | 228.702857 | 34.137842 | 6.6994 |
| test | 202.516206 | 41.522254 | 4.8773 |

Common structure degrades holdout performance; not a formal rejection
test. Final median annualized 30-calendar-day Q-minus-P expected average
variance .000283864 is a model-implied quantity, not an observed variance
swap premium.

| Final method | Mean QLIKE | Integrated variance RMSE | Total forecast / squared returns |
|---|---:|---:|---:|
| p_proxy | -7.70232532 | 0.0002415538 | 1.167596 |
| q_proxy | -7.70228782 | 0.0002416076 | 1.168084 |
| state_persistence | -7.70268558 | 0.0002408539 | 1.160416 |
| ewma94 | -7.60641578 | 0.0003090742 | 1.914645 |

P and Q forecasts practically indistinguishable; state persistence
slightly lower QLIKE. No meaningful predictive gain established.
Squared daily log return is a noisy proxy, not intraday realized variance.
EWMA .94 fixed, not optimized. Need a longer untouched history,
adequate Q specification and joint latent observation model before
strong P/Q inference.

## Historical hedge

Select prior PR15 holdout contracts before next session; match FULL next
CSV, not next sparse selected panel. 126 session pairs; 5,115
contract-date observations, 3,075/1,065/975 across blocks. Independent
audit matched all identifiers, date, type, strike, expiration, European
PM settlement; no duplicates, zero bid/ask, invalid quotes or spot
disagreement beyond .01 index point. No claim of timestamp synchrony.

Under the model, instantaneous variance rate of long option short
underlying equals v[S^2(C_S-delta)^2+2rho xi S(C_S-delta)C_v+xi^2 C_v^2].
Its minimizer is delta=C_S+rho xi C_v/S. This is a local diffusion
result, not guaranteed optimal for finite-session observed P&L.
Empirical Black correction beta*vega/S fitted only on development:
beta=-0.0000716027037. Frozen later.

| Final method | Gross RMSE | Gross SD | Gross mean | Option-roundtrip-cost RMSE | Option-roundtrip-cost mean |
|---|---:|---:|---:|---:|---:|
| unhedged | 11.048556 | 11.050142 | -0.300333 | 11.165678 | -1.212406 |
| bs | 2.657554 | 2.623242 | -0.433879 | 3.405281 | -1.345952 |
| heston | 3.519310 | 3.517950 | -0.149204 | 3.889311 | -1.061278 |
| mv | 4.098476 | 4.011901 | -0.847740 | 4.787102 | -1.759813 |
| empirical_bs | 2.657609 | 2.623288 | -0.433937 | 3.405381 | -1.346010 |

Black practitioner delta using each initiation quote's implied
volatility has lowest final RMSE among tested rules. Heston partial
delta lower pooled RMSE on validation than Black, so no universal
ordering. Different information sets are intentional: Black uses
the initiation quote; Heston uses training-surface calibration.
Paired equal-day MSE differences vs Black, final:
- heston: 5.375741; 5-day block interval [1.402603, 9.619742], 10-day [1.468062, 9.556441].
- mv: 9.793525; 5-day block interval [3.459562, 19.751579], 10-day [3.608576, 18.619951].
- empirical_bs: 0.000296; 5-day block interval [-0.000570, 0.001481], 10-day [-0.000582, 0.001446].

Descriptive intervals, not confirmatory tests: 26 dates, dependent
quotes, previously examined period. Index is not tradeable; carry and
funding proxies, indicative option roundtrip costs only; no actual
dividends, hedge execution, futures basis, margin or synchronized quotes.
Not executable P&L, not a universal policy.

## Reproduction and remaining gates

Primary process completed on Mac in 129.72s including setup, at a40564e.
Additional information calculation and independent contract audit at
a93d05c. All 17 empirical tests and Ruff passed; PR16 CI success.
No independent full replay. See evidence manifest for local hashes.
Run protocol command (now writes information_summary.json), then:
    python scripts/audit_empirical_hedge_matches.py --panels reports/generated/empirical/panels_PRIVATE.json --archive ~/Downloads/options_sample_2022H2.zip --out reports/generated/empirical/physical/hedge_match_audit.json

Joint latent P/Q inference, statistically identified risk premia,
longer new sample, observed realized variance, tradable synchronized
hedge instruments and risk/ES uncertainty propagation remain open.
Do not treat 26 days as tail validation. Production QE and proofs unchanged.
