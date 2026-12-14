# Strong Convergence and Brownian Coupling of Numerical Approximations to the CIR and Heston Processes

## Abstract

Two Brownian drivers couple QE-M, full truncation Euler (FTE) and a Lamperti
implicit scheme. Under identical shocks, terminal variance RMS discrepancy in the
Feller 3.20 case scales with apparent exponent 0.498 against FTE and 1.002 against
the implicit approximation. The reference sensitivity test rejects all ten fits
as estimates of a continuous strong order. We separate interior consistency from
the unresolved quantitative rate near the attainable boundary.

## 1. Problem and hypotheses

On the usual augmented filtration of independent Brownian motions $W,B$, fix
$T,v_0,\kappa,\theta,\xi>0$, $|\rho|<1$, constant rates and $X=\log(S/S_0)$.

$$dV=\kappa(\theta-V)dt+\xi\sqrt V dW,\quad
dX=(r-q-V/2)dt+\sqrt V(\rho dW+\sqrt{1-\rho^2}dB).$$

Given nonnegative CIR weak existence, the diffusion modulus $\xi\sqrt{|x-y|}$
has divergent inverse-square integral at zero. Together with Lipschitz drift
this yields pathwise uniqueness under the scalar Yamada–Watanabe criterion
and hence a strong solution. The stock follows by stochastic integration.
The scale density is proportional to $v^{-\nu}e^{2\kappa v/\xi^2}$,
$\nu=2\kappa\theta/\xi^2$. Zero is inaccessible for $\nu\ge1$ and attainable
for $\nu<1$. At positive fixed times the CIR density behaves as $C v^{\nu-1}$
near zero by the noncentral chi-square law. Negative moments of order $a$
require $a<\nu$. Finite positive polynomial moments do not automatically give
exponential integrability of the approximate log stock.

## 2. Common-driver construction

Set $Z=\Delta W/\sqrt h,U=\Delta B/\sqrt h$ at every step. This **defines**
the coupling. Updates are adapted at the next node, have the required conditional
laws and use the same drivers as the strong solution. Each coarse normal is the
sum of fine normals divided by the square root of block size. Inverting a CIR
transition or using Broadie–Kaya alone would not recover this Brownian path.

Write $d=e^{-\kappa h}$, $m=dv+(1-d)\theta$,
$s^2=\xi^2(1-d)(dv+(1-d)\theta/2)/\kappa$, $\psi=s^2/m^2$.
On any compact $K=[\epsilon,R]\subset(0,\infty)$, $\psi=O_K(h)$, so the
quadratic branch applies for small steps. Its scale
$a=m(1-\sqrt{1-\psi/2})=\xi^2h/4+O_K(h^2)$ yields

$$V'-m=2\sqrt{a(m-a)}Z+a(Z^2-1)
=\xi\sqrt{vh}Z+(\xi^2/4)h(Z^2-1)+O_{L^p,K}(h^{3/2})$$

