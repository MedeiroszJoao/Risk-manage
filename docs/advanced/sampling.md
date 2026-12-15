# Sampling Convergence and Computational Complexity of Randomized Quasi-Monte Carlo under Heston QE-M

## Abstract

Integrating the stock residual analytically reduced the sampling variance multiplied by worker time of a scrambled Sobol Brownian bridge by factors of 757 and 42 at 4,096 points in two synthetic contracts. The gain persisted even where the measured decay exponent decreased. Estimated control slopes fitted on independent net means did not consistently pay for their pilot. This paper evaluates finite budgets, conditional on eight QE-M steps.

## 1. Problem and assumptions

The half-year calls in [the registered design](sampling_protocol.md) have spot and strike 100, financing 3%, dividend yield 1% and initial variance .04. The triples of reversion speed, long variance and vol-of-variance are (2,.05,.25) and (1.5,.04,.5), with correlations −.65 and −.70. We refer to them by Feller ratio 3.20 (safe) and 0.48 (breach).

Write the continuous price as $C$, the ideal grid value as $I_h=\int_{[0,1]^d} f_h(u)du$, and the mean under a finite digital shift and midpoint map as $I_{h,52}$. Here $f_h$ maps componentwise inverse Gaussian quantiles through an optional orthogonal bridge and the [QE-M recursion](../research/QEM_MATHEMATICAL_VALIDATION.md) to a discounted call. For one randomized net let $Y_r=N^{-1}\sum_i f_h(U_{ri})$. The reported mean averages $R$ independent such values. The law of an individual digitally shifted point is uniform over digital cells under ideal shift bits. Thus the finite expectation is a midpoint sum before further rounding. No IID assumption applies within a net. Pseudo-random normal generation has its own finite arithmetic. A stock control centered at its ideal mean can inherit finite-implementation bias.

The inverse-normal derivative diverges near the cube faces. The strike gives a kink, the switch in variance law need not preserve the realization and the atom gives a flat region adjacent to a positive inverse tail. Conditioning removes the stock kink for strictly positive integrated residual variance, while variance-switch singularities remain. We cannot justify bounded Hardy–Krause variation or square-integrable mixed first derivatives. Nominal dimension grows as $2T/h$ directly and $T/h$ after conditioning.

### An integrability check for these grid laws

