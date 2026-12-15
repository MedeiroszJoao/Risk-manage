# Claims, reproducibility and unresolved questions

[Main manuscript](QEM_WEAK_ASYMPTOTIC_EXPANSION.md) · [Bibliographic matrix](PRIOR_ART_AUDIT.md) · [Adversarial review](REVIEW.md)

## Scientific disposition

All internal mathematical results below retain the review status
**INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW**. The derivations were checked
within one research workflow. INTERNAL_PROOF_VERIFIED here means that the
specific steps were cross-checked internally. It gives no external guarantee.
Originality and logical validity are separate questions.

| Claim | Disposition | What would change the conclusion |
|---|---|---|
| CIR transform, affine reduction and QE-M construction | KNOWN_RESULT | Model or kernel changes |
| Moment matching at zero, symmetric product, semigroup regularity, smoothing and information barriers | PRIOR_ART_IDENTIFIED | Direct transfer checked separately for each theorem |
| Logarithmic strong bound and fixed-transform weak bound of PR 11 | INTERNAL_PROOF_VERIFIED | Review found no essential gap in the stated ideal regimes. Neither bound by itself yields the new coefficient |
| [Third cumulant identity](QEM_CUMULANT_DEFECT_ANALYSIS.md) | INDEPENDENT_DERIVATION | Algebra follows from variance matching. No claim of priority |
| [Interior symbol and time integral](QEM_WEAK_ASYMPTOTIC_EXPANSION.md) | POTENTIALLY_ORIGINAL | An equivalent centered kernel calculation or a flawed layer limit would change this assessment |
| [Smooth extension and splitting derivation](INDEPENDENT_PROOF_AUDIT.md) | INDEPENDENT_DERIVATION | Uses available regularity theory. No innovation claimed for semigroup regularity |
| [Layer occupation](BOUNDARY_LAYER_ANALYSIS.md) and fractional Laplace remainder | POTENTIALLY_ORIGINAL | The two-sided dimension-one result concerns the specified switch and variance marginal |
| Universal cubic residual after subtracting the quadratic term or Richardson | REFUTED | Dimension one gives a counterexample even on an analytic bounded test |
| [Pricing estimate](NONSMOOTH_PAYOFF_CONVERGENCE.md) | POTENTIALLY_ORIGINAL | Depends on independent orthogonal smoothing, positive initial variance and a stock-integrable tilt |
| [Strong bounds](QEM_STRONG_ALGEBRAIC_CONVERGENCE.md) | INDEPENDENT_DERIVATION | QE root stability and the terminal mean-square calculation are candidates for further priority checks |
| Production-grid evidence | NUMERICALLY_VERIFIED | Archived weak bias and independent references concern specified synthetic cases |
| Corrections, convergence of scaled errors and two-level comparison | EMPIRICALLY_CHARACTERIZED | Finite errors include integration and rounding effects |
| [Analytic Laplace sandwich](DETERMINISTIC_ERROR_CERTIFICATION.md) | INDEPENDENT_DERIVATION | Ten decimal enclosures conditional on the arithmetic assumptions, limited to the stated parameters |
| Nonzero price coefficient at any particular ATM strike and absolute priority | INCONCLUSIVE | Would require certified inversion and a wider bibliography respectively |
| Sharp low-index strong rate, general residual series, full matrix certification | OPEN_RESEARCH_PROBLEM | No claim for the endpoint of excluded moment ranges or for a full integer-power expansion |

**Conservative contribution.** An explicit signed weak coefficient for ideal
equal-weight Andersen QE-M with an occupation argument at the switching layer,
and a dimension-one example showing why that coefficient alone does not
justify a cubic residual. This formulation does not require a claim of
first discovery. The extensions to European claims and common-driver error
deserve separate scrutiny.

## Audit record

The original baseline is [PR 11](https://github.com/MedeiroszJoao/Risk-manage/pull/11)
at [d915777](https://github.com/MedeiroszJoao/Risk-manage/commit/d915777f3cea155415dfc0b5ea09e94a95d21f38)
with tree 389ca952f5eb87a41b4d9d8747da730b1701b1e4. The working snapshot
was identified by its tree. No historical CSV was changed. The provisional
labels in the baseline papers and maturity register supersede earlier
assertions of proof status. No modification to Materials or simulation code.

The direct log-MGF and product calculations agree. The joint stock
normalization matters even though the omitted centered-increment term
in an early pre-baseline draft cannot be detected by the forward alone.
A putative continuous cubic local coefficient at zero failed. So did a
universal cubic remainder. The switch destroys mean Lipschitz stability
in the atom regime. A raw inverse variance moment can diverge even on
Gaussian rows. Shifted moments or moments of the **exact** process avoid
that error. The strong result uses martingale interpolation and a separate
root comparison. Weighted contraction, conditional norm estimates and
the missing Brownian area were checked independently in the review.
The earlier empirical strong fits remain reference-sensitive.
Shared context prevents a claim of blinded replication. This is an
exploratory mathematical audit, with no new preregistered hypothesis test.

## Reproduction

From the PR root, use a disposable checkout to regenerate tracked outputs.

~~~bash
uv sync --locked --all-extras
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD/scripts"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/qem_precision.py
python scripts/qem_expansion.py
python scripts/qem_certificate.py
python scripts/qem_cancellation.py
python scripts/qem_coupled_limit.py
pytest -q
ruff check src tests scripts
~~~

The [data directory](../../reports/asymptotics) includes all new raw
aggregates. The expansion script consumes the frozen degree-14 radius-1.6
rows in [weak.csv](../../reports/advanced/weak/confirm/weak.csv). The
[baseline instructions](../advanced/README.md) regenerate that study.
The new scripts require no network or private market data. The accuracy
of binary64 differences near the rounding floor may vary with platform.
The tests include rational operator products, direct quadrature of the
defect integral using two-by-two matrix exponentials, a scalar Laplace
oracle, a boundary counterexample, and decimal enclosure checks.
