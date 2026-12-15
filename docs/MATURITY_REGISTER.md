# Maturity, scope and evidence register

**Last reviewed:** 2026-12-08  
**Purpose:** prevent implemented code, synthetic reproduction, empirical evidence and regulatory validation from being conflated.

## Project identity

RISK-MANAGE is a quantitative-finance research prototype for market-risk measurement, P&L explain and model-risk diagnostics. It is not a bank risk platform, an approved internal model, a production valuation library or a regulatory capital calculator.

## Evidence states

| State | Meaning in this repository |
|---|---|
| Implemented | Code exists and is reachable from a documented entry point. |
| Unit-tested | Relevant automated tests pass; this does not establish market validity. |
| Analytically benchmarked | Compared with an analytic identity, special case or separately derived reference. |
| Synthetic reproduction | Reproduced using generated data with known parameters. |
| Public-data ingestion verified | Download/parse/provenance pipeline executed against the named public source. |
| Empirically validated | Tested on independent observed instrument/portfolio data with point-in-time controls and an untouched holdout. |
| Regulatory assessment | Checked against the current applicable standard, complete data/evidence and independent model governance. |

These states are not interchangeable. A test of a synthetic model is not an empirical backtest. A public closing price is not an actual trading book or an RFET-qualified observation.

## Component maturity

| Component | Implemented | Independent / analytical evidence | Empirical status | Regulatory status |
|---|---|---|---|---|
| Historical VaR / ES | Yes | Quantile convention and boundary-mass/property tests | No independent trading portfolio | Not assessed |
| Rolling historical VaR | Yes | No-lookahead and quantile-convention tests | No held-out desk forecasts | Not assessed |
| Kupiec / Christoffersen | Yes | Likelihood-ratio tests and edge cases; degenerate samples return not-estimable | HPL-only diagnostic | Incomplete without APL |
| PLA | Yes | Spearman / empirical CDF checks and undefined-correlation handling | Hypothetical HPL / RTPL only | Not a regulatory desk PLA |
| Black–Scholes / GK / Black-76 | Yes | Analytic properties and selected cross-checks | No timestamped real option chain | Not production |
| Heston Fourier | Yes | Characteristic-function normalization, martingale forward, deterministic-variance Black–Scholes limit, parity and bounds; independent 50-digit Riccati-ODE references on real and Lewis contours | No live quotes | Not calibrated to market |
| Heston QE-M | Yes | Conditional moment / martingale diagnostics; replicated Fourier-reference comparison over 8–256 steps in Feller-satisfied and Feller-violating regimes | Synthetic parameters only; 20×20,000 and 100×5,000 replicated studies found no statistically resolved bias; no weak order or general error bound established | Not assessed |
| SSVI | Yes | Static-arbitrage sufficient-region checks and synthetic parameter/price recovery | No real option chain or stale/bid-ask governance | Not assessed |
| POT-GPD | Yes | Synthetic known-GPD recovery, threshold grid and bootstrap diagnostics | No independent chronological financial loss series | Not assessed |
| Liquidity-adjusted ES | Research implementation | Position-level factor subsets, maturity capping, direct overlapping 10-day full revaluation, and separate daily-roll comparison | Synthetic/hypothetical positions; direct 10-day shock and daily-roll ES can differ for nonlinear options | Instrument/desk mapping, stress calibration and regulatory controls remain incomplete |
| Reduced-factor selection | Research implementation | Disjoint 250/250 holdout, conditional block bootstrap and repeated non-overlapping chronological folds | Factor selection and holdout ratios can vary materially by period; tail-estimation uncertainty remains high | IMA requirements not established |
| IMCC / NMRF primitives | Formula primitives | Unit examples only | The current book lacks credit-spread factors, and the stress-period / group-level reduced-factor procedures are not implemented | Not a regulatory calculation |
| Data ingestion | FRED/EIA pipelines and SEC N-PORT accession parser | Live FRED/EIA checks; N-PORT parser unit-tested against three position records transcribed from one official filing | Full quarterly N-PORT archive and complete filing not yet reconciled; no instrument-level return reconstruction | N-PORT holdings are not RFET evidence or bank desk positions |
| Portfolio / HPL / RTPL | Yes, hypothetical constant-maturity test books | P&L reconciliation; analytic Black–Scholes vanna benchmark; finite-difference bump convergence; diagonal-versus-full-Hessian comparison | No real bank desk positions or APL | `full_hessian` includes mixed derivatives across the declared desk factors; one-day time-market cross derivatives and factors absent from the declared desk basis remain excluded. Regulatory backtest/PLA is incomplete |

## Reproducibility and evidence infrastructure

