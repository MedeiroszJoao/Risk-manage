# Basel MAR31–MAR33 Implementation Audit

**Audit date:** 2026-12-08  
**Repository baseline:** `portfolio/frtb-ima-risk-engine` at `afae16221187279640c581e416f95c038f6bbbcb`  
**Audit branch:** `audit/mar31-33-implementation-matrix-2026-12-08`  
**Status:** source-level implementation audit; initial evidence baseline, not supervisory validation  
**Scope:** Basel Framework MAR31, MAR32 and MAR33 against the code and tests present at the baseline commit.

## 1. Executive conclusion

RISK-MANAGE contains several technically sound research components, but it does **not** implement a complete FRTB Internal Models Approach (IMA) process. Its strongest evidence is concentrated in selected numerical methods, explicit research limitations, reproducible synthetic experiments and defensive input validation. The main gaps are not a lack of additional modules; they are missing links between the regulatory process, the data, and the calculations.

The current capital path must remain explicitly labelled research-only. In particular:

1. The stress-period selector maximises a historical 10-day portfolio ES statistic, whereas the MAR33 FAQ says the stress period selection indicator for modellable risk factors is IMCC.
2. The reduced-factor procedure is a 250-observation selection sample plus a disjoint 250-observation research holdout. This is valuable validation design, but it is not the MAR33.5 criterion: the average of daily reduced/full current-period ES ratios over the preceding 12 weeks, assessed at group level.
3. The code does not select date-defined 12-month stress windows over a history extending back at least to 2007, or maintain quarterly/material-change refresh controls. Its empirical ES gives equal weight to observations within the fixed 250-observation sample it receives, but that does not establish the required dated 12-month stress-period process.
4. The project does not have a complete five-class risk-factor set. The current runner maps equity, FX, rates and commodity factors, but has no credit-spread class; the IMCC builder therefore deliberately withholds the aggregate IMCC.
5. Backtesting is HPL-only. APL is absent, so the MAR32 backtesting requirement is not fully implemented.
6. The NMRF function aggregates supplied scenario charges, but does not generate and validate the MAR33.16 stress scenarios or their risk-class-specific common stress periods.

The recommended strategy is to close these process-level gaps before expanding the Heston or other model tracks. Keep the Heston reference-generator PR #6 in draft while the regulatory process is made coherent.

## 2. Audit method and status definitions

Every conclusion below is based on the source and tests at the repository baseline, not on the number of files, test count, or a project status label alone.

Status meanings:

- **Implemented — research component:** code and tests exist for the mathematical or software component, but regulatory inputs, scope, controls or evidence are incomplete.
- **Partial:** some elements exist, but at least one material part of the requirement is absent or not enforced.
- **Missing:** no implementation or evidence was identified in the audited code path.
- **Not evidenced:** the code may accept an input, but the repository does not establish that the input has the required real-world provenance or quality.
- **Out of scope:** explicitly excluded from this project’s current research target.

Severity meanings:

- **P0 — blocks any claim of a complete IMA process:** a missing or incorrect core requirement in the end-to-end chain.
- **P1 — material model/data/control gap:** must be resolved before describing the relevant component as mature.
- **P2 — breadth or independent-validation gap:** important for exceptional research quality, but downstream of the core process.

This is an implementation audit, not legal advice, a supervisory interpretation, or a model validation opinion.

## 3. Requirement-to-code matrix

### 3.1 MAR31 — risk factors, modellability and data quality

