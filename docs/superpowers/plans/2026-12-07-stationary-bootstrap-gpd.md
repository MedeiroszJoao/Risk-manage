# Stationary Bootstrap for POT-GPD Uncertainty — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an opt-in stationary bootstrap for full-sample POT-GPD uncertainty on ordered historical loss observations, without changing existing IID behavior.

**Architecture:** Add a private circular stationary-bootstrap index generator and reuse the existing full-sample POT-GPD replicate estimator. The public API validates chronological timestamps and returns separate bootstrap summaries for each requested mean block length. Existing IID methods and the independent-path Heston EVT workflow remain unchanged.

**Tech Stack:** Python 3.11+, NumPy, pandas, SciPy, pytest, Ruff.

**Spec:** `docs/superpowers/specs/2026-12-07-stationary-bootstrap-gpd-design.md`

## Global Constraints

- Stationary bootstrap is disabled by default (`n_full_sample_stationary_bootstrap=0`).
- Block lengths are measured in ordered observations and must satisfy (1 \le L \le N).
- Stationary bootstrap requires an exactly aligned, unique, strictly increasing datetime sequence.
- The full-sample threshold quantile is reselected in every stationary-bootstrap replicate.
- Existing IID bootstrap outputs must remain deterministic and unchanged when the new option is disabled.
- The Heston Monte Carlo hedge EVT experiment continues to use IID resampling of independent completed paths.

## Review Focus

1. **Circular-boundary behavior:** a continuation from index N−1 must wrap to index 0, not terminate or bias the series ends.
2. **Mean block length one:** every observation must be an independent restart when L = 1.
3. **Long blocks:** L = N is admissible but must not index outside the sample.
4. **Timestamp integrity:** missing, duplicate, reversed, mismatched-length and invalid dates must fail closed.
5. **Threshold instability:** replicates with too few exceedances or failed GPD fits must be counted as failures, not silently omitted.

---

### Task 1: Stationary bootstrap index generator

**Files:**
- Modify: `src/riskmanage/tail_risk.py`
- Test: `tests/test_tail_risk.py`

**Interfaces:**
- Produces: `_stationary_bootstrap_indices(sample_size: int, mean_block_length: float, rng: np.random.Generator) -> np.ndarray`
- Output is a length-N integer vector with every index in [0, N−1].

- [x] **Step 1: Write failing tests**
  - `test_stationary_bootstrap_indices_are_reproducible_and_in_range`
  - `test_stationary_bootstrap_has_expected_geometric_continuation_rate`
  - `test_stationary_bootstrap_rejects_invalid_sample_and_block_lengths`

- [x] **Step 2: Run the three tests and verify the intended failure**
  - GitHub Actions on this feature branch must fail because the helper does not yet exist.

- [x] **Step 3: Implement the generator**
  - Uniform initial start.
  - At each next observation, restart uniformly with probability (1/L); otherwise increment the prior index modulo (N).

- [x] **Step 4: Run the focused tests and verify they pass**
  - Check exact size, range, fixed-seed reproducibility and empirical continuation probability near (1-1/L).

### Task 2: Optional full-sample stationary POT-GPD bootstrap

**Files:**
- Modify: `src/riskmanage/tail_risk.py`
- Test: `tests/test_tail_risk.py`

**Interfaces:**
- Extend `fit_pot_gpd_tail_risk(...)` with:
  - `n_full_sample_stationary_bootstrap: int = 0`
  - `stationary_mean_block_lengths: Sequence[float] = ()`
  - `observation_dates: Sequence | None = None`
- Produces `full_sample_stationary_bootstrap` with the observation window and one interval summary per mean block length.

- [x] **Step 1: Write failing tests**
  - `test_pot_gpd_stationary_bootstrap_reselects_threshold_for_each_block_length`
  - `test_pot_gpd_stationary_bootstrap_reproducible_for_fixed_seed`
  - `test_pot_gpd_stationary_bootstrap_requires_ordered_observation_dates`
  - `test_pot_gpd_stationary_bootstrap_rejects_invalid_block_length_configuration`
  - `test_pot_gpd_stationary_bootstrap_does_not_perturb_existing_iid_streams`
  - `test_gpd_exponential_limit_matches_closed_form_var_and_expected_shortfall`

- [x] **Step 2: Run focused tests and verify expected failures**
  - Expected missing-argument/helper contract errors; no production code has been changed yet.

- [x] **Step 3: Implement timestamp validation and the opt-in bootstrap**
  - Parse explicit date/timestamp values into a UTC-normalized `DatetimeIndex`; reject numeric/bool inputs, wrong length, NaT, duplicates and non-increasing order.
  - Require dates and at least one unique block length only when stationary replicates are requested.
  - Reuse the current threshold-reselection, exceedance-count, GPD-MLE, VaR and ES interval logic for each block length.
  - Use an independent deterministic RNG stream so enabling the new mode does not perturb existing IID results.

- [x] **Step 4: Run focused tests and verify they pass**
  - Check per-length metadata and method DOI, interval shape, failed-replicate accounting, deterministic reruns and exact preservation of IID bootstrap results.

### Task 3: Full verification and commit

**Files:**
- No additional production files.

- [x] **Step 1: Run the entire test suite**
  - `pytest -q`
  - Expected: all existing and new tests pass on Python 3.11 and 3.12.

- [x] **Step 2: Run Ruff**
  - `ruff check src tests scripts`
  - Expected: exit code 0.

- [x] **Step 3: Review the diff**
  - Confirm the Heston EVT call sites are unchanged.
  - Confirm no new dependency was added and the IID default is unchanged.
  - Confirm all output labels state the relevant bootstrap assumption.

- [x] **Step 4: Commit and verify CI**
  - Push changes to `feat/stationary-bootstrap-gpd`.
  - Open a PR against `portfolio/frtb-ima-risk-engine`.
  - Wait for both Python CI jobs to finish and inspect their summaries before declaring the round complete.


## Outcome — CI evidence

The implementation and review PR were completed on 2026-12-08. The final verified head for this plan is `5ba30ade5dac5f0c4be3ca36e9ba6a313f94ffa2`.

- Python 3.11: 348 tests passed; Ruff, deterministic case, and all configured Heston experiments passed.
- Python 3.12: 348 tests passed; Ruff, deterministic case, and all configured Heston experiments passed.
- No dependency was added.
- The stationary bootstrap remains opt-in and the independent-path Heston EVT workflow remains IID.
- PR #2 targets the active research branch `portfolio/frtb-ima-risk-engine`, not `main`.