| Component | Implementation | Mathematical / computational evidence | Empirical status | Regulatory status |
|---|---|---|---|---|
| Reproducibility / evidence | Implemented research infrastructure | Versioned manifests, SHA-256 bundle verification and SeedSequence stream metadata; CI lockfile validation pending first green run | Not a data-validity claim; N-PORT remains a fund disclosure snapshot | Not assessed |

The evidence layer records execution provenance and detects artifact mutation. It does not independently validate model assumptions, observed data, financial representativeness or regulatory compliance. See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for the claim taxonomy and reproduction protocol.

## Publicly disclosed fund-holdings track\n\nA first SEC N-PORT parsing path is implemented. Its test data contains three selected positions from one iShares Core S&P 500 ETF filing, not the complete holding set. The parser is not yet validated against an entire quarterly bulk archive or reconciled to every position in the original filing. The output is a point-in-time fund disclosure, not bank desk history, transactions or APL.\n\n## Critical omissions for a real desk-level validation

1. Actual P&L (APL), including the bank's treatment of fees, reserves, valuation adjustments, intraday P&L and other supervisory exclusions.
2. Actual historical positions and frozen forecasts / model versions with point-in-time market data and timestamps.
3. Full instrument identifiers, contract conventions, curves, volatility surfaces, calendars, corporate actions, futures rolls and basis.
4. Independent risk-factor mapping and source evidence for RFET, including third-party vendor audit and representativeness.
5. Complete MAR33 risk-factor liquidity-horizon mapping, IMCC-based stress-period selection, group-level reduced-factor assessment, all five broad risk classes and NMRF stress scenarios.
6. One-year APL/HPL desk-level backtesting and PLA, independent validation, governance, exception escalation, change control and supervisory requirements.

## Acceptance criteria before any stronger claim

- A clean environment can install a fully specified dependency set and reproduce all published outputs.
- Independent references or worked examples validate every pricing/risk formula claimed as verified.
- Forecasts use only information available at their decision timestamps; holdout periods are never used for model choice.
- Empirical evaluation uses observed, appropriately licensed data, with stable identifiers, point-in-time provenance and an untouched test period.
- HPL and APL are both available and reconciled for any claim of regulatory VaR backtesting.
- Desk-level HPL/RTPL, RFET, stress period, factor classes, liquidity horizons and NMRF evidence are checked against the applicable Basel standard.
- Every report carries a scope label and machine-readable provenance.

## Explicit conclusion

The codebase is a useful research implementation with tested numerical components and public-data ingestion. The latest validation hardening rejects mismatched pandas Series indexes in HPL/VaR and HPL/RTPL comparisons. The reduced-factor test now uses disjoint selection and holdout samples with conditional block-bootstrap uncertainty. It is **not** yet an empirically validated trading-risk engine and does **not** implement a complete FRTB IMA capital process. No current result supports a claim of bank-level performance, model approval or regulatory capital readiness.


## Independent maturity vector — 2026-12-08

The following is the current conservative assessment. This update advances the Heston Fourier/QE-M numerical and statistical evidence; other components retain their last documented maturity. `CI reproducible` means the configured automated suite and experiments ran successfully; it is not independent scientific or regulatory validation.

| Component | Implementation | Mathematical | Numerical | Statistical | Empirical | Independent evidence | Reproducibility | Research |
|---|---|---|---|---|---|---|---|---|
| Validation / backtesting | Implemented | Partially verified; sample semantics corrected | Tested | Tested with asymptotic/low-power limitations | HPL-only hypothetical diagnostics | No independent implementation benchmark yet | CI reproducible | Exploratory |
| Historical VaR / ES | Implemented | Convention and fractional boundary mass specified | Property/edge tests | No OOS forecast validation | No real desk book | Independent fractional-tail calculation in tests; external benchmark pending | CI reproducible | Comparative method work pending |
| Capital / IMCC | Implemented research primitives | Formula primitives tested; full process unverified | Unit-tested | One disjoint chronological 250/250 selection/holdout; conditional block-bootstrap sensitivity | Synthetic books | Basel MAR33 source traceability; worked-example comparison pending | CI reproducible | Exploratory |
| Heston Fourier / QE-M | Implemented | Analytic identities and limiting cases tested | 50-digit independent Riccati/Lewis references; replicated time-grid study with within-run and between-replication error accounting; no weak-order claim | Synthetic recovery and MC uncertainty only | No market quote validation | Independent high-precision numerical references; 100-rep QE-M study; pointwise bias intervals include zero | Python 3.11/3.12 CI; full-study artifacts retained | Comparative numerical validation |
| SSVI surface | Implemented | Sufficient static-arbitrage conditions implemented; broader proof scope limited | Synthetic recovery and dense checks | Calibration uncertainty not fully established | No real option chain | Published SSVI conditions documented; independent market benchmark pending | CI reproducible | Exploratory |
| Parameter / hedge uncertainty | Implemented | Conditional on selected model/noise assumptions; paired pathwise hedge comparison reports t and Wilson intervals | Simulation and bootstrap experiments | Paired Monte Carlo uncertainty conditional on scenario parameters; model/discretization uncertainty remains | Synthetic quotes and hypothetical hedge | Independent method comparison pending | CI reproducible | Comparative |
| POT-GPD tail risk | Implemented | GPD tail formulas implemented; threshold grid and non-extrapolation conditions tested | Synthetic recovery and threshold diagnostics | IID bootstrap is applied to independent terminal Monte Carlo path outcomes; historical time-series clustering is not validated | No chronological OOS financial loss validation | Known-GPD synthetic benchmark; external empirical benchmark pending | CI reproducible | Exploratory |
| Data ingestion | Implemented | Not a model dimension | Schema/hash and ingestion checks | Not applicable | Public FRED/EIA ingestion verified; N-PORT full archive incomplete | Official public-source provenance | CI reproducible | Research infrastructure |