| Basel requirement | Current implementation and evidence | Status | Severity / next action |
|---|---|---|---|
| MAR31.1–3: risk factors must represent material desk risks and include pricing factors / applicable risk classes | The research book has a small declared factor set in `DESK_FACTORS` and `INSTRUMENT_RISK_FACTORS`. It does not represent the full factor universe required by the portfolio or standardised-approach risk classes. | Partial | P0 — define a complete instrument-to-risk-factor inventory before extending capital calculations. |
| MAR31.4–5: capture option nonlinearity, correlation and basis; justify proxies | Options are valued nonlinearly in the hypothetical book. WTI/Brent and volatility inputs are documented as proxies. There is no comprehensive empirical proxy-basis validation, and the stress-risk process is not a complete option/basis model. | Partial | P1 — create proxy approval records, basis-risk tests and position-level stress tests. |
| MAR31.6: interest-rate factors by currency, curve segmentation and at least six factors for material major-currency exposures | The current book uses only UST 2Y and UST 10Y factors. It does not represent six curve points or a full curve construction. | Partial | P0 — implement a dated zero/forward curve representation and maturity-node mapping, or keep rates explicitly outside any IMA-completeness claim. |
| MAR31.7: separate credit-spread risk | No credit-spread risk factor or issuer spread curve is present in the current declared factor mapping. | Missing | P0 — introduce credit spread factors and instrument mapping before five-class IMCC can be claimed. |
| MAR31.8–10: currency, equity and commodity coverage | FX and equity indices are represented by a few proxies. Commodities use WTI/Brent spot-linked proxies; the documentation explicitly excludes listed futures curves, expiry/roll and convenience-yield modelling for active commodity trading. | Partial | P1 — state the proxy universe precisely; add curve/basis/convenience-yield coverage before claiming broader commodity coverage. |
| MAR31.11: fund look-through / standardised-approach treatment | SEC N-PORT parsing is a holdings-data track, not a complete look-through trading-book risk process. | Not evidenced | P2 — keep N-PORT outputs separate from desk positions, RFET and daily P&L. |
| MAR31.12–13: qualifying real prices and RFET count rules | `rfet_diagnostic` screens eligible evidence categories, deduplicates by calendar day, applies the 24-per-calibration-period plus four-per-90-day alternative or 100-per-12-month alternative, and uses an explicit assessment date. Public closing-price rows are not classified as qualifying transaction evidence by the runner. | Implemented — numerical screen only | P1 — preserve the current fail-closed label; do not convert the numerical screen into an automatic modellability decision. |
| MAR31.14–15: vendor evidence, representativeness and mapping | The RFET screen checks third-party vendor audit/mapping/date-count flags when supplied. It cannot authenticate an audit, establish price representativeness, or prove the vendor’s underlying evidence. | Partial / not evidenced | P1 — build a provenance ledger with source identifiers, audit evidence, factor mapping and an independent review state. |
| MAR31.16–21: bucketed RFET for curves/surfaces/cubes and consistent RTPL segmentation | No general regulatory bucketing engine was identified. The current factor IDs do not provide the MAR31 curve/volatility-surface bucket structure linked to RTPL. | Missing | P1 — design bucket schemas jointly with the RTPL factor basis; test non-overlap, representative allocation and one-bucket-only counting. |
| MAR31.22–26: calibration-data suitability and modellability principles | The project records public-data provenance and some missingness checks, but does not establish all relevant price accuracy, volatility/correlation representativeness, stress-period data quality, proxy justification or ongoing calibration controls. | Partial / not evidenced | P1 — add data-quality diagnostics and a separate evidence-based modelability assessment. |

**Important positive finding:** the current RFET function is deliberately a *count screen*, not a modellability pass. It returns `candidate_for_independent_RFET_review` and `regulatory_status = not_assessed`. That distinction is correct and should be preserved.

### 3.2 MAR32 — backtesting and P&L attribution