Let $d_0=e^{-\kappa h}$, $c=h(1-\rho^2)/2$, $m=d_0v+\theta(1-d_0)$, $H=c(v+v')$, $A=\rho(1+\kappa h/2)/\xi-h\rho^2/4$ and $M=E[e^{Av'}\mid v]$. The stock update multiplies by $e^{(r-q)h+Av'-\log M-H/2+\sqrt H Z}$ with independent standard normal $Z$. Take $B=c-2Ad_0>0$. After integrating $Z$, Jensen gives

$$
E[(S')^2e^{Bv'}\mid S,v]/S^2
=e^{2(r-q)h+cv-2\log M} E[e^{(2A+c+B)v'}\mid v]
\le e^{2(r-q)h-2A\theta(1-d_0)+Bv}.
$$

Indeed $A<0$ and $2A+c+B$ equals −.61466 and −.23181 respectively at $h=1/16$. Iterate eight times from finite deterministic inputs. This proves finite second moments for stocks, calls and, by conditional Jensen, conditional means under the ideal grid. It supports variance ANOVA. No fourth-moment statement or Gaussian net-mean limit follows. For IID MC, finite variance and independence directly yield SD proportional to $N^{-1/2}$.

## 2. Algorithms and statistical methods

The [runner](../../scripts/advanced_sampling.py) compares ordinary MC, reflection with pair averages (AV), chronological Sobol, blockwise bridge (BB), bridge with alternating variance and stock coordinates (Interleave), chronological conditional Sobol (Cond) and conditional bridge (CondBB). Conditional pricing accumulates the conditional forward and total residual variance, then applies a lognormal call expectation. The two direct blocks become one variance block. SciPy LMS plus shift uses base-two samples and 52-bit cell midpoints. The benchmark is a comparison of estimators, including the reduced dimension and smoothing acquired together.

For discounted stock deviation $X$ and call $Y$, minimizing $\operatorname{Var}(\bar Y-b\bar X)$ gives $b_*=\operatorname{Cov}(\bar Y,\bar X)/\operatorname{Var}(\bar X)$ when the denominator is positive. The ratio measured across 12 independent training means includes cross-point terms that path covariance omits. Compare it to covariance within one training draw. Coefficients are clipped to ±4 with zero fallback. The pilot is independent of all 24 valuation estimates per cell. Controlled comparisons condition on the realized pilot, including the cost of obtaining its samples. The net fit reuses the first draw of the path fit, with its small path-fit overhead included, while the final scalar net regression and post-hoc arithmetic are excluded. Pilot estimation risk across repeated training sets is not identified.

For each method and power use independent replicates and unbiased sample variance. Worker cost includes normal generation, ordering, simulation and pricing. Preparation records generation only. The bridge is charged in simulation. Time × variance is proportional to sampling MSE under equal amortized worker time for independent repetitions. Regress log₂ SD on log₂ N, negating the slope. Weight by inverse bootstrap variance of log₂ SD. Resample complete observations, retaining time and control pairing, holding weights fixed. This does not correct finite-sample log bias, weight estimation or serial load effects. The two primary comparisons use 97.5% percentile intervals each. Other intervals are descriptive 95% pointwise intervals. [Protocol](sampling_protocol.md) documents power, stopping, and the budget cap.

For a standard Gaussian vector $Z$ and independent copy, let $Z^u$ retain coordinates in $u$ and replace the rest. Then $1-E[(f(Z)-f(Z^u))^2]/(2\operatorname{Var}f)$ is the closed share for $u$ by conditional independence. Prefix shares estimate truncation dimension. Sum the complementary total effects to estimate the average interaction order $E[D]$, where $P(D=k)$ is the fraction of orthogonal ANOVA variance at order $k$. Since $P(D>j)\le(E[D]-1)/j$, the plug-in upper diagnostic for 99% superposition is the smaller of nominal dimension and the rounded-up ratio to .01, floored at one. Sampling uncertainty in this ratio can be large. Singleton shares are summed using paired covariance differences. This assesses the ideal Gaussian integrand rather than the deterministic point set.

## 3. Results

| Raw method | α at 3.20 [95%] | α at 0.48 [95%] |
|---|---:|---:|
| MC | .531 [.484,.576] | .533 [.489,.574] |
| AV | .486 [.447,.529] | .486 [.442,.527] |
| Sobol | .615 [.565,.665] | .619 [.572,.673] |
| BB | .757 [.704,.805] | .719 [.674,.763] |
| Interleave | .821 [.776,.869] | .690 [.642,.736] |
| Cond | .880 [.836,.924] | .648 [.607,.688] |
| CondBB | 1.032 [.976,1.084] | .662 [.619,.706] |

![Sampling dispersion against valuation points and time](../../reports/advanced/sampling/results/sampling.png)

[All global, tail and adjacent estimates](../../reports/advanced/sampling/results/rates.csv) show instability for raw Interleave at 3.20 and chronological Sobol and Cond at 0.48. The corresponding last-three slopes fall to .613, .446 and .450. For CondBB the tail estimates are 1.009 [.880,1.140] and .619 [.487,.751]. An exponent near one over this range does not establish an asymptotic law.

At power 12 the raw BB / CondBB [variance × time ratios](../../reports/advanced/sampling/results/ratios.csv) were 756.64 [300.44,2023.27] and 42.23 [17.22,111.49]. Both lower endpoints exceed one. Raw SD fell from .005489 to .000260 and from .009347 to .001462. At ratio 0.48 the conditional advantage comes primarily from a lower scale, despite a numerically smaller fitted exponent. The path-control / net-control cost-adjusted ratios for CondBB were 1.37 [.87,2.38] and .89 [.59,1.39]. For direct BB at 3.20 the ratio was .612 [.464,.782]. Twelve training nets offered no reliable general gain. At fixed $RN=2^{18}$ the lowest projected raw sampling SE in both cases was CondBB at $N=65536,R=4$. This projection from [cell variances](../../reports/advanced/sampling/results/cells.csv) neither validates four-scramble intervals nor accounts for grid error. Total elapsed time was 118.78 s, replay 107.53 s. Peak RSS among recorded net workers was 197420 KiB, a process high-water mark.

[Dimension estimates](../../reports/advanced/sampling/results/dimensions.csv) give 99% truncation dimensions 16/16 for chronological direct, 10/14 for BB and 1/4 for CondBB in safe/breach order. Interleaving increases the first two shares from .263/.200 to .977/.867. The conditional bridge first coordinate alone contributes .991/.954. Its mean interaction orders are 1.010 (block SE .007) and 1.026 (.005), yielding plug-in superposition diagnostics 1 and 3. The first lies close to a threshold and cannot establish exact dimension one.

[Outer coverage](../../reports/advanced/sampling/results/coverage.csv) ranged from 92.5–97.5% for Student intervals, 91.25–95% for normal intervals and 85–95% for percentile bootstrap. At 1,024 points with eight scrambles in breach the percentile interval covered 68/80 (Wilson 75.6–91.2%) versus 75/80 for Student. Changing the independent eight-step proxy by two proxy SE changed that percentile rate by at most 1.25 percentage points. The robust sign interval uses a binomial order-statistic pair for the median. Its hits against a mean proxy require symmetry to interpret as mean coverage. Sample absolute skewness was at most .118, excess kurtosis reached .839 and the most extreme observation was 5.10 sample SD from its center. Relative scatter in estimated SE was .27–.31 at eight scrambles versus .14–.19 at 24. Nested group sizes share data. Neither these comparisons nor the proxy sensitivity establish exact coverage.

## 4. Adversarial checks, limitations and reproduction

An independent CSV reduction using sample variance and arithmetic mean cost reproduced both primary ratios from 3,024 unique role keys. Replay changed them to 675.70 and 56.69, preserving direction. Outer observations and ANOVA rows agreed byte-for-byte after decompression. This tests implementation reproducibility on the same machine, not independent external replication. The time comparison depends on worker contention. The ANOVA estimates can be noisy, and smaller effective dimension need not imply a steeper power law. Interleaving is a counterexample to inferring reliable time gains solely from larger initial shares. Grid-biased estimates cannot resolve continuous prices by arbitrarily increasing N. Pilot exploration and confirmation used disjoint streams.

From the locked repository root run the common advanced runner for sampling, then reproduce the [analysis](../../scripts/advanced_sampling_analysis.py) with

    python scripts/advanced_sampling_analysis.py reports/advanced/sampling/confirm reports/generated/recomputed-I

To regenerate the design pilot run the sampling module as a script in a disposable checkout. It writes the pilot at the archived path. Neither clocks nor gzip headers are deterministic.

## 5. Literature and applicability matrix

| Primary source and location | Domain and transfer | Evidence / status |
|---|---|---|
| [Niederreiter, ch. 4](https://epubs.siam.org/doi/10.1137/1.9781611970081.ch4), [Dick and Pillichshammer, preface](https://doi.org/10.1017/CBO9780511761188.001) | Digital nets on cubes, background only. Book access limited to records and excerpts. | Base-two design and replay, NUMERICALLY_VERIFIED |
| [Owen, Error estimation for quasi-Monte Carlo, pp. 4–5](https://arxiv.org/pdf/2501.00150), [scrambled net variance](https://statistics.stanford.edu/technical-reports/scrambled-net-variance-integrals-smooth-functions) | Deterministic discrepancy bound needs bounded variation. Smooth nested scramble results do not automatically apply to LMS plus shift or the transformed call. | Empirical SD powers, EMPIRICALLY_CHARACTERIZED. Asymptotic exponent OPEN_RESEARCH_PROBLEM |
| [L’Ecuyer, Nakayama, Owen and Tuffin, WSC 2023, p. 4](https://www.iro.umontreal.ca/~lecuyer/myftp/papers/wsc23boot-cor2024.pdf), indexed passages | Independent net means for approximate Student inference. Our percentile method differs from bootstrap t. | Outer intervals, EMPIRICALLY_CHARACTERIZED |
| [The effective dimension and quasi-Monte Carlo integration](https://doi.org/10.1016/S0885-064X(03)00003-7), publisher record | Product-measure square-integrable functions. Conditional covariance and tail bounds derived here. | Finite ideal-grid second moments INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW under stated inequalities. Exact superposition INCONCLUSIVE |
| [Glasserman, Monte Carlo Methods in Financial Engineering](https://doi.org/10.1007/978-0-387-21617-1), variance reduction overview | Finite variance and nonzero control variance for covariance ratio. Pair or whole-net unit matters. | Net-control advantage INCONCLUSIVE. Primary conditional sampling gains STATISTICALLY_CONFIRMED under registered approximate inference |
