# Resolving small time-step bias in Heston QE-M and measuring the cost of randomized Sobol pricing

*Computational research report · RISK-MANAGE · December 2026*

## 1. Abstract

We study two sources of error in European option simulation under stochastic volatility.
Conditional integration of the independent stock shock, coupled grids, reflection and
pilot controls resolve negative eight-step price errors in two synthetic contracts.
Simultaneous intervals for all 14 grid biases lie inside one basis point of spot.
Neither sequence supports estimation of a weak order. At fixed discretization, empirical
standard deviations decline faster under scrambled Sobol with a Brownian bridge than
under ordinary Monte Carlo in both primary cases. The efficiency gain depends on
dimension and simulation regime. Pilot estimation sometimes increases cost-adjusted variance.

## 2. Introduction

Earlier replicated simulations could not distinguish small time-step errors from
sampling variation. There are two different decisions. Is an approximate expectation
close enough to the continuous price? How cheaply can it be estimated? The first
requires a separate pricing reference. The second can use dispersion about the
discretized mean, even when that mean differs materially from the continuous price.

## 3. Related literature

Heston [1] supplies the affine pricing benchmark. Andersen [2] matches moments of
the conditional square-root transition and corrects stock drift under its approximate
law. Lewis [3] motivates the shifted inversion. The estimator design uses control and
antithetic principles [4,11], Sobol digital nets [5] and independent randomizations
[6,12]. We use the full truncation alternative [8] and consider the requirements of
exact simulation [7]. Weak expansions [9] motivate a search for stable asymptotic
behavior. Their hypotheses are not assumed for a switched transition, an attainable
boundary and a kinked payoff. This report is a numerical evaluation of existing ideas.

## 4. Mathematical foundations

Write $C=E_Q[e^{-rT}(S_T-K)^+]$ and denote the ideal grid value by $C_g$.
If $P_g$ is a single replicated estimate and $C^*$ the reference, then

$$
P_g-C^*=(P_g-E P_g)+(E P_g-C_g)+(C_g-C)+(C-C^*).
$$

The terms separate randomization, implementation including finite digit depth,
discretization and reference error. Empirical bias combines the last three.
The martingale adjustment normalizes the conditional growth by the exponential
moment of the approximate variance transition. A Gaussian residual conditionally
independent of all variance draws can then be priced analytically. See the
[derivation and numerical domain](QEM_MATHEMATICAL_VALIDATION.md).

## 5. Numerical methods

A 50-digit ODE and quadrature regression fixture anchors the historical cases.
We add a precision ladder, doubled cutoffs and independent double-precision adaptive
inversion. For the time study a scrambled variance net is reflected and transformed
on a common hierarchy. Pair means yield pilot slopes. Direct benchmarks instead
simulate both Gaussian blocks and use stock payoffs. The bridge samples the terminal
Brownian value first and fills conditional midpoints. Its [orthogonality check](RQMC_MATHEMATICAL_VALIDATION.md)
is independent of performance. FTE uses the positive part of an auxiliary state in
both variance drift and diffusion.

## 6. Experimental design

The [frozen protocol](NUMERICAL_RESEARCH_PROTOCOL.md) followed ten pilot estimates
per primary regime. Both ATM calls use spot 100, maturity 0.5, rates 3% and 1%
for financing and dividends. In order $(v_0,\kappa,\theta,\xi,\rho)$ the inputs are
$(.04,2,.05,.25,-.65)$ and $(.04,1.5,.04,.50,-.70)$, giving Feller ratios
3.20 and 0.48. Temporal refinement uses 40 independent estimates per level
from 8 to 512 steps. A separately seeded eight-step reference uses 64 replications
of 131072 conditional valuations. The direct study compares four generators,
each with and without stock control, across six sample budgets and three time grids
in a stratified design. Four additional scenarios probe the Feller boundary,
positive correlation and long maturity, low starting variance with high volatility
of variance, and short maturity. [Inputs and reference diagnostics](../../reports/heston/reference/rows.csv.gz)
identify each case.

## 7. Statistical methodology

