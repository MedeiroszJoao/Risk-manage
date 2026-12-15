# Empirical calibration protocol — SPXW EOD, 2022 H2

Status: exploratory empirical research, not regulatory or production validation.
Data: HistoricalData.net, https://historicaldata.net/samples.html, user-held free sample.
Do not redistribute ZIP, panels, daily parameters or quote-level outputs. The source
license permits research and non-reconstructive aggregate statistics with attribution.
The implementation verifies ZIP file set, CSV schema, dates, row counts, byte sizes
and SHA-256 against the embedded manifest; this proves package integrity, not independent
market accuracy. No quote-time field is available in the 2022 archive; simultaneity,
staleness and executable NBBO cannot be established. Source README and manifest describe
seven Treasury par-yield tenors; rates are linearly interpolated and treated as continuous
zero-rate proxies (not bootstrapped curves). Rate carry-forward is recorded. See
https://historicaldata.net/methodology.html and
https://www.cboe.com/tradable-products/sp-500/spx-options/spx-specifications/.

## Fixed initial design

Primary sample: SPXW PM European only (no American SPY or AM-settled SPX mixing).
14–365 calendar days, ACT/365, strictly positive bid, ask >= bid, mid >= 1 index point,
relative spread <=30%, positive sizes if provided. No use of vendor IV or Greeks as truth.
Each expiry reserves the nine closest paired call/put strikes within +/-8% log spot
(minimum five) solely for forward inference: median K+(Cmid-Pmid)/D, with >=55% of
parity intervals covering the estimate, plausible forward range [.8,1.2] spot. This is
not an independently bootstrapped discount curve. Reference strikes excluded from fit
and scoring. No claim of no static arbitrage for observed mid quotes; report raw
monotonicity and convexity violation counts. Select OTM options within +/- .25 log
forward moneyness and deterministic nearest grid at .03 increments; minimum nine
selected quotes and three each wing. Choose expiry closest to fixed targets
21,35,60,90,120,180,270,365 days with tolerance max(10,30% target) and at least four
expiries per day. Interior expiry holdout (middle selected expiry), every fourth
selected strike offset two as strike holdout in remaining expiries. All parity forwards
are observable nuisance inputs even for held-out expiries; claims are conditional.
Dates split by original manifest order: first 76 development, next 25 validation,
last 26 test. No tuning after results; this is a fixed exploratory protocol, not
externally preregistered or a blinded test. Prior-day frozen parameters repriced with
current-day reference forwards: conditional next observed surface, not unconditional
forecast, no claim about self-financing trading performance. Failures are reported;
only valid fits enter model-specific metrics, so matched sample comparisons require
common-day checks. No claim of sampling independence across daily quotes.

## Models and validation

Unit-forward Heston characteristic function in Lewis inversion with expiry-specific
discount/forward. Composite Gauss-Legendre 24 nodes per panel, final 48-node and longer
cutoff checks, escalation to 72 nodes if difference exceeds .02 half-spread units.
Adaptive production Lewis pricer spot-check on first eligible day of each chronological
split, each expiry and first/middle/last strike. Refinement is not a rigorous bound.
Soft-L1 residual in price / max(half-spread,.25). Both Heston variants share natural
parameter bounds; constrained xi in [.01,min(4,sqrt(2*kappa*theta))] through an interval
coordinate. Fixed start and prior valid estimate or second fixed start; 60 max
evaluations/start. Fits require optimizer success and numerical checks. SVD of raw
price residual sensitivity in log/Fisher coordinates, not parameter confidence.
Black term baseline and sufficient-region power-law SSVI: only training strike IVs
from independent Black inversion, interpolated ATM total variance, equal-expiry
isotonic projection, time interpolation across training maturities. SSVI fit on
training prices, same robust loss. Static certificate conditional on constructed
term structure. Benchmark not an independent dynamic model. IV RMSE in volatility
percentage points, report count of valid IV inversions, monetary price index points,
spread-unit RMSE and bid-ask hit ratios. No spread-as-Gaussian-standard-deviation claim.

## Run

    python -m riskmanage.empirical_data --archive ~/Downloads/options_sample_2022H2.zip --out reports/generated/empirical
    python -m riskmanage.empirical_calibration --panels reports/generated/empirical/panels_PRIVATE.json --out reports/generated/empirical

Both outputs are local; generated reports are gitignored. Any published results must
be non-reconstructive aggregate summaries. This stage does not establish empirical
hedging or P-measure forecasts, uncertainty intervals, full historical coverage,
FRTB compliance or market-tested QE-M bias correction. Independent comparison of
the asymptotic QE-M predictions at calibrated parameters is a follow-on gate.

## Additional diagnostics (exploratory, after primary protocol freeze)

The diagnostics module compares matched dates and equal-day losses, using a
2000-replicate circular moving-block bootstrap at block lengths 5 and 10.
These intervals are descriptive (particularly with only 26 test dates), not
independent quote-level inference or multiplicity-adjusted confirmation.
Finite-grid vertical and butterfly feasibility is an LP on the **selected**
bid-ask intervals after parity conversion, not proof of executable market
arbitrage or full calendar feasibility. Dense eligible mid-quote slopes are
reported separately. Sensitivity removes each training expiry in turn on the
first, middle and last test dates. This is a robustness diagnostic, not a
confidence set for the parameter vector.

The QE bridge diagnostic uses those same three dates, two distinct maturities
nearest 35 and 180 days, and the selected quote closest to the inferred ATM.
It uses 16 independent 4096-point Sobol scrambles at nested grids 8, 32, 128,
analytical conditioning of the stock innovation, and the production adaptive
Fourier reference under the same calibrated parameters. For puts, conditional
put-call parity is applied before averaging. Student-t intervals with a
Bonferroni reserve for 18 cells quantify nominal randomization uncertainty;
finite digital implementation bias and quadrature error are not certified.
The comparison is separate from Fourier-to-market model residuals. The
diagnostic does not estimate asymptotic order or validate a weak-bias correction.

    python -m riskmanage.empirical_diagnostics --panels reports/generated/empirical/panels_PRIVATE.json --daily reports/generated/empirical/daily_PRIVATE.json --out reports/generated/empirical

The first three development sessions were a smoke run only. No numerical
threshold or model-selection rule was changed in response to that smoke run.
Primary execution and final-code replay are documented separately. The only
subsequent change to the primary code separates prior-day repricing failures
from same-day calibration failures; neither execution encountered failures.
No new model was selected using the final block. All same-day holdouts are
conditional on same-day parity forwards and daily training quotes, so they are
not a prospective chronological forecast test.