| Basel requirement | Current implementation and evidence | Status | Severity / next action |
|---|---|---|---|
| MAR32.1–3: bank-wide and desk-level model eligibility process | The runner reports desk diagnostics on a hypothetical portfolio. It does not implement a bank-wide eligibility decision or the full 10% IMA capital eligibility condition. | Missing | P0 — define the project’s desk and bank-wide governance boundary. |
| MAR32.4–19: VaR backtesting on both APL and HPL | `backtest_var` implements HPL-only exceptions, counts missing HPL/VaR inputs as exceptions, and applies a 250-observation screen using `>12` at 99% and `>30` at 97.5%. The 97.5% boundary wording is ambiguous in MAR32.19; the strict `>30` reading is retained in this research implementation, with a jurisdiction-specific interpretation caveat. APL is unavailable. | Partial | P0 — add an independently defined APL feed and calculate APL/HPL exceptions separately; apply the regulatory overall-count rule only after both exist. Resolve the 97.5% threshold with the applicable supervisor before jurisdiction-specific use. |
| MAR32.18–19: daily one-day VaR, two confidence levels, one year of current P&L | The research runner computes 97.5% and 99% rolling historical VaR diagnostics over the hypothetical market history. It does not prove that the input data are actual desk P&L or that a full one-year live/observed operational process exists. | Partial | P1 — retain the numerical tests but distinguish synthetic backtest from observed daily desk backtesting. |
| MAR32.20–21: standalone PLA for each desk | `pla_test` compares the latest 250 HPL/RTPL observations by desk. The runner calls it separately for each desk. | Implemented — research diagnostic | P1 — add evidence that the HPL/RTPL streams are derived from the actual desk’s approved systems and inputs. |
| MAR32.22–29: RTPL/HPL/APL definitions and data/valuation consistency | The research HPL and RTPL are generated by the same project valuation code, with RTPL using sensitivity approximations. The P&L series are for a hypothetical constant-maturity book, not front-office reported P&L; APL, actual positions, valuation adjustments and production system controls are absent. | Partial | P0 — create explicit position snapshots, valuation configuration, market-data timestamps and separate APL/HPL/RTPL definitions before treating any result as a regulatory PLA/backtest. |
| MAR32.30–33: permitted RTPL input alignment and operational-noise controls | No controlled HPL-to-RTPL input-alignment governance process was identified. | Missing | P1 — document and test market-data alignment separately from model/valuation differences. |
| MAR32.34–42: Spearman, KS and 250-day PLA zones | `pla_test` uses 250 pairs, Spearman, two-sample KS and the Basel thresholds: green when correlation >0.80 and KS <0.09; red when correlation <0.70 or KS >0.12; otherwise amber. | Implemented — metric logic | P1 — add independent test oracles for rank/tie handling and the explicit ECDF definition; keep the output labelled research-only. |

**Important positive finding:** the current PLA thresholds match the MAR32.42 threshold conditions. The key limitation is the provenance and nature of the P&L streams, not those threshold constants.

**Important HPL qualification:** `build_desk_pnl` revalues positions with a one-day aging convention, but the positions are hypothetical constant-maturity positions re-established at their declared tenor. This is a research convention, not evidence of an actual desk’s static end-of-day positions.

### 3.3 MAR33 — ES, liquidity horizons, stress calibration and capital

