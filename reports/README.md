# Generated reports

Run `python scripts/run_case.py --synthetic` for deterministic offline outputs or `python scripts/download_market_data.py --start 2007-01-01` followed by `python scripts/run_case.py` for the unified FRED equity/FX/rates and EIA WTI/Brent spot panel. The public EIA bulk download does not require an API key.

Generated report files are not source-of-truth and are overwritten by the case runner. Each report includes input provenance and configuration.


## Standalone commodity spot diagnostic

After downloading the EIA Petroleum archive with `python scripts/download_eia_petroleum_spot.py --start 2007-01-01`, run `python scripts/run_commodity_spot_case.py`. This produces the independent WTI/Brent spot-proxy HPL/RTPL history, daily and ten-observation historical VaR/ES, and a 250-observation stress-window diagnostic. It uses actual common EIA dates only and is not an aggregated multi-desk IMA result.

## Interpretation

The reduced-factor coverage and capital-shaped output are research diagnostics only. They are not a validation result or regulatory capital calculation. See ../docs/MATURITY_REGISTER.md.


## Evidence bundle

For a hash-linked record of an experiment, create and verify a bundle after all run outputs have been written:

~~~bash
python scripts/build_evidence_manifest.py \
  --bundle-dir reports/generated \
  --experiment-id frtb-ima-synthetic-case \
  --seed 20261124 \
  --parameters '{"synthetic": true, "observations": 1800}' \
  --command 'python scripts/run_case.py --synthetic --seed 20261124 --observations 1800'
python scripts/verify_evidence.py reports/generated/manifest.json
~~~

A valid manifest establishes that listed bundle files match their recorded SHA-256 hashes. It does not turn synthetic results into empirical evidence or prove model correctness. See [REPRODUCIBILITY.md](../docs/REPRODUCIBILITY.md).


## Heston benchmark evidence bundle

The standalone Heston Fourier / QE-M benchmark can write a separate evidence bundle without changing its report output:

```bash
python scripts/run_heston_benchmark.py \
  --paths 20000 --steps 96 --pilot-paths 2048 --seed 20261125 \
  --output reports/generated/heston_benchmark.json \
  --evidence-dir reports/generated/heston_benchmark_evidence
python scripts/verify_evidence.py reports/generated/heston_benchmark_evidence/manifest.json
```

Use a new evidence directory for every run. The bundle manifest binds the report bytes to the command, configuration, environment and RNG lineage. This is an artifact-integrity record for a synthetic numerical benchmark, not a market validation result.
