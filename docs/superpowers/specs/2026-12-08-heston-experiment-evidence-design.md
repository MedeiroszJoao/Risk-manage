# Heston Experiment Evidence Integration — Design

**Status:** Implemented on the PR #9 review branch; acceptance remains subject to the PR's final CI and code review.

## Intent

Extend PR #9's evidence-manifest infrastructure into a reusable experiment-bundling interface, then integrate it into the Heston Fourier / QE-M benchmark as the first consumer. The objective is to make a research run independently auditable from its command, configuration, RNG lineage and report bytes, without changing pricing logic or the existing report output contract.

## Goals

- Add one reusable package-level helper that stages declared experiment artifacts and writes the existing version-1 evidence manifest and detached checksum.
- Preserve the benchmark's current `--output` behavior. Evidence generation is opt-in through a new `--evidence-dir` argument.
- Record the exact root seed, BitGenerator and all 16 seeds actually passed to the benchmark's Monte Carlo calls.
- Preserve every existing seed value and draw sequence. The current arithmetic-offset seed schedule is documented, not replaced with `SeedSequence.spawn`.
- Verify the evidence bundle in CI for Python 3.11 and 3.12, and upload it as a distinct artifact alongside the existing report artifact.
- Mark the experiment as synthetic-parameter numerical research, not market calibration or empirical validation.

## Non-goals

- Integrating every Heston runner or every research script in this iteration (deferred).
- Downloading or ingesting the full SEC N-PORT archive (deferred).
- Changing Heston formulas, Fourier inversion, QE-M discretization, sample budgets, variance reduction, model parameters, seed values or generated numerical results.
- Claiming bitwise equivalence across different Python/NumPy versions; the bundle records the environment, while the existing reproducibility documentation defines the appropriate claim boundary.
- Building a general workflow scheduler, experiment database or remote artifact store.

## Approaches considered

1. **Instrument each runner independently.** Deferred because it duplicates file staging, provenance and manifest logic across scripts.
2. **A shared evidence-bundle finalizer used by runners.** Selected. It builds on PR #9's existing manifest and verifier, keeps calculation code independent of evidence handling, and gives later runners one common API.
3. **A full experiment-runner framework that owns argument parsing and calculation lifecycle.** Rejected for this iteration as unnecessary architectural churn for one pilot consumer.

## Design

### Shared API

Create `src/riskmanage/experiments.py` with:

```python
def create_experiment_bundle(
    *,
    bundle_root: str | Path,
    experiment_id: str,
    command: Sequence[str],
    parameters: Mapping[str, Any],
    seed: Mapping[str, Any] | None,
    artifact_sources: Mapping[str, str | Path],
    artifact_roles: Mapping[str, str] | None = None,
    data_provenance: Mapping[str, Any] | None = None,
    repo_root: str | Path | None = None,
    started_at_utc: str | None = None,
    completed_at_utc: str | None = None,
) -> Path:
    ...
```

The mapping keys in `artifact_sources` are destination paths relative to the bundle root; values are existing source files. Artifact roles default to `output`. The helper must:

- Require the final bundle path not to exist; create its parent directory as needed.
- Validate all sources and destination paths before copying. Reject absolute paths, traversal, backslash separators, manifest-reserved paths, missing/non-regular source files and symlinks in any source path component.
- Reject invalid roles and role declarations for unknown destination paths.
- Stage copies and the manifest in a temporary sibling directory, then atomically rename the completed directory to the requested bundle path. On any exception, remove the staging directory and leave the final bundle path absent.
- Copy artifact bytes without modifying source files. Because the destination bundle must be new, source/destination aliasing is rejected rather than handled as a special case.
- Reuse `build_run_manifest` and `write_run_manifest` from `riskmanage.evidence`; do not create a second manifest format.
- Return the resulting `manifest.json` path. The existing verifier remains the authority for closed-bundle verification.

### Heston benchmark integration

Modify `scripts/run_heston_benchmark.py`:

- Add optional `--evidence-dir PATH`; absent this option, current behavior and output location remain unchanged.
- Keep writing the report to `--output` exactly as today.
- Build a deterministic seed schedule corresponding to the six pricing cases and ten time-step-convergence calls. Pricing seeds remain `root_seed + case_index`; convergence seeds remain `root_seed + 10_000 + int(100 * maturity) + step_count`.
- Add the seed used to each corresponding report row and add a top-level RNG summary containing the root seed, `PCG64` BitGenerator, derivation rule and the 16 named call-level seeds.
- When `--evidence-dir` is supplied, call `create_experiment_bundle` with the report as an output artifact, the original command (`sys.executable` plus `sys.argv`), parsed CLI arguments, root-seed metadata from `seed_manifest_metadata`, the complete call-level seed schedule and synthetic-parameter provenance.
- Record that this is a synthetic-parameter benchmark and that no market data input was consumed.

The runner currently uses `numpy.random.default_rng(seed)` inside the QE-M Monte Carlo implementation. The implementation must preserve the existing seed values and RNG calls; the added metadata must describe the existing schedule rather than introduce new random streams.

### CI integration

In `.github/workflows/ci.yml`, extend the existing Heston benchmark smoke step to request an evidence directory under `/tmp`, verify its manifest using `scripts/verify_evidence.py`, and assert that:

- The report and manifest contain all 16 call-level seeds.
- The manifest root seed and BitGenerator match the report.
- The bundle verifier reports a valid manifest and the expected report artifact.
- The manifest's Git SHA agrees with the checked-out workflow revision.

Upload the bundle as a separate matrix artifact. Keep the existing report artifact name and contents for compatibility.

### Tests

Add focused tests for the shared helper and seed schedule:

- A source report is copied byte-for-byte, the manifest lists its declared path and role, and the resulting bundle verifies.
- Unsafe destination paths, missing sources, symlink path components, invalid roles and unknown role-map keys fail closed.
- An injected copy failure removes the temporary staging directory and does not publish a partial final bundle.
- The benchmark seed schedule returns exactly six pricing seeds and ten convergence seeds using the existing formulas.
- The benchmark report's row-level seeds correspond to the top-level seed schedule.
- CI runs the bundle creation and verification under both supported Python versions.

## Implementation record

- Added `src/riskmanage/experiments.py` with source/destination validation, symlink rejection, staged byte-copy, manifest generation, closed-bundle verification and atomic publication to a new final directory.
- Added focused tests for successful byte-preserving bundles, invalid destinations/roles, missing and symlinked sources, existing targets, prefix collisions and injected copy failure cleanup.
- Integrated `--evidence-dir` into `scripts/run_heston_benchmark.py`; the existing `--output` path remains intact.
- Added each of the six pricing and ten time-step-convergence seeds to the report and a top-level seed lineage/schedule. The pre-existing seed formulas and random draws are preserved.
- Extended the Python 3.11/3.12 CI matrix to verify and upload a separate Heston evidence-bundle artifact while retaining the legacy JSON artifact.
- Added N-PORT parser hardening and fail-closed evidence-manifest validation as companion PR #9 work.

The final acceptance state is the successful CI run associated with the updated PR head. Do not describe this software evidence as market, scientific or regulatory validation.

## Constraints and review focus

- Python support remains `>=3.11`; no new runtime dependency.
- Existing `riskmanage.evidence` schema version remains 1.
- Existing report fields and numerical values remain intact; additive provenance fields are permitted.
- Mainline `main` must not be modified. PR #9 remains draft and unmerged.

Review focus: source and destination paths that alias; symlink traversal at nested path components; malformed role maps; failed copy midway through bundle creation; and consistency between each reported seed and the seed actually passed into the Monte Carlo call.