| Basel requirement | Current implementation and evidence | Status | Severity / next action |
|---|---|---|---|
| MAR33.1–3: daily bank-wide/desk ES at 97.5% | The project computes historical ES diagnostics, but does not provide a daily bank-wide and desk-level regulatory ES production process. | Partial | P1 — implement dated daily output records only after the portfolio, risk-factor and market-data contracts are established. |
| MAR33.4: 10-day base ES and liquidity-adjusted ES from nested position-specific factor subsets | `liquidity_adjusted_es` implements the square-root aggregation structure with 10-day base ES and partial ES components. `build_joint_liquidity_horizon_10d_pnl` directly revalues overlapping ten-observation shocks on a static position set, using each position’s risk-factor subset and holding other factors fixed. The runner uses this direct 10-day method for its primary liquidity-adjusted ES and reports the daily-roll sum separately as an approximation. | Implemented — research calculation | P1 — enforce dated input alignment and metadata contracts; test nested Q subsets and prevent unsupported input from claiming position-level full revaluation. |
| MAR33.12: documented risk-factor category mapping, approved increases, maturity treatment | `_effective_position_liquidity_horizon` applies the FAQ’s next-longer permitted horizon when instrument maturity is shorter than the mapped factor horizon; tests cover representative boundaries. The risk-factor mapping itself is a small hard-coded research mapping and not the full MAR33.12 category taxonomy or a governed approval process. | Partial | P1 — replace the small mapping with a versioned taxonomy, instrument-specific rules, maturity metadata and review evidence. |
| MAR33.5(2): reduced set explains at least 75% of full ES on average over prior 12 weeks | `select_reduced_factor_set` ranks factors on a 250-observation selection sample, then evaluates the frozen set on a disjoint 250-observation holdout with conditional block-bootstrap uncertainty and chronological folds. No function computes the average of the daily (ES_{R,C}/ES_{F,C}) ratios over the preceding 12 weeks at aggregate group level. | Missing for MAR33.5; research holdout is useful | P0 — implement the actual dated 12-week group-level ratio diagnostic and retain the 250/250 holdout as a separate research test. |
| MAR33.5 FAQ1–3: maximise IMCC for stress selection and assess 75% at group level | The stress selector does not maximise IMCC. The reduced-factor diagnostic is not a group-level aggregate across all desks in scope. | Missing | P0 — make the group-level data model and IMCC-based objective explicit before implementing the selector. |
| MAR33.6: stress ES scaled by max((ES_{F,C}/ES_{R,C}), 1) | `calculate_imcc` applies the floor to the portfolio ratio. It does not floor each individual risk-class ratio. Existing tests explicitly cover both branches. | Implemented — formula primitive | Preserve. Do not reintroduce a class-level floor. Continue to validate inputs and calculation scope. |
| MAR33.7: most severe 12-month stress period, observation history includes 2007, equal weighting, quarterly/material-change updates | `select_stress_window` chooses the maximum 10-observation portfolio ES in a fixed 250-observation window and accepts no dates. The empirical ES gives equal weight to observations in that sample, but the implementation does not construct date-defined 12-month candidate windows. `run_case.py` reports whether the input history starts on/before 2007, but that check is informational and does not block the research capital path. Quarterly refresh/versioning is absent. | Missing for regulatory process | P0 — build calendar-based 12-month candidate windows, enforce minimum history through 2007, and add a dated refresh/version record; preserve equal empirical weights. |
| MAR33.8–11: current calibration refresh, correlations and nonlinear options/vega | Option nonlinearities are represented for a small set of hypothetical products; separate volatility-surface and Heston research exists. They are not integrated into a complete desk factor set, full ES process or all relevant option volatility surfaces. | Partial | P1 — integrate option risk factors by expiry/strike/tenor and add volatility/correlation validation. |
| MAR33.13: bank-wide ES contains all modellable factors | The current code is not bank-wide and has no verified modellable factor inventory. | Missing | P0 — requires MAR31 factor inventory and eligibility evidence. |
| MAR33.14: five broad risk classes and constrained partial ES with all other factors held constant | `build_ima_capital` computes available class components and checks for all five broad classes. The current runner lacks credit spread, so the aggregate IMCC is withheld. | Partial; fail-closed behaviour is correct | P0 — add credit spread coverage and validate partial-ES construction against independent worked examples. |
| MAR33.15: IMCC weighted average, same stress period for portfolio and classes, ρ=0.5 | `calculate_imcc` fixes ρ at 0.5, uses an unconstrained portfolio primitive and sums class components. `build_ima_capital` derives components from the same supplied stress window, but the window-selection process is not MAR33-compliant. | Partial | P0 — keep the fixed weight and class/portfolio distinction; replace the upstream stress selection and validate the formula with independent cases. |
| MAR33.16–17: NMRF stress scenarios and regulatory aggregation | `aggregate_nmrf_ses` aggregates already-supplied charges into groups and applies the fixed 0.6 parameter. It does not generate factor-level stress scenarios, choose a common 12-month stress period per risk class, enforce the maximum of mapped LH and 20 days, or evidence zero-correlation assumptions. | Formula primitive only | P0 — implement individual NMRF scenario generation, horizon, same-risk-class stress windows, evidence and then aggregation. |
| MAR33.18+: DRC model | Default-risk capital modelling is outside the current project scope. | Out of scope | Keep the boundary explicit; do not imply the overall IMA capital stack is complete. |

## 4. Specific code-level findings

### F-01 — wrong stress-period objective

- **Severity:** P0
- **Code:** `src/riskmanage/capital.py::select_stress_window`
- **Current behaviour:** maximises historical 10-observation portfolio ES on a fixed observation-count window.
- **Requirement:** MAR33.5 FAQ1 states that the indicator to maximise for stress-period identification is the aggregate IMCC for modellable risk factors. MAR33.7 requires the most severe 12-month window over an observation horizon extending at least to 2007, with equal weighting.
- **Consequence:** the selected window may differ from the window that maximises the required IMCC objective. The current fixed 250-observation window is a research proxy, not a date-aware implementation of the required 12-month observation horizon extending back to 2007. Its empirical ES is equally weighted over the observations supplied; the missing element is the regulatory window construction and refresh process, not an explicit non-uniform weight scheme.
- **Acceptance tests:** construct synthetic data in which the maximum portfolio ES window differs from the maximum IMCC window; assert that the IMCC selector chooses the latter. Add calendar-boundary, equal-weighting, missing-history and deterministic tie-break tests.

### F-02 — missing MAR33.5 12-week group-level coverage diagnostic