We estimate independent-replication variance with divisor $R-1$ and continuous
empirical mean squared error with divisor $R$. Thus

$$
\widehat{\mathrm{RMSE}}^2=(\bar P-C^*)^2+(1-1/R)s^2.
$$

A fresh, independent coefficient pilot within every replicate propagates its
variability. The variance of a paired difference retains the cross-grid covariance.
Two-sided studentized intervals use nominal family error .05 divided among 26 tests.
Equivalence requires containment in the prespecified margin after reserving reference
sensitivity. Pointwise bootstrap intervals describe log SD slopes. Timing ratios,
stock diagnostics and secondary comparisons are exploratory.

## 8. Results

| Ratio | Continuous value | Eight-step proxy (SE) | Paired-design eight-step bias [simultaneous 95%] |
|---|---:|---:|---:|
| 3.20 | 6.25052138 | 6.24992550 (0.00000265) | −0.000573 [−0.000755, −0.000391] |
| 0.48 | 5.67684602 | 5.67464538 (0.00002483) | −0.002182 [−0.002678, −0.001686] |

The independent proxy agrees in sign and scale. Only the coarsest absolute biases
resolve under the simultaneous rule. Three adjacent differences resolve.
The [time results](QEM_CONVERGENCE_FINAL.md) show why refinement alone provides
insufficient evidence for a power law. Across the six budgets, fitted SD exponents
for plain MC were −0.501 and −0.520. Chronological Sobol gave −0.610 and −0.615.
The bridge gave −0.830 and −0.702. See [intervals and sensitivity](RQMC_CONVERGENCE_FINAL.md).

![Time refinement](../../reports/heston/results/weak.png)

## 9. Computational efficiency

At 4096 points and eight steps, the raw bridge used more time per estimate but
reduced variance × time relative to ordinary MC by observed factors of roughly
265 and 42.5. It also beat the controlled bridge on that metric in both cases.
At 32 steps in the stress scenario, controlled antithetic MC had the lower
variance × time of the two. Controlled FTE was faster there but had an estimated
bias of 0.470. [Cost tables](MC_RQMC_COMPARATIVE_STUDY.md) separate time, sampling
dispersion, continuous RMSE and pilot costs.

![Direct sampling comparison](../../reports/heston/results/sampling.png)

## 10. Discussion

The direction of the eight-step error is statistically detectable while its size
is economically small under the specified budget. Coupling improves local power
because shared smooth components cancel in adjacent differences. The stock control
can explain much of path-level variation but little residual variation across nets
whose low-order structure already integrates that component well. This is a plausible
mechanism for the observed reversals, not an identified causal decomposition.

## 11. Limitations

The study does not identify a strong coupling to exact CIR paths, a universal
asymptotic order or general efficiency ranking. Marginal Gaussian validity does not
provide a pathwise reference. Neither quadrature diagnostics nor empirical scatter
certify floating-point error. Timings reflect a shared six-worker Linux run.
Coverage depends on studentization and replicate tails. No market data were used.

## 12. Reproducibility

[Commands, commit reconciliation, failure ledger and limitations](RESEARCH_LIMITATIONS.md)
link the [stage bundles](../../reports/heston) to the frozen tree, seeds and lockfile.
A separate standard-library reduction checks the main tables inside pytest.
SHA-256 checks preserve bytes. Independent operator replication remains open.

## 13. Conclusion

For these two contracts the precision gain from conditional integration and pairing
made a small coarse-grid error measurable. Eight steps already met the stated budget.
For stricter tolerances the bias matters because randomization can drive sampling
variation below it. Choose a grid against the pricing budget before optimizing
the generator against run time.

## 14. References and traceability

The table specifies the source material checked and limits each inference to the
corresponding evidence. Some primary records were accessible only as abstracts,
excerpts or catalogues. Formula checks rely additionally on the independent
derivations and experiments above.

