# Deterministic error certification

## A multistep enclosure independent of the matrix

**INDEPENDENT_DERIVATION · internal proof pending external review.** Take the CIR component alone with $\kappa,\theta,\xi,T,v_0>0$, $\delta=4\kappa\theta/\xi^2\ge4$, $h=T/n$, $d=e^{-\kappa h}$, $c=\xi^2(1-d)/(4\kappa)$ and $\lambda>0$ with $8c\lambda\le1$. We bound the **signed** bias of the ideal QE chain $U_j$ relative to the exact CIR for $f(v)=e^{-\lambda v}$. In this regime $\psi\le2/\delta$ and every row is quadratic. The marginal chain is unaffected by the martingale correction of the log price.

Write $m=dv+\delta c$, and let $a$ be the smaller root of $2ma-a^2=2mc-\delta c^2$. Then
$c/2<a<c$ by monotonicity of $2mx-x^2$ for $x<m$ and $m\ge\delta c$. At $x=c/2$ the deficit to the target is $(m-\delta c)c+c^2/4>0$.
Moreover $c-a=(\delta c^2-a^2)/(2m)\le\delta c^2/(2m)$.

### Step 1. Laplace ratio

For $r\ge0$ the logarithm of the conditional QE Laplace transform is
$-\log(1+2ar)/2-(m-a)r/(1+2ar)$. The CIR analogue replaces the first multiplier $1/2$ by $\delta/2$, $a$ by $c$ and $m-a$ by $m-\delta c$. For their difference $L_v(r)$, differentiation and the variance identity give

$$
L'_v(r)=
\frac{2r^2[(a-c)^3+(\delta-1)c^2(3a-c)]+8r^3(\delta-1)c^2 a^2}
{(1+2ar)^2(1+2cr)^2}.
$$

The bracket is positive by $a>c/2$ and $\delta\ge4$. The numerator is at most $4r^2(\delta-1)c^3(1+2cr)$. For a lower bound, omit the cubic term in $r$. The remaining numerator differs from $4r^2(\delta-1)c^3$ by at most $2r^2(3\delta-2)c^2(c-a)$. The reciprocal denominator is between $1-8cr$ and one. With $B(t)=4(\delta-1)c^3t^3/3$, integration gives for $0\le t\le\lambda$

$$
0\le L_v(t)\le B(t),\qquad
L_v(t)\ge B(t)(1-8ct)-\frac{\delta(3\delta-2)c^4t^3}{3m}.
$$

### Step 2. Shifted inverse moments

The unshifted inverse moment of a squared Gaussian with positive variance diverges, even when the noncentrality is large. It would be invalid to assume its finiteness here. Instead put $M_j=dU_j+\delta c$. As $\log(1+x)\ge x/(1+x)$ for $x\ge0$, the conditional transform above gives
$E_j e^{-z U_{j+1}}\le e^{-M_j z/(1+2cz)}$. Hence

$$
E_j e^{-z M_{j+1}}
\le (1+2cdz)^{-\delta/2} e^{-M_j dz/(1+2cdz)} .
$$

Here $e^{-\delta cz}\le(1+2cdz)^{-\delta/2}$. Iterating the fractional linear map gives
$E e^{-zM_j}\le(1+A_j z)^{-\delta/2}\exp[-M_0d^j z/(1+A_j z)]$
with $A_j=2cd\sum_{i=0}^{j-1}d^i$. Integrate in $z\ge0$ by Tonelli. The substitution $w=z/(1+A_jz)$ contributes $(1-A_jw)^{\delta/2-2}\le1$ in the transformed integrand, so

$$
E M_j^{-1}\le (M_0 d^j)^{-1}.
$$

### Step 3. Propagation and bias correction

