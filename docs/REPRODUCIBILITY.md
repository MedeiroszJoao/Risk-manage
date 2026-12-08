# Reproducibility and evidence protocol

## Purpose and claim boundaries

This repository separates four claims that must not be conflated:

1. **Bitwise reproducibility**: a rerun creates byte-identical outputs under a fixed, fully specified build and runtime environment.
2. **Numerical reproducibility**: rerun outputs agree under declared numerical tolerances. Floating-point reduction order, BLAS implementation, CPU architecture and parallel execution may prevent byte identity.
3. **Statistical reproducibility**: independently generated replications support compatible distributional conclusions, with uncertainty reported.
4. **Empirical validity**: results survive evaluation against suitable observed data, point-in-time controls, independent checks and untouched holdouts. Replaying a flawed model does not establish validity.

SHA-256 manifests establish artifact integrity and provenance links. They do not prove source data are correct, the algorithm is valid, the sample is representative, or a result is empirically established.

## Locked Python environment

The file **uv.lock** records the resolved dependency graph and wheel/source hashes. The CI matrix installs it with **uv sync --locked --all-extras**; this command must fail rather than silently update a stale lock.

To reproduce the CI environment:

~~~bash
uv sync --locked --all-extras
uv run pytest -q
uv run ruff check src tests scripts
~~~

Refresh dependencies deliberately with **uv lock**, inspect the dependency diff, and commit **pyproject.toml** and **uv.lock** together. Do not use **pip freeze** as a substitute for a resolver lock: it is an environment snapshot and may omit original resolution constraints or artifact integrity.

The lockfile covers project dependencies. It does not pin the OS image, system libraries, CPU, BLAS implementation, compiler or external services. The manifest records the observed runtime environment; stronger long-term portability can add a container/image digest and pinned system-level toolchain.

## Experiment manifests and evidence bundles

Build a manifest after all run outputs have been written:

~~~bash
python scripts/build_evidence_manifest.py \
  --bundle-dir reports/generated \
  --experiment-id my-experiment-001 \
  --seed 12345 \
  --parameters '{"paths": 100000, "steps": 252}' \
  --command 'python scripts/my_experiment.py --seed 12345'
python scripts/verify_evidence.py reports/generated/manifest.json
~~~

Each manifest records a schema version, experiment identifier, sanitized command, parameters, RNG lineage, Git commit and dirty state (including uncommitted relative paths when available), Python/platform/package versions, allow-listed CI metadata, data provenance, and SHA-256 plus byte size for every declared artifact. **manifest.sha256** is a detached checksum for the manifest itself.

Artifacts use bundle-relative POSIX paths. Absolute paths, traversal, symlinks, duplicate entries, missing files and modified files are rejected. Credentials and secret-like command arguments or metadata keys are redacted. The verifier exits non-zero on an invalid bundle.

The manifest is generated after the run because output hashes cannot be known beforehand. A manifest cannot hash itself; its separate checksum file addresses that integrity problem. Hashes provide tamper detection, not authenticity against an attacker who can replace both the manifest and checksum. For stronger provenance, publish signed attestations or store released bundles in immutable/versioned storage.

## Random-number generation and seeds

Use local **numpy.random.Generator** instances. For parallel replications, derive one child stream per independently schedulable replication with **SeedSequence.spawn**; do not share a mutable global RNG across workers or use ad hoc root-seed-plus-worker-ID arithmetic.

~~~python
from riskmanage.randomness import create_rng, spawn_rngs

rng, rng_metadata = create_rng(20261208, bit_generator="PCG64")
replication_rngs, replication_metadata = spawn_rngs(
    20261208, n_streams=20, bit_generator="PCG64"
)
~~~

Record the root entropy/seed, BitGenerator algorithm, NumPy version, SeedSequence pool size, spawn keys and replication identifiers. NumPy's default SeedSequence uses a 128-bit pool. Its documented birthday-bound estimate for an accidental pool collision is approximately n² × 2⁻¹²⁸ for n derived streams; for one million streams (about 2²⁰), this is approximately 2⁻⁸⁸. This is an estimate for collisions in the hashed seed pool, not a proof of zero correlation in finite output samples or a cryptographic security guarantee. Child streams are designed to be independent with very high probability; this is not a mathematical proof that every realized finite sample has zero correlation.

