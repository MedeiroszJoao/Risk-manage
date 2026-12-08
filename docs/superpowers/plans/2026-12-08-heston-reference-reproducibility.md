# Heston Reference Regeneration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Add a pinned, reference-only mpmath generator that reproduces the committed Heston 50-digit characteristic-function and Lewis price fixture and is checked in CI.

**Architecture:** A standalone CLI reads the committed fixture as its parameter/schema source, regenerates numeric observations with an independently implemented Riccati ODE and closed-form Heston/Lewis integration, and either checks or writes the fixture. mpmath is isolated in a `reference` optional dependency extra.

**Tech Stack:** Python 3.11+, mpmath 1.3.0, pytest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-08-heston-reference-reproducibility-design.md`

## Global Constraints

- Keep mpmath out of runtime dependencies; pin `mpmath==1.3.0` in `[project.optional-dependencies].reference`.
- Preserve the existing fixture schema and current production numerical code.
- Use decimal strings as the source of exact reference inputs; do not construct high-precision values from binary floats.
- No change to `main`; target only `portfolio/frtb-ima-risk-engine`.
- No claim of full model validation or production readiness.

## Review Focus

- Binary-float contamination of high-precision inputs — tests assert generated strings match committed references.
- ODE solver tolerance or precision regression — test exact reference agreement at 50 dps.
- Oscillatory tail integration error — retain split intervals and cutoff comparison.
- Accidental fixture/schema drift — check mode validates keys, case IDs and metadata.
- Dependency leakage — verify mpmath appears only in the optional reference extra and reference CI installation.

---

### Task 1: Add failing CLI contract tests

**Files:**
- Modify: `tests/test_heston.py`
- Create later: `scripts/generate_heston_fourier_reference.py`

**Interfaces:**
- CLI: `python scripts/generate_heston_fourier_reference.py --check`
- CLI: `python scripts/generate_heston_fourier_reference.py --output PATH`

- [x] **Step 1: Write the failing tests**
  - Add a subprocess test that runs `--check` and requires exit code 0 plus a clear success message.
  - Add a subprocess test that writes to a temporary output path and verifies the output parses as JSON and has the same schema/case IDs as the committed fixture.
  - Add a mismatch test by modifying one expected reference value in a temporary fixture copy and requiring nonzero exit from `--check --fixture PATH`.
- [x] **Step 2: Run the targeted tests and verify they fail because the CLI is absent.**
- [x] **Step 3: Commit the failing tests.**

### Task 2: Implement the high-precision generator

**Files:**
- Create: `scripts/generate_heston_fourier_reference.py`

**Interfaces:**
- `main(argv: Sequence[str] | None = None) -> int`
- `generate_reference(fixture: dict[str, object]) -> dict[str, object]`
- `--fixture PATH` defaults to `tests/fixtures/heston_fourier_reference.json`.
- `--check` compares generated reference fields against the fixture.
- `--output PATH` writes a regenerated JSON document.

- [x] **Step 1: Implement input parsing and strict version/precision checks.**
- [x] **Step 2: Implement Riccati ODE characteristic-function reference with `mpmath.odefun`.**
- [x] **Step 3: Implement the independent closed-form characteristic function and Lewis price integral using split `mpmath.quad` intervals.**
- [x] **Step 4: Regenerate reference values and cutoff diagnostics using 45 significant digits.**
- [x] **Step 5: Reject non-finite computed values before serializing reference strings; add a regression test for NaN.**
- [x] **Step 6: Run targeted tests and verify green.**

### Task 3: Isolate dependency and enforce CI reproducibility

**Files:**
- Modify: `pyproject.toml`
- Modify: `.github/workflows/ci.yml`

- [x] **Step 1: Add `reference = ["mpmath==1.3.0"]` optional extra.**
- [x] **Step 2: Add a CI step to install `.[reference]` and run `--check`.**
- [x] **Step 3: Verify mpmath is absent from runtime dependencies.**
- [x] **Step 4: Run the full test suite and Ruff locally/through CI.**

### Task 4: Document provenance and open a reviewable PR

**Files:**
- Modify: `docs/HESTON_MONTE_CARLO.md` only if its reference-provenance discussion needs a link to the generator.
- Modify: `docs/MATURITY_REGISTER.md` to distinguish a reproducible reference fixture from broader validation evidence.

- [x] **Step 1: Add exact reproduction commands and limitations.**
- [x] **Step 2: Review diff for scope, formatting and dependency isolation.**
- [x] **Step 3: Keep PR #6 open as a draft against `portfolio/frtb-ima-risk-engine`; do not merge.**
- [x] **Step 4: Verify CI on the exact PR head before reporting completion.**