- **Severity:** P0
- **Code:** `src/riskmanage/capital.py::select_reduced_factor_set`, `build_ima_capital`
- **Current behaviour:** selects factors using a 250-observation sample, freezes the set and assesses it on a disjoint 250-observation holdout. It also reports fold stability and conditional bootstrap uncertainty.
- **Requirement:** MAR33.5 and FAQ2–3 require the average of the daily current-period ratios (ES_{R,C}/ES_{F,C}) over the preceding 12 weeks to be at least 75%, assessed at group level for the aggregate of IMA-approved desks.
- **Consequence:** a good 250/250 holdout result is not proof of this regulatory criterion. Conversely, the research holdout should not be discarded; it answers a different and useful generalisation question.
- **Acceptance tests:** dated daily ratio series; exact group aggregation; strict preceding-12-week window; no look-ahead; explicit missing-day handling; fail-closed status when full/reduced ES or desk membership is incomplete; boundary tests at 0.75.

### F-03 — liquidity ES input provenance and alignment are too permissive

- **Severity:** P1
- **Code:** `src/riskmanage/risk.py::liquidity_adjusted_es`
- **Current behaviour:** when joint horizon losses are supplied without method metadata, the function defaults the method label to `position_level_joint_full_revaluation`. It checks vector lengths, but does not prove that the horizon series share the same dates or that supplied factor/position subsets are nested and internally consistent.
- **Requirement:** MAR33.4 defines position-specific subsets (Q(p_i,j)), with (Q(p_i,j)) nested inside (Q(p_i,j-1)), and requires 10-day shocks with other risk factors held constant.
- **Consequence:** a caller can pass arbitrary joint arrays and receive a stronger provenance label than the inputs justify. Positional equal-length vectors can also be misaligned in time without detection.
- **Acceptance tests:** require an explicit, validated method/metadata contract for joint inputs; attach a common date index or observation identifier; reject mismatched calendars; test nested subsets and per-position horizon membership; preserve the legacy additive approximation label.

### F-04 — incomplete risk-class and curve coverage

- **Severity:** P0
- **Code:** `scripts/run_case.py`, `src/riskmanage/pnl.py`, `src/riskmanage/capital.py`
- **Current behaviour:** the runner maps equity, FX, rates and commodities. The capital builder requires all five broad classes and correctly withholds IMCC when coverage is incomplete.
- **Requirement:** MAR31.1–11 and MAR33.13–15.
- **Consequence:** the research case cannot produce a complete five-class IMCC. The two-node UST representation is not a full materially exposed major-currency yield curve; credit spread is absent; commodities are spot proxies.
- **Acceptance tests:** a versioned factor taxonomy; instrument-to-risk-factor traceability; five-class coverage tests; explicit missing-risk disclosure; curve-node tests and basis-risk cases.

### F-05 — NMRF aggregation is downstream of a missing scenario engine

- **Severity:** P0
- **Code:** `src/riskmanage/capital.py::aggregate_nmrf_ses`
- **Current behaviour:** aggregates a mapping of precomputed charges into credit-idiosyncratic, equity-idiosyncratic and other groups.
- **Requirement:** MAR33.16–17 requires factor-level stress scenario capital requirements, common 12-month stress periods by risk class, scenario liquidity horizon at least the greater of the MAR33.12 horizon and 20 days, and supporting controls/evidence.
- **Consequence:** the aggregation primitive is not a complete NMRF capital process.
- **Acceptance tests:** factor-level scenario inputs and provenance; risk-class group stress-window selection; liquidity-horizon rule; scenario severity controls; evidence supporting any zero-correlation treatment; independent aggregation examples.

### F-06 — backtesting does not have Actual P&L

- **Severity:** P0 for regulatory backtesting claims
- **Code:** `src/riskmanage/validation.py::backtest_var`
- **Current behaviour:** HPL-only backtesting with explicit APL-unavailable status.
- **Requirement:** MAR32.4, 32.18 and 32.19 compare the one-day VaR with both APL and HPL; exception counts are considered separately and the overall count is the greater of the two.
- **Consequence:** this diagnostic can identify an HPL-only numerical breach, but cannot establish full desk backtesting or eligibility.
- **Acceptance tests:** separate APL and HPL series with aligned dates; independent exception counts; overall max rule; missing P&L/risk-measure handling; one-year dated window and both confidence levels.

### F-08 — MAR32.19 97.5% threshold wording is not fully explicit

