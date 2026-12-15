# RISK-MANAGE — Quantitative Market-Risk Research Prototype

**Scope:** a research codebase for testing how derivative valuation, hypothetical P&L (HPL), risk-theoretical P&L (RTPL), historical VaR / Expected Shortfall and model-risk diagnostics fit together.

> This is not a bank trading-risk system, production pricing library, approved internal model or FRTB IMA capital calculator. The reference portfolios are hypothetical; no bank Actual P&L (APL) is available.

## What the current case demonstrates

The deterministic reference run uses 1,800 **synthetic** business-day observations (2016-01-04 to 2022-11-25), not market observations or a real trading book.

| Equity-options desk diagnostic | Delta-only RTPL | Diagonal second-order RTPL |
|---|---:|---:|
| Spearman rank correlation | 0.375 | 0.999 |
| Empirical CDF / KS distance | 0.396 | 0.024 |
| Research PLA diagnostic | Red | Green |
| Mean absolute HPL − RTPL residual | USD 5.63m | USD 0.58m |

The diagonal second-order sensitivity model reduces mean absolute residual by 89.7% in this deliberately constructed synthetic case. The full market-factor Hessian RTPL was added later and is evaluated by the deterministic pipeline; the figures in the table above do not quantify its incremental effect. The delta-only model also has 3 HPL exceptions in 250 observations at 99%, below the HPL-only numeric threshold of 12; this is not desk approval because APL is unavailable. These numbers illustrate that exception counts and P&L explain answer different questions; they do not estimate real trading performance.

## Implemented scope

- **Data:** public FRED equity/FX/rates and EIA WTI/Brent spot ingestion with source metadata and hashes; SEC N-PORT quarterly-data parser for dated, publicly disclosed fund-holdings snapshots; deterministic synthetic fixtures for offline testing.
- **Hypothetical test books:** Equity Options, FX Options, Rates and Commodities. The commodity exposures are linear spot proxies, not listed futures.
- **Pricing:** Black–Scholes, Garman–Kohlhagen, Black-76, power-law SSVI and Heston Fourier / QE-M research implementations.
- **P&L:** close-to-close full-revaluation HPL and three sensitivity RTPL levels: first-order delta, diagonal second-order, and full Hessian across each desk's declared market-factor basis, including mixed cross terms. One-day time decay is revalued separately; time-market cross derivatives and factors outside the declared basis are omitted. Positions remain static during each daily interval and constant-maturity positions are reset after each interval.
- **Risk diagnostics:** historical VaR / ES, rolling historical VaR, Kupiec and Christoffersen tests, HPL-versus-RTPL PLA diagnostics, liquidity-adjusted ES with direct overlapping 10-day full revaluation and a separately reported daily-roll alternative, descriptive stress-window selection, reduced-factor selection and formula primitives for IMCC / NMRF.
- **Tail and uncertainty research:** POT-GPD threshold diagnostics, conditional-exceedance and full-sample IID bootstrap, and an opt-in Politis–Romano stationary bootstrap for chronologically ordered historical losses. Heston terminal hedge-path losses remain IID-bootstrap units because paths are independently simulated.

See [Maturity, scope and evidence register](docs/MATURITY_REGISTER.md) for the evidence level and limitations of each component. It separates code that exists, tests that pass, synthetic reproductions, public-source ingestion checks, empirical validation and regulatory assessment.

## Run it

Python 3.11+.

```bash
python -m venv .venv
python -m pip install uv==0.13.13
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
uv sync --locked --all-extras

# Deterministic offline reference case
python scripts/run_case.py --synthetic

# Public FRED/EIA pipeline (market-source coverage varies by series)
python scripts/download_market_data.py --start 2007-01-01
python scripts/run_case.py

# Standalone EIA WTI/Brent spot history
python scripts/download_eia_petroleum_spot.py --start 2007-01-01
python scripts/run_commodity_spot_case.py

pytest -q
ruff check src tests scripts
```

The committed **uv.lock** pins the resolved Python dependency graph and package artifact hashes. Use `uv sync --locked --all-extras` for the tested project environment. The lockfile does not pin the operating-system image, system libraries, CPU, BLAS implementation or external data services; manifests record the observed Python/platform/package environment. This is environment reproducibility, not a promise of bitwise-identical floating-point output across machines.

## What has been checked

- CI installs the committed lock with `uv sync --locked --all-extras`, then runs the test suite and Ruff on Python 3.11 and 3.12.
- The deterministic synthetic case emits a closed SHA-256 evidence bundle; the Heston Fourier/QE-M smoke benchmark can optionally emit its own closed bundle with command, environment, seed lineage and all 16 call-level seeds.
- Historical VaR / ES uses NumPy's empirical inverted-CDF quantile and integrates only the required fractional probability mass at the VaR boundary.
- Heston tests cover characteristic-function normalization, the risk-neutral forward condition, a deterministic-variance Black–Scholes limit, put-call parity, bounds, QE variance moments and Monte Carlo diagnostics.
- SSVI tests include static-arbitrage sufficient-region checks and synthetic calibration recovery.
- POT-GPD reports a threshold grid, conditional-exceedance and full-sample IID bootstrap diagnostics, plus an opt-in stationary bootstrap for ordered historical losses. The stationary bootstrap assumes approximate weak stationarity and does not correct structural breaks, nonstationarity, threshold-grid choice or GPD model risk; independent Monte Carlo terminal paths remain IID bootstrap units.
- FRED/EIA public-data ingestion has been run in GitHub Actions. That does not create a real portfolio or qualifying transaction history.

