# Stationary Bootstrap for POT-GPD Uncertainty — Design

**Date:** 2026-12-07  
**Status:** implementation authorized by the project owner; design call made by the maintainer  
**Target:** `src/riskmanage/tail_risk.py`

## Intent

Add a dependence-preserving uncertainty method for Peaks-over-Threshold Generalized Pareto tail estimates when the input consists of chronologically ordered historical losses. The existing IID methods remain available and unchanged by default.

## Why this change

The current full-sample POT bootstrap independently resamples individual observations. That is appropriate for independent terminal outcomes from independently simulated Monte Carlo paths, but it destroys serial dependence when the same public function is applied to a historical financial loss series. The Materials formula register explicitly identifies this limitation and calls for a dependence-preserving block method.

## Chosen approach

Implement the **stationary bootstrap** of Politis and Romano (1994), optionally using several caller-specified mean block lengths. A bootstrap path starts at a uniformly selected observation. At every subsequent position it continues to the next observation (wrapping circularly) with probability `1 - 1/L`, or restarts at a uniformly selected observation with probability `1/L`, where `L` is the requested mean block length in observations. The expected geometric block length is exactly `L`.

Each replicate resamples the complete ordered loss series, reselects the numerical threshold quantile, recomputes the exceedance probability and refits the zero-location GPD by maximum likelihood. VaR and ES are recomputed for each requested confidence level. Results are reported separately for each mean block length so sensitivity is visible rather than hidden behind an automatic selector.

## Public API

Extend `fit_pot_gpd_tail_risk` with:
- `n_full_sample_stationary_bootstrap: int = 0`
- `stationary_mean_block_lengths: Sequence[float] = ()`
- `observation_dates: Sequence | None = None`

Stationary bootstrap is disabled by default. When enabled, the caller must provide dates with exactly one timestamp per loss, unique and strictly increasing. The bootstrap block length is measured in ordered observations (for example, trading observations), not calendar days. The caller remains responsible for preparing a consistent observation grid.

## Preserved behavior

- Existing conditional-exceedance IID bootstrap remains unchanged.
- Existing full-sample IID bootstrap remains unchanged.
- Existing Heston hedge EVT experiments continue using IID bootstrap because their bootstrap units are independent Monte Carlo paths, not serial historical dates.
- No current risk estimate changes unless the new stationary bootstrap arguments are explicitly enabled.

## Non-goals

- No automatic choice of block length.
- No claim that the stationary bootstrap repairs structural breaks, nonstationarity, irregularly sampled observations or an incorrect GPD tail model.
- No block bootstrap of the Monte Carlo path index in the existing Heston hedge EVT experiment.
- No regulatory or empirical validation claim from adding the method alone.

## Evidence and limitations

Primary method reference: Politis and Romano (1994), *The Stationary Bootstrap*, Journal of the American Statistical Association, DOI: [10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870).

Foundational block-bootstrap reference: Künsch (1989), *The Jackknife and the Bootstrap for General Stationary Observations*, Annals of Statistics, DOI: [10.1214/aos/1176347265](https://doi.org/10.1214/aos/1176347265).

Review context for extreme-value analysis with serial dependence: Nolde and Zhou (2021), *Extreme Value Analysis for Financial Risk Management*, Annual Review of Statistics and Its Application, DOI: [10.1146/annurev-statistics-042720-015705](https://doi.org/10.1146/annurev-statistics-042720-015705).

The method assumes a sufficiently stationary, weakly dependent sequence for the block-resampling approximation to be meaningful. Report sensitivity across multiple mean block lengths. Percentile intervals remain subject to finite-sample bias, GPD model risk, threshold-grid choice and any misspecification of the chronological observation process.