- **Severity:** P1 — interpretative convention; not a confirmed implementation defect.
- **Code:** `src/riskmanage/validation.py::backtest_var`
- **Current behaviour:** the code uses `>12` at 99% and `>30` at 97.5%.
- **Text:** MAR32.19 says "more than 12 exceptions" at 99% or "30 exceptions" at 97.5%, without repeating "more than" in the second limb.
- **External interpretative evidence:** the South African Prudential Authority's August 2024 consultation report records an industry objection to draft wording "equal or higher than" and notes that Basel MAR32.19 uses "more than 12 ... or 30 exceptions"; the Authority responded that the draft was amended to remove "equal or". More decisively for that jurisdiction, the final *Prudential Standard on Market Risk*, effective 1 July 2025, states that the desk falls to the standardised approach when the exception count is "higher than" 30 at 97.5%. This confirms a strict >30 threshold in South Africa; it does not determine the interpretation in every jurisdiction.
- **Project convention:** retain `>30` unless the applicable local supervisory interpretation directs otherwise. Do not silently switch to `>=30` on the assumption that "30 exceptions" is universally a minimum inclusive threshold.
- **Acceptance tests:** pin the adopted convention at 29, 30 and 31 exceptions at 97.5%; preserve the separate 12/13 boundary for 99%. Keep all outputs explicitly HPL-only until APL is implemented.

### F-07 — RFET count screen must remain a screen

- **Severity:** P1
- **Code:** `src/riskmanage/validation.py::rfet_diagnostic`
- **Current behaviour:** implements a useful numerical count screen and deliberately returns a candidate-for-review state rather than a modellability pass.
- **Requirement:** MAR31.12–26 also requires price qualification, vendor controls, representativeness, bucketing, data suitability, volatility/correlation integrity, stress-period evidence and documented procedures.
- **Consequence:** the current status is appropriate. It must not be promoted to a pass solely because the count thresholds are met.
- **Acceptance tests:** retain the count screen; add separate evidence states for transaction authenticity, representative factor mapping, vendor audit, calibration data quality and independent approval.

## 5. Strong components to preserve

This audit does not recommend rewriting components that already have useful evidence.

1. **Liquidity horizon mathematics:** the primary runner uses `build_joint_liquidity_horizon_10d_pnl`, not the older daily-roll approximation. It directly revalues overlapping ten-observation shocks on a static position set, and it applies the horizon subsets per position. The daily-roll output is separately labelled as an approximation.
2. **Maturity bucket treatment:** `_effective_position_liquidity_horizon` applies the next-longer permitted horizon where instrument maturity is shorter than the mapped factor horizon; targeted tests cover examples such as 30-day maturity with a 60-day mapped horizon resulting in 40 days.
3. **IMCC scaling floor:** the current implementation floors the portfolio ratio under MAR33.6 and computes each class component as `ES_R,S,i × ES_F,C,i / ES_R,C,i` under MAR33.15, without imposing a separate class-level floor. The official MAR33.15 expression supports this distinction. Tests cover the calculation. Preserve it; do not add a class-level `max(ratio, 1)` mechanically.
4. **PLA metric thresholds:** the current Spearman/KS threshold logic matches the MAR32.42 zone conditions. Its limitations concern the provenance and realism of the P&L streams, not those constants.
5. **RFET honesty:** the code does not treat public closes as qualifying real prices and explicitly requires independent review.

## 6. Recommended execution order

The next work should be a sequence of small, independently reviewable changes. Do not start a new feature until the previous requirement has a tested contract.

### Phase A — establish the regulatory data model

- Define desk, instrument, position snapshot, risk factor, factor class, liquidity horizon, modellability evidence and observation-date contracts.
- Build the complete instrument-to-factor and factor-to-regulatory-class mapping.
- Keep public proxies, synthetic inputs, N-PORT holdings and hypothetical positions as separate data classes.
- Make missing risk classes, missing history and unverified provenance explicit non-computable states.

### Phase B — close the MAR33 stress/reduced-set process

1. Implement the dated 12-week (ES_{R,C}/ES_{F,C}) daily ratio diagnostic at group level.
2. Implement the calendar-based 12-month stress-window candidate set with a minimum history start date of 2007-01-01 and equally weighted observations.
3. Select the stress window by maximising IMCC, with the same selected window applied to portfolio and class calculations.
4. Enforce the MAR33.6 portfolio scaling floor and preserve unfloored class ratios.
5. Add independent, worked numerical examples and synthetic counterexamples for all objective/selection rules.

