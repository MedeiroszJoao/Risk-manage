# Heston High-Precision Reference and Fourier Error Budget — Design

**Date:** 2026-12-07  
**Status:** implementation authorized under the project's autonomous execution mandate  
**Target:** Heston characteristic function and Lewis Fourier pricer; no production formula change is planned unless an independently reproduced defect is found.

## Intent

Strengthen the numerical evidence for the existing Heston Fourier pricer by adding a fixed, independently generated high-precision reference registry and a reproducible numerical validation report. The goal is to make branch discontinuities, Fourier quadrature sensitivity and numerical price errors observable and testable.

## Existing state

- `heston_characteristic_function` uses the affine Heston solution in a stable g representation.
- `heston_price_fourier` performs adaptive Lewis square-root inversion with SciPy `quad`, returning a quadrature error estimate.
- Tests cover characteristic-function normalization, the risk-neutral forward, conjugate symmetry, the deterministic-variance Black–Scholes limit, parity, bounds, and an internal QE-M-versus-Fourier comparison.
- The existing Fourier/QE-M benchmark reports MC confidence intervals conditional on time discretization. It does not provide an external Heston oracle or a numerical branch-continuity map.

## Chosen approach

Use a deterministic reference fixture with two parameter regimes:

1. A Feller-satisfied baseline Heston parameter set.
2. A deliberately Feller-violating parameter set.

The fixture contains two independent evidence layers:

- **Characteristic-function oracle:** high-precision (60 decimal digit) numerical solution of the affine Riccati ODE, not the closed-form g/log implementation in the production module. Values are stored on both the real-frequency axis and the Lewis damping contour (u=x-i/2).
- **European call-price oracle:** high-precision (60 decimal digit) Lewis inversion using an independently coded Heston characteristic function. Integration is split into finite frequency segments, with a second run at a doubled upper truncation bound to check tail truncation. For the Feller-satisfied baseline, selected cases were additionally cross-checked with Wolfram Language `NIntegrate`; those results are corroborative only because that integration emitted convergence warnings.

This does not add mpmath or Wolfram as project runtime/test dependencies. Their independently derived outputs are stored as literal reference data with method, precision, parameters, conventions and tolerances.

## Numerical acceptance controls

- Compare the production characteristic function to reference values at low, medium and high frequencies on the real line and on (x-i/2).
- Scan a dense frequency grid on both contours and report maximum normalized adjacent change. This is a sampled discontinuity diagnostic, not a proof of global analyticity.
- Compare Lewis prices across requested absolute/relative quadrature tolerances against the high-precision price reference.
- Keep the adaptive quadrature error estimate distinct from price error against the reference.
- Include both Feller-satisfied and Feller-violating model regimes.
- Keep all reference cases in machine-readable JSON and emit a JSON validation report from a script run in GitHub Actions.

## Non-goals

- No production Heston pricing or characteristic-function formula change unless the tests expose a reproducible defect.
- No claim of empirical market calibration or production pricing readiness.
- No claim that the ODE/price fixture is a third-party library benchmark; it is an independent numerical reference implementation.
- QE-M time-discretization bias and coupled Monte Carlo sampling-error separation are a subsequent, separate task.
- No new runtime or development dependency.

## Primary references

- Heston, S. L. (1993), “A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options,” *The Review of Financial Studies*, 6(2), 327–343. DOI: [10.1093/rfs/6.2.327](https://doi.org/10.1093/rfs/6.2.327).
- Lord, R. and Kahl, C. (2010), “Complex Logarithms in Heston-Like Models,” *Mathematical Finance*, 20(4), 671–694. DOI: [10.1111/j.1467-9965.2010.00416.x](https://doi.org/10.1111/j.1467-9965.2010.00416.x).
- Fang, F. and Oosterlee, C. W. (2008), “A Novel Pricing Method for European Options Based on Fourier-Cosine Series Expansions,” *SIAM Journal on Scientific Computing*, 31(2), 826–848. DOI: [10.1137/080718061](https://doi.org/10.1137/080718061). COS is a possible later independent inversion method; it is not part of this first validation scope.