Let $P$ be the exact CIR semigroup, $D_j=E[P_{T-jh}f(U_j)]$, $D_0=P_Tf(v_0)$, and $t_j$ the positive Laplace parameter in $P_{T-(j+1)h} f$. Thus $t_{n-1}=\lambda$ and $t_{j-1}=dt_j/(1+2ct_j)$. By the ratio identity,
$D_{j+1}=E[P_{T-jh}f(U_j)\exp L_{U_j}(t_j)]$. Therefore $D_j\ge D_0$ and $D_{j+1}\le D_j e^{B(t_j)}$. Using $e^L-1\ge L$, $P_{T-jh}f\le1$ and Step 2 yields the enclosure

$$
D_0\sum_j B(t_j)(1-8ct_j)
-\sum_j\frac{\delta(3\delta-2)c^4t_j^3}{3M_0d^j}
\ \le\ D_n-D_0\ \le\
D_0\left[\exp\left(\sum_j B(t_j)\right)-1\right].
$$

All sums run from zero through $n-1$. For fixed parameters, $M_0 d^j$ is bounded below by $e^{-\kappa T}v_0$ and $t_j\le\lambda$, so the width is $O(h^3)$. The smooth Riemann sum with $c=\xi^2h/4+O(h^2)$ gives independently

$$
D_n-D_0=h^2\frac{(\delta-1)\xi^6}{48}D_0
\int_0^T\left(\frac{\lambda e^{-\kappa s}}{1+\lambda\xi^2(1-e^{-\kappa s})/(2\kappa)}\right)^3 ds+O(h^3).
$$

The coefficient is strictly positive. Both subtracting this exact leading term and two-grid Richardson give an $O(h^3)$ residual bound **for this restricted test and regime**. A quadrature approximation of the coefficient requires error $O(h)$ or smaller to retain that bound. No third-order lower bound follows. These are estimator operations only.

## Computed enclosure

The [certificate program](../../scripts/qem_certificate.py) takes the exact decimal parameters of the safe synthetic example, $T=0.5$, $\kappa=2$, $\theta=0.05$, $\xi=0.25$, $v_0=0.04$, $\lambda=10$. It applies 60-digit outward decimal arithmetic. Basic operations use directed rounding, with products restricted to nonnegative arguments. The monotone exponential and logarithm use the correctly rounded nearest decimal result widened by one neighbor on each side. This relies on the Decimal implementation, with no overflow or underflow on the displayed grids. The matrix observations enter only after the bounds are computed.

[All ten enclosures](../../reports/asymptotics/certificate.csv) contain the corresponding archived decimal observations for degree 14 and radius 1.6. Selected results rounded outward follow.

| Steps | Lower | Upper | Archived bias, rounded | Bound on total absolute error of archived decimal |
|---:|---:|---:|---:|---:|
| 64 | 1.46815e-7 | 1.55837e-7 | 1.52734e-7 | 5.920e-9 |
| 512 | 2.41132e-9 | 2.42917e-9 | 2.42298e-9 | 1.166e-11 |
| 2048 | 1.51504e-10 | 1.51784e-10 | 1.51710e-10 | 2.057e-13 |

Run from the repository root with the locked environment.

~~~bash
python scripts/qem_certificate.py
pytest -q tests/test_qem_certificate.py
~~~

The last column bounds the difference between the recorded decimal and the mathematical bias by the greater distance to the two endpoints. This comparison covers all net numerical errors together. It supplies no bound for an individual error source in isolation and cannot detect compensating mistakes. The accessible-boundary example has $\delta=0.96$, outside this enclosure.

## Audit of the Nyström operator and inversion

The following budgets distinguish exact inequalities from unresolved numerical constants. They concern [the archived implementation](../../scripts/advanced_weak.py).