### Phase C — complete liquidity and NMRF controls

- Require explicit method, date/index and position-subset metadata for all joint liquidity-horizon inputs.
- Validate nested (Q(p_i,j)) sets and the 10-day direct-shock contract.
- Implement the full MAR33.12 factor taxonomy and a governed maturity/desk override record.
- Build factor-level NMRF stress scenario calculations, common 12-month stress periods per risk class and the greater-of-20-day horizon rule.

### Phase D — close MAR32 evidence gaps

- Add separate APL/HPL generation and date-aligned backtesting.
- Preserve the existing PLA metrics and add independent rank/ECDF oracles.
- Trace each HPL and RTPL observation to an actual position snapshot, valuation configuration and market-data timestamp.
- Until real desk data exist, continue to call outputs hypothetical/synthetic research diagnostics.

### Phase E — external and independent validation

- Add independently sourced worked examples and compare selected calculations with a second implementation.
- Establish point-in-time data vintages, missing-data controls and instrument-level market-data lineage.
- Run chronological out-of-sample tests for calibration, tail risk and portfolio risk.
- Benchmark numerical error, sampling error, model uncertainty, runtime and memory separately.
- Add a versioned experiment manifest with commit SHA, dependency versions, input hashes, configuration, seed and output hashes.

## 7. Definition of done for this audit stream

A requirement is not closed because a function exists or a unit test passes. It is closed only when all of the following are linked:

1. exact Basel paragraph/FAQ or explicitly documented research scope;
2. mathematical definition and sign/unit conventions;
3. source data and eligibility/provenance requirements;
4. implementation function and caller;
5. independent acceptance tests including boundary and failure cases;
6. reproducible experiment or worked example;
7. evidence state and remaining limitations in the maturity register.

No output should be labelled regulatory capital, a supervisory PLA/backtest result, or an approved modellability classification without the corresponding evidence and governance.

## 8. Official sources reviewed

All sources below were retrieved from the current Basel Framework pages on 2026-12-08. The pages identify the chapters as current and effective from 1 January 2023.

- [MAR31 — Internal models approach: model requirements](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/31/inforce/2023-01-01/published/2020-06-05)
- [MAR32 — Internal models approach: backtesting and P&L attribution test requirements](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/32/inforce/2023-01-01/published/2020-03-27)
- South African Prudential Authority, *Consultation Report: Prudential Standard: Market Risk* (August 2024), comment 55 and response on the MAR32.19 threshold wording: https://www.resbank.co.za/content/dam/sarb/publications/prudential-authority/pa-public-awareness/covid-19-response/2025/prudential-comms-9-of-2025/Market%20Risk%20Consultation%20Report%20-%2015%20Nov%202024.pdf
- South African Prudential Authority, *Prudential Standard on Market Risk* (commenced 1 July 2025), paragraph 11.11.4(d)(ii): "higher than ... 30 exceptions at the 97.5th percentile": https://www.resbank.co.za/content/dam/sarb/publications/prudential-authority/pa-public-awareness/covid-19-response/2025/prudential-comms-9-of-2025/Prudential%20Standard%20on%20Market%20Risk%20-%201%20July%202025.pdf
- [MAR33 — Internal models approach: capital requirements calculation](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05)

### Key MAR33 FAQ interpretation points used

- **FAQ1 under MAR33.5:** maximise aggregate IMCC when selecting the stress period.
- **FAQ2 under MAR33.5:** the 75% reduced-set criterion is assessed at group level for the aggregate of IMA-approved desks.
- **FAQ3 under MAR33.5:** calculate the average of the daily (ES_{R,C}/ES_{F,C}) ratios over the preceding 12-week period.
- **FAQ4 under MAR33.12:** when an instrument maturity is shorter than the prescribed factor liquidity horizon, use the next longer permitted liquidity-horizon length relative to the instrument maturity.

## 9. Limitations of this audit

This is a source-to-code audit of the repository state at the stated commit. It does not verify live bank positions, real-price evidence, supervisory approvals, production valuation systems, or the completeness of all jurisdiction-specific implementation rules. Any later code commit must be re-audited against its exact SHA. The assessment is intentionally conservative and must not be represented as a supervisory compliance conclusion.