for fixed finite $p\ge1$. This agrees with scalar Milstein to the displayed
order. It does not supply the two-factor stock iterated integrals.
Set $A=\rho(1+\kappa h/2)/\xi-\rho^2h/4$, $H=h(1-\rho^2)(v+V')/2$,
$L=\log E[e^{A(V'-m)}|v]$. The stock log increment is
$(r-q)h+A(V'-m)-L-H/2+\sqrt H U$.
Expansion of the quadratic MGF gives $L=A^2s^2/2+O_K(h^2)$ and thus
$E[\Delta X|v]=(r-q-v/2)h+O_K(h^2)$. Rationalizing the difference
$\sqrt H-\sqrt{h(1-\rho^2)v}$ gives $O_{L^p,K}(h)$.
Each component differs from Euler by a residual of conditional mean $O_K(h^2)$
and conditional second moment $O_K(h^2)$. For $v=O(h)$ the mixture may replace
the quadratic law. Its quantile with an atom lacks the same interior expansion.

### Restricted argument · FORMAL_DERIVATION

For $\nu\ge1$ in exact arithmetic the following argument supports convergence
in probability on common nodes and an $L^2$ upgrade without a global rate.
The separate [coupling analysis](COUPLING.md) uses square-root stability to extend qualitative grid convergence to accessible zero without assigning a rate.

1. Extend Euler coefficients by clamping the variance argument to $K$.
   Add the residual evaluated at the clamped argument to the Euler increment
   to construct extended QE. Leave the state itself unclamped. Each extension
   agrees with the original up to grid exit. For the error $e_j$ between
   extended schemes, conditional drift differences are bounded by
   $Ch|e_j|+Ch^2$, and conditional second moments of martingale increments
   by $Ch|e_j|^2+Ch^2$ by Lipschitzness. Cauchy–Schwarz for summed drift
   and Doob's square inequality give $D_n\le C_K(h+h\sum_{j<n}D_j)$ for
   $D_n=E\max_{i\le n}|e_i|^2$. Discrete Gronwall gives $O_K(h)$.
   Bounded Lipschitz extended Euler satisfies the same estimate against
   the extended SDE by its mean-square increment bound, Itô isometry,
   maximal inequality and Gronwall.
2. On exact paths in $[2\epsilon,R/2]$, extended exact and original paths
   coincide by uniqueness. Exit by extended QE then requires maximum error
   at least $\min(\epsilon,R/2)$. Its probability tends to zero at fixed
   cutoff on that event. The true continuous variance stays positive and
   finite almost surely. Expand the compact after taking $h\to0$ to obtain
   convergence in probability.
3. Here $\psi\le1/\nu\le1$, so the quadratic law applies globally at threshold
   1.5. Since $s^2\le Ch(v+h)$ and $a\le s^2/(2m)\le Ch$, the centered
   innovation $D=V'-m$ satisfies $E[|D|^p|v]\le C_p[h(v+h)]^{p/2}$ for
   $p\ge2$. The centered quadratic log MGF is bounded by $Ch(v+h)$ by
   Taylor's inequality when $2|A|a\le1/2$. Expanding $(m+D)^4$ gives
   $E[(V')^4|v]\le (1+Ch)v^4+Ch$ and thus uniform nodal fourth moments.
   Summed drift has bounded fourth moment by Jensen. Discrete BDG bounds
   the fourth moment of the martingale maximum by
   $C E(\sum D_j^2)^2\le Cn\sum E D_j^4=O(1)$. The same estimates apply
   to $A D+\sqrt H U$ and log drift using the MGF bound. Exact processes
   have bounded fourth moments of their suprema by linear growth, localization
   and continuous BDG. Uniform integrability upgrades convergence of the grid
   maxima of absolute errors to $L^2$. Trapezoid integration follows in
   $L^2$ by continuity and domination. Exponentiation gives convergence in
   probability alone by this argument.

The constants depend on the cutoff. Neither a quantitative global rate nor
a proof for accessible zero follows from this localization.

## 3. Literature, transfer matrix and algorithms

| Primary source | Conditions, norm and result | Application |
|---|---|---|
| [Cozma & Reisinger, Thm 1.1](https://arxiv.org/pdf/1704.07321) | Positive CIR inputs, $\nu>3$, $2\le p<\nu-1$. FTE order 1/2 in $\sup_t\|V_t-\bar V_t\|_p$ | Variance reference at nodes for short and safe. Supremum outside norm |
| [Alfonsi, Thm 2](https://arxiv.org/pdf/1206.3855) | $\nu>2$, $1\le p<2\nu/3$, positive start, here $\kappa>0$. Order one in $L^p$ of time maximum | Implicit variance at nodes, $p=2$ only for short and safe. Constants unavailable |
| [Hefter & Jentzen, Thm 1](https://arxiv.org/pdf/1702.08761) | $0<\nu<1$, terminal $L^1$ error of any Borel map of $N$ equidistant Brownian observations at least $c N^{-\nu}$ | Constrains QE variance for breach and stress. Also restricts $L^2$ by Jensen. No upper rate |
| [Cozma & Reisinger, §§2–3](https://arxiv.org/pdf/1706.07375) | Path-dependent Euler models with coefficient and moment/horizon restrictions | No transfer of Euler stock theorem to QE |
| Yamada & Watanabe (1971), On the uniqueness of solutions of stochastic differential equations | Scalar diffusion modulus and drift regularity | Well-posedness only |
| [Higham](https://doi.org/10.1137/S0036144500378302), [Kloeden & Platen](https://doi.org/10.1007/978-3-662-12616-5) | Common-noise GBM checks | Article excerpts and book catalogue only |
| [Andersen §§3–4](https://www.maths.univ-evry.fr/pages_perso/crepey/Finance/andersen%20vol%20sto.pdf), [Broadie & Kaya §2](https://www.columbia.edu/~mnb2/broadie/Assets/broadie_kaya_exact_sim_or_2006.pdf) | QE normalization and distributional simulation | Neither supplies this pathwise error |

The [protocol](strong_protocol.md) fixes budgets, case order and seeds.
For GBM with $S_0=1,\mu=.06,\sigma=.30,T=1$, compare Euler and Milstein
to $\exp(.015+.30 W_1)$ under identical increments. For Heston the first
reference uses FTE with raw auxiliary variance and positive part in drift
and diffusion. The second evolves $Y=\sqrt V$ with drift
$(4\kappa\theta-\xi^2)/(8Y)-\kappa Y/2$ and diffusion $\xi/2$.
Solve the backward drift quadratic for its positive root when $\nu>1/2$.
Both references use left Euler for log spot and left sums for integrated
variance, sharing quadrature error. QE uses trapezoidal variance.
By reverse triangle inequality the absolute difference between proxy
discrepancy and true error is at most the reference error. Halving the
reference step measures sensitivity without certifying the remaining tail.

## 4. Results and statistical analysis

GBM RMS slopes were 0.4994 (Euler) and 1.0058 (Milstein). Each Heston case
used 24 independent batches of 256 paths. Pointwise 95% intervals resample
complete batches jointly across levels with 999 bootstrap draws.

| Case | Feller ratio | Terminal variance RMS slope vs FTE 2048 | vs implicit 2048 | FTE refinement ratio |
|---|---:|---:|---:|---:|
| short | 3.125 | .387 [.378,.396] | 1.003 [.997,1.010] | .997 |
| safe | 3.200 | .498 [.490,.507] | 1.002 [.993,1.010] | 1.002 |
| positive | 1.190 | .584 [.575,.591] | .935 [.927,.943] | 1.006 |
| boundary | 1.000 | .416 [.405,.428] | .886 [.871,.903] | 1.004 |
| breach | .480 | .247 [.233,.259] | — | .996 |
| stress | .072 | .024 [−.0004,.048] | — | 1.172 |

![Reference sensitivity](../../reports/advanced/strong/strong.png)

The last column divides the RMS difference of 1024 and 2048 reference
steps by the discrepancy of QE 256 against reference 2048. Even implicit
ratios ranged from .268 to .328. Every fit fails the .25 resolution gate.
The apparent half-order in safe is especially misleading. Changing only
the reference nearly doubles the exponent. In stress, the lower bound
above excludes an asymptotic terminal variance rate of 1/2 for this
information set, irrespective of any regression.

In safe the FTE discrepancy slopes for terminal log spot, spot, integrated
variance and joint grid maximum were .471, .474, .632 and .445. In stress
they fell to .041, .044, .038 and −.043. Joint error means the larger of
common-node maxima in variance divided by .04 and log spot divided by .2.
This is a grid statistic. Stock RMS remains a finite-sample diagnostic
without a uniform exponential-moment and tail audit for every scheme.

At 256 steps in breach, 60.16% of FTE reference paths reached values below
.005 at positive nodes. Conditional RMS discrepancy was .001379 versus
.000961 elsewhere. In stress all paths met this criterion, leaving no
far subgroup. These events depend on the reference and are not true CIR
hitting classifications. Conditional rows with an empty bootstrap denominator
are suppressed. No simultaneous inference is asserted.

## 5. Adversarial checks, limits and reproduction

The [stability table](../../reports/advanced/strong/stability.csv) records
changes from removing the first two grids, changing family and reducing
reference depth. For safe, dropping the first two grids changes the FTE
exponent by .255, versus .004 for implicit. Narrow bootstrap intervals
cannot absorb that discrepancy. The hypothesis that either reference
is numerically negligible at the finest comparison is unsupported.
**EMPIRICALLY_CHARACTERIZED** applies to proxy rates, **INCONCLUSIVE**
to true rates, **FORMAL_DERIVATION** to the restricted coupling argument.

From the locked checkout run python scripts/run_advanced.py strong confirm
and repeat with replay in a clean workspace with fresh destinations.
The [batch moments](../../reports/advanced/strong/confirm/batches.csv.gz)
and [norms](../../reports/advanced/strong/confirm/norms.csv) include L1 and
L2 records. Run python docs/advanced/strong_figures.py on the archived
confirmation. The common-driver regression is in tests/test_advanced_strong.py.
