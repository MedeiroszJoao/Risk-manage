# Advanced convergence studies

| Study | Main result | Protocol | Data |
|---|---|---|---|
| [I. Sampling](sampling.md) | Conditional integration and net-level controls under fixed time resolution | [Design](sampling_protocol.md) | [Raw and derived](../../reports/advanced/sampling) |
| [II. Weak error](weak.md) | Bounded-transform upper bound and discrete operator inversion | [Design](weak_protocol.md) | [Panels and sensitivities](../../reports/advanced/weak) |
| [III. Strong coupling](strong.md) | [Grid convergence and logarithmic upper bound](COUPLING.md) and unstable numerical orders | [Design](strong_protocol.md) | [Batch statistics](../../reports/advanced/strong) |
| Joint allocation below | Historical planning and prospective cost check | [Design](joint_protocol.md) | [Allocations](../../reports/advanced/joint/check.csv) |

## Joint error accounting

Write P for one random estimate, I for the ideal discretized price, D for
the finite-cell mean before rounding, C for continuous and C* for the numerical
oracle. With independent replicates and fixed pilot where applicable,

    MSE(mean_R P vs C*) = Var(P)/R + [(E P − D) + (D − I) + (I − C) + (C − C*)]².

The first two signed terms capture floating arithmetic and finite digital depth.
In MC use the corresponding finite RNG mean. Randomization is the source of
sampling variance in RQMC, not an additional independent error. For a shared
random pilot an unconditional analysis must also add the variance of the
conditional mean, which need not vanish at finite precision. Deterministic
estimation of I in Paper II introduces quadrature, variance-domain cutoff,
tail sparsification and inversion errors. Its node transition needs no spatial
interpolation. Panel changes probe sensitivity and do not certify error.
Neither finite-digit bias nor floating-point error was isolated rigorously.

A pilot from PR 10 selects (steps, points, repetitions) for each budget.
64 fresh replicates per selection estimate dispersion and cost. The frozen
[plug-in table](../../reports/advanced/joint/confirm/projections.csv) squares the
sample mean deviation. Its positive noise contribution is approximately
variance/64. When the requested replication count exceeds 64 this can dominate
the projected sampling risk. For example the violated case at tolerance .002
requests 1,447 MC+CV replicates. Its mean-error SE is .00736. The plug-in
RMSE of .00480 cannot reliably distinguish performance at the requested scale.

A **post hoc diagnostic** replaces that noisy mean error with Paper II's
deterministic bias without changing the selected allocations. The variance
estimate and timing are from validation. This approximation ignores finite
arithmetic effects discussed above. Times project linear repetition of complete
estimates and omit unused BB pilots. They are not measured times to attainment.

| Feller | Target | MC+CV steps / N / R | RMSE / seconds | BB steps / N / R | RMSE / seconds |
|---|---:|---|---|---|---|
| 3.20 | .010 | 8 / 16384 / 17 | .00713 / .504 | 8 / 1024 / 8 | .00741 / .058 |
| 3.20 | .002 | 8 / 65536 / 66 | .00239 / 4.68 | 8 / 4096 / 10 | .00168 / .102 |
| .48 | .010 | 8 / 4096 / 41 | .00953 / .318 | 8 / 1024 / 11 | .00878 / .076 |
| .48 | .002 | 32 / 4096 / 1447 | .00155 / 37.65 | 32 / 4096 / 73 | .00235 / 2.75 |

![Selected designs and projected error](../../reports/advanced/joint/budget.png)

For Feller .48, the eight-step bias alone exceeds .002 in absolute value.
Increasing N cannot remedy that ideal-grid error. Both methods miss one
strict target in the diagnostic. There is no demonstrated uniform optimizer.

## Reproduction and independent review

GitHub [876b18c](https://github.com/MedeiroszJoao/Risk-manage/commit/876b18c3436ac4c92672708fa911b109f1f3aaea)
froze the pilots, protocols and kernels before confirmation. Execution used
local snapshot commit fbe666e0d6db706ee21bf5f2e003e72331f773b6. GitHub and
local trees both equal b25d05d06aeb3ccf4f83650120cd045c5733095b. Commits
differ because publication preserved the actual GitHub parents. Each bundle
records both identifiers and SHA-256 digests for code, lock and protocol.
The PR head contains the reducers, reports and independent comparison tests.
No changes to Materials. [Materials](https://github.com/MedeiroszJoao/materials/tree/ce5bed807c262f8ee548f6727f85ae960759ae67)
ETH and coupled GBM notes motivated the common drivers. MIT and MC patterns
informed pilot isolation. Oxford, Itô and martingale CLT notes informed the
domain checks. Integrity, HPC, Carr–Madan and source registers informed
budget selection, separation of truncation and arithmetic, and transfer matrices.
The papers document source access limitations. No priority or peer-review claim.

Run from a clean Linux checkout of the PR head, with fresh ignored destinations.
For exact source provenance run the simulation loop at the frozen commit in
a separate checkout. The replay comparison test uses the committed archives.

~~~bash
uv sync --locked --all-extras
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/src:$PWD/scripts"
for s in sampling weak strong joint
do
  for label in confirm replay
  do
    python scripts/run_advanced.py "$s" "$label" || exit 1
    python scripts/verify_evidence.py "reports/generated/advanced/$s/$label/manifest.json" || exit 1
  done
done
pytest -q
ruff check src tests scripts
python scripts/advanced_sampling_analysis.py reports/advanced/sampling/confirm reports/generated/sampling-check
python docs/advanced/weak_figures.py
python docs/advanced/strong_figures.py
python scripts/advanced_budget_check.py
~~~

The final three scripts regenerate tracked tables and charts from the archives.
For a full rerun reduction use a disposable checkout and replace the archived
confirm and replay directories with the corresponding generated directories
after testing. Worker scheduling changes timings. The original study launched
four processes concurrently and ran replay after confirmation inside each.
Confirmation/replay elapsed seconds were 118.78/107.53 sampling, 41.35/45.78
weak, 60.16/59.63 strong and 15.50/14.42 joint. No independent evidence
is added by repeating seeds. The weak operator is deterministic.

Adversarial checks included a second calculation of two-step Laplace values
with adaptive innovation quadrature, investigation of both sides of the QE
switch, an explicit check of the stock martingale at q=1 that caught a missing
centering term in the draft, and refinement and family changes that invalidate
the tempting half-order vs first-order interpretation. The strong appendix
was checked for adaptation, the zero boundary and control of the cumulative
residual. The comparison test verifies raw CSV fields except timings and RSS,
plus all eight manifests. The reviewed arguments are internal mathematical
derivations. Hardware costs are observations from one environment.