| Primary source and access | Assumption → implementation | Test → evidence → permitted inference |
|---|---|---|
| 1. Heston (1993), [A Closed-Form Solution for Options with Stochastic Volatility](https://doi.org/10.1093/rfs/6.2.327), publisher abstract | Affine risk-neutral law → Riccati and `heston_characteristic_function` | Normalization, forward, ODE fixture → reference bundle → transform consistency on sampled contours |
| 2. Andersen (2008), Simple and efficient simulation of the Heston stochastic volatility model, [author's 2006 working version](https://www.maths.univ-evry.fr/pages_perso/crepey/Finance/andersen%20vol%20sto.pdf), section 3.2 and Proposition 9 as indexed | Conditional moments and finite MGF → `_qe_step` | Moment, pole and stock tests → temporal and rejection records → conditional correction in admissible domain |
| 3. Lewis (2001), [A Simple Option Formula](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=282110), abstract and paper excerpts | Integrable shifted transform → `_lewis_call` | Precision, cutoff and Black–Scholes checks → reference rows → numerical scale on selected calls |
| 4. Glasserman (2004), [Monte Carlo Methods in Financial Engineering](https://doi.org/10.1007/978-0-387-21617-1), publisher overview | Known control mean, independent pilot → `_beta` | Replication and cost checks → efficiency table → conditional usefulness |
| 5. Sobol (1967), [On the distribution of points in a cube](https://www.mathnet.ru/php/archive.phtml?jrnid=zvmmf&option_lang=eng&paperid=7334&wshow=paper), original record | Digital integration → `_sobol_normals` | Dyadic schedules and replay → slopes → finite-budget observations |
| 6. Owen, [Scrambled Net Variance for Integrals of Smooth Functions](https://statistics.stanford.edu/technical-reports/scrambled-net-variance-integrals-smooth-functions) and [Practical quasi-Monte Carlo integration](https://artowen.su.domains/mc/practicalqmc.pdf), record and independent-replication material | Independent randomizations → `interval` | Between-scramble test → sampling table → approximate SE only |
| 7. Broadie & Kaya (2006), [Exact Simulation](https://www.columbia.edu/~mnb2/broadie/Assets/broadie_kaya_exact_sim_or_2006.pdf), algorithm steps 1–4 | Conditional integrated variance must be sampled → feasibility review | No path oracle tested → no exact simulation or strong claim |
| 8. Lord, Koekkoek & van Dijk (2010), [A Comparison of Biased Simulation Schemes](https://papers.tinbergen.nl/06046.pdf), working-paper truncation table | Positive part in both coefficients → `evaluate(euler=True)` | Constant-variance step → robustness records → case-specific RMSE |
| 9. Talay & Tubaro (1990), [Expansion of the global error](https://doi.org/10.1080/07362999008809220), publisher excerpt | Regularity required for expansion → prespecified resolution test | Finest grids unresolved → no weak exponent |
| 10. ETH Zürich [401-4657-00L](https://www.vvz.ethz.ch/Vorlesungsverzeichnis/sucheLehrangebot.view?abschnittId=122779&ansicht=2&lang=en&seite=0&semkez=2026W), course catalogue only | Weak versus strong → `temporal` | Paired replay → differences → expectations only |
| 11. Kogan, MIT [15.450 lecture 3](https://ocw.mit.edu/courses/15-450-analytics-of-finance-fall-2010/4fa033082ff5ee58722a67fe81f0dce7_MIT15_450F10_lec03.pdf), antithetic variates | Symmetric shocks → `_pair` | Independent reductions → benchmark rows → variance reduction measured per regime |
| 12. [SciPy Sobol documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.Sobol.html), API and scrambling notes | LMS plus shift → base-two nets | Replay and bridge basis tests → 8–128 step benchmarks → implementation-specific evidence |

The [Materials snapshot](https://github.com/MedeiroszJoao/materials/tree/ce5bed807c262f8ee548f6727f85ae960759ae67)
informed this matrix through its governance, formula, primary-source and requirement
registers. The ETH and MIT notes, MC patterns and coupled GBM exercise motivated error
separation and pairing. The Oxford first pass, multidimensional Itô and martingale CLT
notes informed measure and inference boundaries. The Carr–Madan reproduction,
statistical integrity and HPC notes motivated separate truncation checks, multiplicity
control and measured costs. These internal notes are not primary theorem verification.