The same integer seed reproduces the same sequence for the same implementation, algorithm and compatible library version. It does not promise sequence identity across NumPy versions, languages, PRNG implementations or every distribution sampler. Store generated random inputs or an explicit BitGenerator state when exact continuation from the middle of a simulation is required. Tests of statistical output must assess the estimator and its uncertainty; a passing PRNG test suite is not proof that a model is correct.

## SEC Form N-PORT provenance and point-in-time use

The parser records the exact accession, **SUB_TYPE**, report date, filing date, registrant, series, selected table hashes and normalized output hash. When the original quarterly ZIP is supplied with **--source-archive**, its bytes, size and SHA-256 are recorded as the parent source artifact. Supply the official source URL, SEC release identifier and independently verified bulk publication timestamp when available.

Example:

~~~bash
python scripts/parse_sec_nport.py \
  --dataset-dir path/to/extracted_nport_quarter \
  --source-archive 2026q3_nport.zip \
  --source-url https://www.sec.gov/files/dera/data/form-n-port-data-sets/2026q3_nport.zip \
  --dataset-release 2026q3 \
  --accession 0002071691-26-019760 \
  --series-id S000004310 \
  --output-dir data/processed/sec_nport/ivv_2026-06-30
~~~

The SEC quarterly flat files are as-filed extracts and include amendments. The parser classifies the selected row from **SUB_TYPE** but never silently replaces an original filing with an amendment or combines separate accessions. When an original ZIP is supplied, the parser verifies that each of the five selected extracted TSV files is byte-identical to exactly one matching member inside that ZIP. A mismatch, missing or ambiguous member, or invalid ZIP fails closed. Archive hashing is optional for backward-compatible local parsing; a result without the original archive hash is explicitly marked **not_provided**.

Important date distinction:

- **REPORT_DATE** is the date the holdings are reported as of.
- **FILING_DATE** is the filing date.
- EDGAR acceptance timestamp and the quarterly bulk-data publication timestamp are separate availability metadata. They are not inferred from **REPORT_DATE** or **FILING_DATE** and are not present in the parser's flat-file **SUBMISSION** schema. The SEC page's “Last Reviewed or Updated” date is not a dataset publication timestamp.
- For a point-in-time backtest, the information set cannot include holdings before the relevant public filing/dataset release was available. Use a separately sourced acceptance/publication timestamp and retain its source and retrieval time.

N-PORT is a registered fund holdings disclosure, not a bank trading book, transaction tape, daily history, APL or RFET evidence. A three-position fixture is a parser test, not full-portfolio empirical validation. Reconcile material samples to original filing XML and account for amendments, share classes, derivatives, identifiers, missing/nullable fields, foreign currencies, securities lending and disclosure timing.

## Acceptance criteria

- Clean Python 3.11 and 3.12 environments install from the committed lockfile without rewriting it.
- The bundle verifier detects missing and modified files, path traversal, duplicate paths and invalid manifest checksums.
- Repeated seeded runs are deterministic within the declared environment; independent replications have stable, recorded child-stream lineage.
- Reports identify input classification and distinguish synthetic, public disclosure and observed empirical data.
- SEC snapshots retain accession-level lineage and make missing archive/publication metadata explicit.
- Numerical, statistical, empirical and regulatory claims are reported as separate maturity dimensions.

## Primary technical references

- NumPy parallel random generation and SeedSequence collision estimate: https://numpy.org/doc/stable/reference/random/parallel.html
- uv project lock and sync: https://docs.astral.sh/uv/concepts/projects/sync/
- uv in GitHub Actions: https://docs.astral.sh/uv/guides/integration/github/
- SEC Form N-PORT Data Sets: https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
- SEC N-PORT flat-file README: https://www.sec.gov/files/nport_readme.pdf
- SEC EDGAR filing XML technical specifications: https://www.sec.gov/info/edgar/specifications/form-n-port-xml-tech-specs-1.4.htm