1. **Variance domain.** In a continuous killed-kernel comparison at radius $R$, the missed mass is at most $\Pr(\max_{j\le n}U_j>R^2)$. Since $d^{-j}U_j$ is a nonnegative submartingale, this is bounded by $d^{-np}E U_n^p/R^{2p}$ for integer $p\ge1$ by the maximal inequality. At $p=2$ the exact CIR second moment applies because the conditional first two moments agree at every state. This bound is uniform as $h$ decreases at fixed $T$ but can be loose. For weighted stock transforms with real tilt $1/2$ and log return, Cauchy–Schwarz bounds discarded contributions by $e^{bT/2}$ times the square root of the missed probability, with carry $b$ and the ideal martingale correction.
2. **Row tails.** Exact continuous quadratic rows lose at most $2\Phi(-10)$ under the folded normal cutoff, by the reverse triangle inequality. Exponential rows lose at most $e^{-49}$. The atom is retained. The union bound multiplies the larger tail by $n$. The code instead discards quadrature nodes using a search in sorted positive roots. To transfer the continuous tail bounds one must charge the difference between the cut integral and the cut rule. In particular, the node filter may cut a panel in half. One can compare a full-panel rule to the cut rule by summing the discarded positive weights times the density and an envelope of the continuation.
3. **Quadrature.** For panel length $\ell$ and degree $m$ with $m$ nodes, the Gauss–Legendre error is at most $\ell^{2m+1}(m!)^4\sup|g^{(2m)}|/[(2m+1)((2m)!)^3]$ on each smooth panel, by the monic Legendre polynomial remainder. Split at the true QE switch and use one-sided smooth extensions on each side. Here $g$ includes the density, the transform weights and the exact continuation. The root-variance panel width scales as $\sqrt h$, comparable to the quadratic row scale, so a positive power of $h$ does not follow just from that width. No enclosures of all such derivatives, switch-location errors or quadrature nodes were computed.
4. **Matrix propagation.** For a fixed computed matrix $A$ in exact arithmetic and exact continuations sampled at nodes $z_i$, define residuals $r_i=Az_i-z_{i+1}$. Then the final maximum error is at most $\|A\|_\infty^n e_0+\sum_{i=0}^{n-1}\|A\|_\infty^{n-1-i}\|r_i\|_\infty$, with initial norm error $e_0$. For a positive unweighted matrix with row sums at most $1+\eta$ the amplification is at most $e^{n\eta}$. The terminal mass residual at the initial state does not bound $\eta$. For the complex operator use absolute row sums of the combined left, transition and right factors. The implementation groups interior factors differently, so roundoff must be charged separately.
5. **Fourier truncation.** For the ideal discrete return at tilt $1/2$, conditioning on the variance trajectory and integrating the independent price noise bounds its modulus by $e^{bT/2}\exp[-(1-\rho^2)hv_0u^2/4]$ via the forward moment. For a positive cutoff $F$ and $a=(1-\rho^2)hv_0/4>0$, its call tail before the constant pricing prefactor is at most $e^{bT/2-aF^2}/(2aF^3)$, using $1/(u^2+1/4)\le F^{-2}$ and the Gaussian tail inequality. The corresponding digital multiplier replaces $F^{-2}$ by $1/(KF)$. Continuous-model tails must be added separately, for example by conditioning and applying the exact CIR integrated Laplace transform. The elementary discrete estimate deteriorates at fixed cutoff as $h$ decreases. The [payoff argument](NONSMOOTH_PAYOFF_CONVERGENCE.md) addresses asymptotic integrability. Explicit constants tight enough for machine-level certification of the Fourier tail and the finite-frequency integration rule remain outstanding.
6. **Rounding.** A real dot product of length $m$ under the usual relative-error model has conservative absolute error $\gamma_{2m}\sum |a_i b_i|$, $\gamma_j=ju/(1-ju)$ for unit roundoff $u$, $ju<1$ and no overflow or underflow. Real and imaginary components need separate bounds. This omits the construction of the matrix, special functions and sorting decisions. Subtracting two close transforms then scaling by $h^{-2}$ magnifies any absolute uncertainty correspondingly. No binary64 end-to-end interval claim is made for the rest of the archive.

The analytic sandwich bypasses all six sources in the restricted Laplace example. General operator certification remains **OPEN_RESEARCH_PROBLEM**. Refinement diagnostics elsewhere retain their previous empirical status.
