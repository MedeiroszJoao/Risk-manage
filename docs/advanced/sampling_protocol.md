# I · Sampling protocol

The design pilot 926123 (pilot.csv.gz) used six training and six independent valuation
replicates per method, case and power 8 or 12. Across all 12, CondBB SD at 4096
was 0.000265 (safe) and 0.00227 (breach) versus BB 0.00425 and 0.01037.
The pilot motivated conditioning as the primary contrast. Joint pilot timing was
about .0054 and .0065 worker seconds per corresponding conditional replicate.
All contracts are baseline half-year ATM at eight steps. Keep the six common powers
8,10,12,14,16,18. Extending to power 20 alone would add three times the evaluations
of this sweep and multiply peak arrays by four. Prefer independent replicates.
Reserve powers 10,14,16,18 and all confirmatory streams from exploration.

* Seed 817101. Independent PCG64 entropy [seed,71,method index,case index,power,role,rep].
  CASES and METHODS order per script, role 0 training (12), 1 valuation (24), 2 coverage.
  Schedule RNG [seed,72]. Training fit shared over 24 valuation means. Compare raw,
  path covariance from first training sample (pair means in AV) and whole-net covariance
  over 12 training estimates. Clip coefficients to ±4 to limit unstable ratios.
  Cost per valuation amortizes 0, 1 or 12 pilot draws over 24 respectively.
* Primary question at power 12 is whether raw BB variance × time exceeds raw CondBB
  in each case. Two nominal 97.5% percentile intervals (Bonferroni), 4000 independent
  within-cell resamples preserving estimate/time and raw/control pairing. Require
  lower endpoints above one. Gaussian planning approximation SE(log variance ratio)
  ≈ sqrt(4/23)=0.417 ignoring time noise, giving 80% power near ratio 3.62.
  Nominal relative SD error ≈ 15%. Secondary WLS log SD rates use inverse bootstrap
  log variance weights (variance of log SD), held fixed during resampling. Show
  all adjacent and largest three levels. Bootstrap conditions on training coefficients.
  Label unstable if last-three versus global exponent changes by >0.15 or local
  95% intervals lack common intersection. No theorem inferred.
* Coverage for raw BB at powers 8 and 10 uses 80 independent outer groups of 24,
  also first 8 of each, against PR10 independent eight-step proxies. Nominal 95%
  t, normal, percentile bootstrap (999) and order-statistic sign interval for the
  median as symmetry sensitivity only. Wilson intervals, shape, maximum standardized
  deviation and proxy sensitivity ±2 SE. At .95 nominal MCSE ≈.024. Exploratory.
* Dimension diagnostics [seed,73,case index,method index,block] use eight independent
  blocks of 4096 paired Gaussian vectors. Report 99% prefix threshold, singleton
  share, mean ANOVA order and a Markov upper diagnostic on 99% superposition dimension.
  Fixed-budget projection minimizes s²/R with R=2^18/N and R≥4, raw methods.
  Bootstrap stream [seed,74]. No stopping or deletion. Failure on nonfinite output.
  Budget 176,117,760 main evaluations (14 × 36 × 349440), plus 4,915,200 coverage
  and sensitivity probes. Allow ~600 worker seconds, three workers for net generation.