### Current automated verification

- [Risk-engine CI](https://github.com/MedeiroszJoao/Risk-manage/actions/runs/45936170941): successful on Python 3.11 and 3.12 at commit `1f17c711`.
- Python 3.11: 317 tests passed; Ruff, deterministic case and all configured Heston experiments passed.
- Python 3.12: 317 tests passed; Ruff, deterministic case and all configured Heston experiments passed.
- The paired Heston hedge comparison is tested in both environments and included in the Heston hedge EVT artifact; the intervals are conditional on the synthetic path-generating scenario.
- [Live EIA ingestion workflow](https://github.com/MedeiroszJoao/Risk-manage/actions/runs/45936170954): successful.

This evidence does not change the empirical or regulatory limitations listed above.


## Audit baseline update — 2026-11-27

Use [TECHNICAL_AUDIT_REFRESH_2026-11-27.md](TECHNICAL_AUDIT_REFRESH_2026-11-27.md) as the current source-level audit baseline. The older [TECHNICAL_AUDIT_2026-11-27.md](TECHNICAL_AUDIT_2026-11-27.md) is historical and must not be read as the current code state. Its two P0 findings—class-level IMCC scaling and RFET assessment-date anchoring—are resolved in the current branch: class-level ratios are no longer floored, and RFET requires an explicit assessment date. The portfolio-wide IMCC floor remains because MAR33.6 requires it. The latest completed CI has 291 passing tests on Python 3.11 and 291 on Python 3.12; the Series index-alignment guard passed in that run. No maturity state is advanced by test count alone.


## Reduced-factor holdout remediation — 2026-11-26

The previous coverage routine evaluated the factor set on rolling windows that overlapped the factor-selection sample. That was in-sample and could not support an independent performance claim.

The earlier 60-endpoint rolling diagnostic was superseded: each trailing 250-observation ES window reused 190–249 observations from the selection sample, so it was not an independent holdout.

The current implementation now:
1. Selects and freezes the factor set on 250 daily observations.
2. Evaluates the frozen set once on the next 250 daily observations, with no shared daily observations between samples.
3. Builds overlapping ten-day loss aggregates separately inside each sample, yielding 241 ten-day observations in each sample.
4. Reports an unclassifiable result when full holdout ES is nonpositive or non-finite; it does not discard or replace the holdout.
5. Requires 500 observations for the 250 + 250 disjoint design.

This is an independent research holdout for one frozen selection, not supervisory approval. At 97.5%, the holdout ES tail has only about six nominal observations, and dependence-adjusted uncertainty analysis is still required. The test does not implement group-level factor selection across approved desks or by itself establish the Basel MAR33 75% requirement.


## Chronology control for reduced-factor holdout — 2026-11-26

Out-of-sample evaluation requires an explicit observation-date vector aligned one-to-one with the factor-loss arrays. Duplicate UTC calendar dates, missing timestamps, non-monotone dates and length mismatches are rejected. Selection and validation windows expose their actual first/last dates as well as positional indices. The integrated case pipeline supplies dates from the factor P&L table.


## RTPL cross-Greek remediation — 2026-11-26

The P&L layer now exposes three distinct model levels: first-order delta, diagonal second-order, and full market-factor Hessian. The legacy full_greeks label is a deprecated alias for diagonal_second_order and no longer misstates its mathematical scope.

The full_hessian mode adds mixed second derivatives by a central four-point stencil. A separate numerical benchmark compares the mixed spot/volatility derivative with the analytic Black-Scholes call vanna and verifies finite-difference convergence as bumps are reduced. The method revalues one-day aging separately and does not claim to include market-time mixed derivatives.


## Disjoint reduced-factor holdout — 2026-11-27

A second audit found that the former 60-endpoint rolling ES windows reused 190–249 observations from the factor-selection window. The endpoint dates were later, but the ES estimation samples overlapped the selection sample. That was a forward rolling stability diagnostic, not an independent holdout.

The current method requires 250 daily observations for selection and a separate 250 daily observations for evaluation. The factor set is frozen before the holdout begins. Ten-day overlapping losses are constructed separately inside each sample (241 observations per sample), so neither ten-day aggregate crosses the sample boundary.

This is still a descriptive holdout ratio. At 97.5%, its tail is based on roughly six ten-day observations; block-bootstrap confidence intervals and stability over multiple non-overlapping periods remain necessary before drawing inferential conclusions.


## Reduced-factor holdout uncertainty — 2026-11-27

The 250-observation disjoint holdout now includes a synchronized circular moving-block bootstrap on the 241 overlapping ten-day factor-loss vectors. All factor columns are resampled with the same block indices, preserving contemporaneous cross-factor dependence and local serial dependence. Percentile intervals are reported for block lengths 10, 20 and 40 ten-day observations, with seed and valid/failed replicate counts recorded.

**Evidence scope:** the intervals are conditional on the factor set selected before the holdout and on the single observed holdout. They do not incorporate factor-selection uncertainty, model uncertainty, market-data uncertainty or regime uncertainty. The roughly six nominal 97.5% tail observations remain a severe finite-sample limitation. The bootstrap is a sensitivity diagnostic, not regulatory validation or proof of statistical significance.



## Experiment evidence infrastructure — 2026-12-08

The reproducibility layer now has a reusable closed-bundle finalizer for individual experiment runners. It stages declared source artifacts into a new sibling directory, generates the existing schema-version-1 manifest and detached SHA-256, verifies every declared byte and rejects undeclared files/symlinks, and publishes the final directory only after verification.

The Heston Fourier / QE-M benchmark is the first integrated consumer. Its evidence bundle records the command, parsed run parameters, package/platform environment, Git/CI lineage, root seed metadata, synthetic-data classification and the report bytes. The report explicitly lists the 16 Monte Carlo call-level seeds (six pricing cases and ten time-step-convergence calls). Existing seed values and draws are preserved. CI validates and uploads the bundle on Python 3.11 and 3.12.

**Evidence boundary:** this establishes software-level artifact fixity and provenance for the configured benchmark run. It does not authenticate the publisher, validate the Heston model against market observations, establish empirical pricing accuracy or upgrade the model's statistical/regulatory maturity. The bundle is not digitally signed or stored in an immutable external archive. Other experiment runners have not yet been migrated to the shared bundler.

## 2026-12-14 • Heston numerical research update

This scoped assessment supersedes the earlier Heston rows for the cases below.
Other components retain their prior evidence. See the [manuscript](research/MANUSCRIPT.md)
and [reproduction record](research/RESEARCH_LIMITATIONS.md).

| Component | Demonstrated maturity | Boundary |
|---|---|---|
| Fourier / Riccati | Independent numerical cross-checks on six study scenarios, deterministic-limit regression and 50-digit fixture reconstruction | Sensitivity diagnostics, no certified quadrature bound |
| QE-M | Algebraic and numerical transition verification plus confirmatory paired bias intervals on 14 case/grid cells | Eight-step bias resolved in two ATM cases, no supported asymptotic order or pathwise rate |
| Randomized Sobol / bridge | Replicated empirical characterization on six budgets with 40 independent estimates per cell, explicit pilot and dimension costs | Finite-grid, finite-precision evidence, no universal efficiency result |
| Full truncation Euler | Comparative control in a six-case cross-section | No exact path benchmark |
| Evidence | Frozen protocol, SHA-256 bundles, replay commands, independent table checks and 451 passing local tests in the locked Python 3.12 environment | No external scientific replication or market validation |

## Advanced convergence • 2026-12-14

[Protocols, studies, scope and replay](advanced/README.md). These assessments
refer to the ideal or finite implementation explicitly distinguished in each paper.

| Finding | Classification | Scope |
|---|---|---|
| Conditional bridge variance × cost gain | STATISTICALLY_CONFIRMED | Two primary 4096-point comparisons, nominal two-comparison bootstrap procedure |
| Sampling powers and coverage | EMPIRICALLY_CHARACTERIZED | Six finite budgets, outer coverage experiment at two levels |
| Universal control efficiency | INCONCLUSIVE | Retraining costs and coefficient instability |
| Weak O(h²) upper bound | INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW | Internal derivation, ideal fixed bounded joint Fourier–Laplace modes only |
| Operator refinement | NUMERICALLY_VERIFIED | Synthetic cases, sensitivity rather than certified enclosure |
| Call and digital exponents | EMPIRICALLY_CHARACTERIZED | Final four grids through 64 steps |
| Full weak expansion for nonsmooth payoffs | OPEN_RESEARCH_PROBLEM | No integrable frequency-uniform remainder established |
| Same-driver L² grid convergence with logarithmic upper bound | INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW | Internal appendix argument for ideal variance, log spot and integrated variance with fixed positive CIR coefficients |
| Algebraic strong order | INCONCLUSIVE | All ten terminal variance fits fail reference stability |
| Interpretation of fitted exponents as reference-independent | CONTRADICTED | Numerical family and refinement changes |
| Joint precision planning | FORMAL_DERIVATION | Empirical projections, no certified tolerance guarantee |

## QE-M asymptotic audit • 2026-12-15

The [claim register](asymptotics/ORIGINALITY_AND_LIMITATIONS.md) supersedes the
previous open status of the leading expansion and algebraic bounds within
its specified ideal regimes. All proofs remain
**INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW**.

| Result | Disposition |
|---|---|
| Signed weak coefficient, positive initial variance European inversion, fractional dimension-one example | POTENTIALLY_ORIGINAL |
| Affine transforms, semigroup regularity and information lower bounds | PRIOR_ART_IDENTIFIED |
| Universal cubic correction | REFUTED |
| Strong grid bounds for positive Feller index, sharp joint RMS order one-half for index above three and positive start | INDEPENDENT_DERIVATION |
| Sharp variance rate in all regimes and full Fourier certification | OPEN_RESEARCH_PROBLEM |
| Finite-grid deterministic comparisons and enclosed safe Laplace biases | NUMERICALLY_VERIFIED |


## 2026-12-15 — empirical SPXW calibration
See [results](EMPIRICAL_CALIBRATION_RESULTS.md) and [protocol](EMPIRICAL_CALIBRATION_PROTOCOL.md).
An initial empirical historical EOD study now supersedes the earlier
synthetic-only calibration statement in its **specific** scope: HistoricalData.net
2022 H2 SPXW European PM, 127 sessions, 14,820 selected quotes. Free and
Feller-constrained Heston, SSVI and Black term benchmarks; separate conditional
strike/maturity holdouts; previous-parameter reprice and diagnostic comparison
under actual fitted parameters. File checks and local replay completed; no
bitwise equality or external replication claim. Classification:
EMPIRICALLY_CHARACTERIZED. No quote timestamp, bootstrapped discount curve,
independent source authentication, calibrated parameter confidence intervals,
prospective forecast, empirical desk hedge validation or regulatory assessment.
All QE theoretical proof labels remain unchanged. Raw market data and per-day
outputs are not published.

## 2026-12-15 — temporal calibration and practical identification
[Results](EMPIRICAL_TEMPORAL_RESULTS.md), [frozen protocol](EMPIRICAL_TEMPORAL_PROTOCOL.md).
EXPLORATORY_TEMPORAL_CHARACTERIZATION on the previously examined PR15 sample.
Analytical price Jacobian, 430 sequential calibration fits, frozen selection
(lambda=0), 30 constrained Feller profiles, causal prior-input prediction,
supplementary sticky-smile and matched persistence benchmarks. Regularization
reduced parameter changes but did not improve the selected validation loss;
Heston showed no clear advantage over the sticky smile in the final block.
No virgin test set, confidence set for Feller, P-measure forecast, hedging
or independent reproduction claim. The QE proof labels remain unchanged.

## 2026-12-15 — restricted P/Q proxy and historical hedge diagnostics
[Results](EMPIRICAL_PHYSICAL_RESULTS.md), [protocol](EMPIRICAL_PHYSICAL_PROTOCOL.md).
EXPLORATORY_PHYSICAL_AND_HEDGE_CHARACTERIZATION. Common Q and conditional
CIR proxy likelihood; weak identification, no reliable variance risk
premium estimate. 5,115 matched contract-date observations; indicative
index-proxy hedge, not executable P&L. Black practitioner delta lower
final RMSE than Heston variants, not universal. Joint latent inference,
synchronized tradable hedge, VaR/ES validation and replication remain open.
QE theoretical classifications unchanged.