## Reproducible Heston experiment bundle

The Heston Fourier / QE-M benchmark preserves its normal report output and can additionally write a new, self-contained evidence bundle:

```bash
python scripts/run_heston_benchmark.py \
  --paths 20000 \
  --steps 96 \
  --pilot-paths 2048 \
  --seed 20261125 \
  --output reports/generated/heston_benchmark.json \
  --evidence-dir reports/generated/heston_benchmark_evidence
python scripts/verify_evidence.py reports/generated/heston_benchmark_evidence/manifest.json
```

The bundle contains the exact benchmark report, detached manifest checksum, command and configuration, software environment, and root RNG metadata. The report records the six pricing seeds and ten time-step-convergence seeds actually passed to the Monte Carlo calls. Evidence generation is opt-in; it does not alter the model formulas, path budgets, random draws or the existing `--output` contract. The destination bundle directory must not already exist.

## SEC N-PORT disclosed holdings parser

The repository includes a parser for the SEC quarterly flat-file data sets. First select/download and extract a quarterly data set from the [SEC N-PORT data page](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets), then run:

```bash
python scripts/parse_sec_nport.py --dataset-dir path/to/extracted_nport_quarter --accession 0002071691-26-019760 --series-id S000004310 --output-dir data/processed/sec_nport/ivv_2026-06-30
```

The parser requires an exact accession, preserves reported percentages as percentage points, joins identifiers, and writes a SHA-256 manifest. The test sample covers only three selected positions from the named filing; it is not the full portfolio. See [data provenance](docs/DATA_PROVENANCE.md).

## Non-negotiable limitations

1. All four desk portfolios are hypothetical. Public closes for SPX, FX, rates or crude oil are not actual desk positions and are not a bank transaction ledger.
2. Backtesting here is HPL-only. The Basel desk framework requires both Actual P&L and Hypothetical P&L; missing HPL/VaR rows are counted as exceptions. The code applies the desk-level 12-exception (99%) / 30-exception (97.5%) numeric limits without bank-wide multipliers, but cannot establish eligibility without APL.
3. Public daily closes do not establish RFET. Qualifying real-price evidence, vendor audit controls and defensible factor mapping need independent review.
4. The integrated history begins in 2016, not 2007. It does not establish the full historical stress span required by the IMA framework.
5. The current liquidity-horizon mapping is an illustrative research input, not the MAR33 instrument/risk-factor mapping. Stress-period selection currently maximizes portfolio ES rather than aggregate IMCC.
6. Reduced-factor selection now uses a 250-observation selection sample followed by a disjoint 250-observation chronological holdout. Ten-day overlapping loss aggregates are formed separately within each sample, so no daily observation or ten-day aggregate is shared across selection and evaluation. This is a research holdout, not a supervisory reduced-factor approval. The case pipeline also reports repeated non-overlapping 250/250 chronological folds to expose temporal variation in factor selection and holdout coverage; fold statistics are descriptive and are not assumed independent.
7. IMCC and NMRF functions are formula primitives. Their output is never a regulatory capital number; complete MAR33 mapping, IMCC-based stress-period selection, group-level 75% test, all five broad classes (including credit spread), stress scenarios and governance are absent.
8. Heston / SSVI calibration tests use synthetic quotes or analytic limits; there is no live timestamped option chain, curve bootstrap or market-quality filter.
9. No DRC, Standardised Approach, CVA/XVA, bank valuation adjustments, intraday risk, desk approval process or supervisory sign-off is implemented.

## Primary technical references

- Basel Framework MAR32 — backtesting and PLA.
- Basel Framework MAR31 — risk-factor modellability and RFET.
- Basel Framework MAR33 — liquidity horizons, IMA capital and NMRF.
- The applicable Basel text controls where an educational approximation differs from regulation.


## Technical governance

The project follows the [Project Excellence Directive](docs/PROJECT_EXCELLENCE_DIRECTIVE.md). Confirmed defects, open methodological questions and remediation gates are tracked in [the technical audit register](docs/AUDIT_REMEDIATION.md); evidence-specific component states are tracked in the [maturity register](docs/MATURITY_REGISTER.md). Implementation, unit tests, analytic/numerical benchmarks, empirical validation and regulatory assessment are not interchangeable.


**Chronological holdout contract:** reduced-factor independent holdout evaluation requires an explicit date vector aligned one-to-one with factor-loss observations. Missing, duplicate, non-monotone or length-mismatched dates fail closed. Calls without dates are not accepted as chronological OOS evidence. This remains a research diagnostic, not supervisory 75% approval. The 250-observation holdout yields 241 overlapping ten-day loss aggregates, or roughly six nominal observations in the 97.5% tail. A synchronized circular moving-block bootstrap now reports 95% conditional percentile intervals at block lengths 10, 20 and 40; these intervals condition on the frozen factor set and do not cover selection, model, data or regime uncertainty.


## Empirical calibration research (historical SPXW, 2022 H2)

The [initial observed-data study](docs/EMPIRICAL_CALIBRATION_RESULTS.md)
uses the licensed free HistoricalData.net sample, processed locally.
It covers 127 dates and evaluates Heston, Feller-constrained Heston, SSVI and
Black-76 on reserved strikes and maturities. See the
[reproduction protocol](docs/EMPIRICAL_CALIBRATION_PROTOCOL.md) and
[aggregate results](reports/empirical/). It is a conditional historical
EOD study, not live or timestamp-synchronized validation, a trading forecast
or regulatory model approval. The raw archive and quote-level/daily outputs
must remain private.
