# European calls under Heston • prospective numerical protocol

Frozen after design pilot 914001 (commit 9cfe229). No confirmatory prices inspected.
Synthetic spot 100, r=.03, q=.01, annual units. CASES in heston_study.py fixes all remaining
inputs, including strike and T. Calls are discounted once. Study version is the source tree
in each manifest. No market or regulatory hypothesis.

## Decisions and budgets

* Primary target is the signed weak error of the **ideal** QE-M grid mean versus the continuous
  model. Operational proxy uses 52-bit midpoints and float64. Numerical equivalence margin
  ±0.01 = one bp of spot, about 16–18 bp of premium for the two ATM contracts.
  This is a synthetic pricing budget, not a quoted spread. Reserve 1e-7 for reference
  sensitivity, require both endpoints inside ±(0.01−1e-7). No certified roundoff bound.
* Reference gate (915001) compares 32 to 45 dps, cutoff L to 2L, SciPy infinite quadrature,
  a Riccati sample, parity and discounted bounds per case. Reject sensitivity ≥1e-7.
  L=512 except stress 2048. An intentional 20-year single-step MGF failure is retained.
* Pilot in reports/heston/pilot.json used ten independent joint estimates per regime, N=4096,
  independent beta pilot N/4, grids 8 through 512. Largest SD among 14 levels and 12 differences
  was 0.002873 rounded up. At unchanged N and planned t critical with df=39, the plug-in
  requirement ceil((t SD/.005)^2) peaks at four, an optimistic planning proxy only.
  Choose R=40 to estimate dispersion and guard pilot noise. Estimated cost at doubled N
  about 135 worker seconds (linear scaling of 0.807 and 0.877 seconds per joint pilot).
* Temporal (915002) uses 40 independent paired grid replications with 8192 evaluations each
  plus 2048 control evaluations. One Sobol net per role, reflected variance shocks, exact
  conditioning on all variance draws. Aggregate fine standardized increments by block sums
  divided by square root of block size. Seven levels 8,16,32,64,128,256,512. Compare
  safe and breach, K=100 and T=.5. Family of 26 two-sided Bonferroni t intervals at 95%
  nominal simultaneous coverage (also report pointwise 95%). Adjacent fine minus coarse
  differences use same replication indices. Test zero separately from equivalence.
  Only fit weak power if the finest four consecutive simultaneous bias intervals resolve
  one sign and decay monotonically, with compatible adjacent log slopes under paired bootstrap.
  Otherwise report absolute upper endpoints. No strong-order test.
* Independent fixed-grid proxy (915003) uses 64 new conditional replications at 8 steps,
  N=131072 plus 32768 pilot. Report its SE alongside deviations. Estimate sampling SD directly
  across independent valuation replicates (no reference needed). Never equate continuous
  RMSE with sampling error. Treat differences smaller than proxy uncertainty as unresolved.
* Benchmark (915004) uses 40 independent replicates per cell. Primary cases, 8 steps, N=2^p,
  p=8,10,12,14,16,18. MC, antithetic (AV), scrambled Sobol in chronological order,
  Sobol bridge (BB), each raw and adjusted using a fresh N/4 pilot per replication.
  Pilot SD range .00214–.112 at N=4096. R=40 targets roughly 11% relative SD uncertainty
  under Gaussian replication means. Budget ~3,000 worker seconds by linear extrapolation
  from the pilot (startup costs make this conservative for large N). Additional 32 and 128
  steps at N=4096. Compare full truncation Euler (FTE), AV and BB in all six cases at
  32 steps and 4096 evaluations. Randomize job order. No extra runs selected on results.
* Primary efficiency metric within one scheme/grid is replication variance × mean worker
  elapsed time including pilot where applicable. Estimate equal-time SD for 1 worker-second
  by continuous amortization, and cost of SE ≤.005 using integer replication counts.
  Across schemes compare single-replication continuous RMSE and cost. Report actual component
  timings and process peak RSS (cumulative). Fit descriptive OLS log SD versus log N over
  six and last three budgets. Use 2000 independent within-cell bootstrap resamples of whole
  replicates (916000) for slope intervals. Efficiency ratios and robustness are exploratory,
  with no family-wide superiority test. Stock diagnostics use the prepaid forward target.
* Entropy arrays are [root,1,case index,rep,role] for temporal/fixed and
  [root,2,case index,rep,N,steps,method index,role] for benchmark. Zero-based insertion
  order in CASES, methods MC,AV,Sobol,BB,FTE. Role 0 pilot, 1 valuation. PCG64 via
  SeedSequence then SciPy's independent engine initialization. Order RNG [root,3].
  One independent observation is one complete estimate including its pilot. No trimming,
  early stopping, seed substitution or path deletion. Retain failures, halt on numerical
  exceptions, document departures before any rerun. Smoke (915000) excluded. Hash all
  completed bundles. Independent confirmation would require another operator.
