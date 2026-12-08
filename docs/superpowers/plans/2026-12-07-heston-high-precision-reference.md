# Heston High-Precision Reference and Fourier Error Budget — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add independent high-precision Heston characteristic-function and price references, branch-continuity diagnostics, Fourier tolerance convergence tests, and a CI artifact.

**Architecture:** Store independently generated Riccati-ODE characteristic-function points and high-precision Lewis prices as a fixture JSON. Tests compare the existing production function against literal fixture values. A standalone script emits frequency-continuity and quadrature-tolerance reports; CI runs the script and stores the JSON artifact.

**Tech Stack:** Python 3.11+, NumPy, SciPy, pytest, Ruff, JSON. Reference generation was done separately with mpmath arbitrary precision and Wolfram corroboration; mpmath is not added as a dependency.

**Spec:** `docs/superpowers/specs/2026-12-07-heston-high-precision-reference-design.md`

## Global Constraints

- No production characteristic-function or Fourier formula changes unless a test proves a reproducible defect.
- No new runtime or development dependencies.
- Reference values must be literal, machine-readable, parameter-annotated and independently derived.
- Keep model/parameter uncertainty, quadrature error, and Monte Carlo sampling error as different quantities.
- The report must label the parameters as synthetic research cases, not a market calibration.
- Cover both Feller-satisfied and Feller-violating parameter regimes.

## Review Focus

1. **Complex contour:** ensure reference values are checked on both the real axis and Lewis contour (u=x-i/2).
2. **High frequency:** ensure high-frequency CF values do not conceal a branch discontinuity when the magnitude is small.
3. **Feller violation:** keep a regime where the CIR Feller condition is violated; do not silently restrict the numerical check to the easier case.
4. **Quadrature tolerance:** compare actual price error against the fixed reference separately from SciPy's reported quadrature error estimate.
5. **Truncation:** disclose the frequency upper-bound convergence check and avoid treating the finite high-precision result as mathematically exact.

---

### Task 1: High-precision reference fixture and tests

**Files:**
- Create: `tests/fixtures/heston_fourier_reference.json`
- Modify: `tests/test_heston.py`

**Interfaces:**
- Fixture sections: `parameter_sets`, `characteristic_function_references`, `fourier_price_references`, `provenance`.
- The test loader reads the fixture relative to `tests/test_heston.py`, not the current working directory.

- [ ] **Step 1: Write failing tests**
  - `test_characteristic_function_matches_independent_riccati_ode_reference`
  - `test_characteristic_function_is_continuous_on_real_and_lewis_contours`
  - `test_fourier_price_matches_high_precision_reference_cases`
  - `test_fourier_tolerance_refinement_reduces_reference_error`

- [ ] **Step 2: Run the targeted tests and confirm failures**
  - The initial failure should be missing fixture data or missing test reference integration, not a generic import failure.

- [ ] **Step 3: Add the independently generated fixture**
  - Preserve decimal reference values as JSON strings.
  - Record the parameter vectors, frequencies, contours, integration cutoff, precision, software/method and numerical tolerance.
  - Characteristic-function values come from the affine Riccati ODE; price values come from a separate high-precision Lewis inversion.

- [ ] **Step 4: Wire tests to the reference values**
  - Use relative and absolute tolerances appropriate to double-precision production calculations.
  - The branch-continuity test samples the real and Lewis contours over (xin[0,30]) with a fixed dense grid and reports the maximum normalized adjacent change.

- [ ] **Step 5: Run targeted tests and verify reference agreement**

### Task 2: Reproducible numerical validation report

**Files:**
- Create: `scripts/run_heston_numerical_validation.py`
- Create: `docs/HESTON_NUMERICAL_VALIDATION.md`

**Interfaces:**
- CLI: `python scripts/run_heston_numerical_validation.py --output PATH`.
- Report fields: reference registry version/hash, parameter-set metadata, characteristic-function continuity statistics, per-case Fourier estimates, quadrature error estimates, reference errors and tolerance refinements.

- [ ] **Step 1: Add a runner test or CLI smoke check**
  - Run the script with the committed fixture and assert the emitted JSON contains all expected cases and finite price/error fields.

- [ ] **Step 2: Implement the report**
  - Reuse `heston_characteristic_function` and `heston_price_fourier`; do not duplicate production pricing code in the report generator.
  - Sample branch continuity on real and Lewis contours.
  - Evaluate price cases at the declared sequence of Fourier tolerances.

- [ ] **Step 3: Document method, equations, references and limits**
  - Include the Riccati ODE used for the independent characteristic-function oracle.
  - Include the Lewis inversion convention and numerical reference generation procedure.
  - Explicitly distinguish a sampled continuity diagnostic from a proof and an analytical reference from market validation.

### Task 3: CI, audit register and final verification

**Files:**
- Modify: `.github/workflows/ci.yml`
- Modify: `docs/MATURITY_REGISTER.md`
- Modify: `README.md` only if the current numerical scope summary needs to change.

- [ ] **Step 1: Add CI execution and artifact upload**
  - Run `python scripts/run_heston_numerical_validation.py --output /tmp/heston_numerical_validation.json`.
  - Validate JSON syntax and upload the report for Python 3.11 and 3.12.

- [ ] **Step 2: Update evidence register**
  - Record independent high-precision numerical evidence as a new evidence dimension.
  - Do not upgrade empirical or regulatory status.

- [ ] **Step 3: Run full pytest and Ruff**
  - `pytest -q`
  - `ruff check src tests scripts`
  - Inspect both CI matrix jobs and all Heston experiment steps.

- [ ] **Step 4: Review the diff, open PR and integrate only into the research branch**
  - Target `portfolio/frtb-ima-risk-engine`; do not target or merge `main`.
