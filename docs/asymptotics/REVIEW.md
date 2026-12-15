# Falsification checks and a fractional-order counterexample

This is an internal mathematical review. It does not establish scientific priority.
Use the notation $k,\theta,\xi,T>0$, $d=e^{-kh}$, $h=T/n$,
$c=\xi^2(1-d)/(4k)$, $\delta=4k\theta/\xi^2$, $m=dv+\delta c$,
$V$ for the exact CIR and $U$ for the ideal QE variance chain, both starting
at fixed $v_0\ge0$. $P,Q$ in the first section denote variance transitions only.

## Refutation of a cubic remainder after cancellation

**Proposition.** For $\delta=1$, the standard switch at $\psi=1.5$ and
$f(v)=e^{-\lambda v}$ with fixed $\lambda>0$, there exist $0<L<H<\infty$
depending on the fixed data such that, for all sufficiently small $h$,
$$
 Lh^{5/2}\le (Q_h^n-P_T)f(v_0) \le Hh^{5/2}.
$$
This gives zero coefficient at order two, disproves a general $O(h^3)$
remainder and does not assert convergence of the quotient at order $5/2$.
The proof is independent of the proposed general weak expansion.

**Local sign.** Write $y=m/c=1+dv/c\ge1$. Then $\psi=4/y-2/y^2$,
and the exponential layer is precisely $A_h=\{dv<c\}$. Elsewhere $a=c$
and the folded Gaussian square is exact. In the layer the QE weight
$w=2/(1+\psi)$ lies in $[2/3,4/5)$ and its third cumulant is
$m^3(6/w^2-6/w+2)$. Subtract the exact third cumulant $(24y-16)c^3$
to obtain
$$
 c^{-3}\Delta_3=\tfrac12 y^3-8+6/y\in[4\sqrt2-8,-1].
$$
Indeed the unique minimum is at $\sqrt2$ and the upper endpoint
is the limit at $2$ from below. The conditional fourth raw moments are
uniformly $O(c^4)$ by rescaling either law on $A_h$. The first two
moments agree. Taylor expansion of $e^{-zv}$ thus gives local error
$-z^3\Delta_3/6+O(c^4)$ there, uniformly on every compact positive
interval of $z$. For any $s\in[0,T]$ the exact continuation
$P_s f(v)=(1+2c_s\lambda)^{-1/2}
\exp[-v\lambda e^{-ks}/(1+2c_s\lambda)]$ uses such an interval,
where $c_s=\xi^2(1-e^{-ks})/(4k)$. The positive prefactor stays
bounded above and away from zero. Hence by telescoping there are
positive constants $l,u$ with
$$
 l h^3 N_h \le (Q_h^n-P_T)f(v_0)\le u h^3 N_h,\qquad
 N_h=\sum_{j=0}^{n-1}\Pr(U_j\in A_h).
$$

**Occupation.** Set $g(v)=\sqrt v$ and $D_h=Q_hg-\sqrt d\,g$.
In the layer
$$
 D_h/\sqrt c=\sqrt{\pi wy/4}-\sqrt{y-1}.
$$
This lies between positive constants because $\pi y/6>y-1$ on $[1,2]$.
Outside, with $r=\sqrt{dv/c}\ge1$, standard normal density $\varphi$
and cdf $\Phi$,
$$
 0\le D_h/\sqrt c=2[\varphi(r)-r\Phi(-r)]\le
 2\Pr(-r\le Z\le1-r)\le 2Q_h(v,A_h).
$$
The first inequality on the right uses monotonicity of the density on
the interval of length one. Its image satisfies $U'\le c<c/d$.
Now telescope with the deterministic factor $\sqrt d$:
$$
 E\sqrt{U_n}-e^{-kT/2}\sqrt{v_0}
 =\sum_{j=0}^{n-1}d^{(n-1-j)/2}E D_h(U_j).
$$
Since the weights are uniformly bounded above and away from zero,
the right side lies between $l'\sqrt h N_h$ and $u'\sqrt h (1+N_h)$,
where the one accounts for the final node. The left side is bounded
by the exact first-moment match. It converges to a strictly positive
number. Indeed the elementary upper estimate $N_h\le n$ in the local
argument already gives Laplace convergence at every positive $\lambda$,
hence convergence in law on the nonnegative half-line. Bounded first
moments give uniform integrability of square roots. Finally
$\sqrt{V_T}$ has law $|e^{-kT/2}\sqrt{v_0}+\sqrt{c_T}Z|$, whose expectation
strictly exceeds the unreflected mean at every finite starting point.
Consequently $N_h$ is bounded above and below by positive multiples
of $h^{-1/2}$. This proves the assertion.

The argument also tests extrapolation. A cubic Richardson residual
for this example would imply $b(h)/h^2-b(2h)/(2h)^2=O(h)$ on nested grids.
Summing over all dyadic refinements and using $b(h)/h^2\to0$ would imply
$b(h)=O(h^3)$, a contradiction.

**Independent numerical diagnostic.** Changing only $\theta$ to $1/24$
in the breach case gives these values for $\lambda=10$. Sensitivity to
panel degree grows as subtraction amplifies rounding errors.

| Steps | Bias divided by $h^{5/2}$, degree 12 | Degree 16 |
|---:|---:|---:|
|16|0.006580938|0.006580938|
|32|0.006643177|0.006643177|
|64|0.006672429|0.006672427|
|128|0.006686585|0.006686563|
|256|0.006693717|0.006693454|
|512|0.006699298|0.006696660|

Run [qem_cancellation.py](../../scripts/qem_cancellation.py) in the locked environment
with the repository scripts and src on PYTHONPATH. The [table](../../reports/asymptotics/cancellation.csv)
also records $\sqrt h N_h$, from 0.24838 to 0.25157 at degree 16, and uncorrected
mass errors. The runner shares the previous sparse operator. Its regression
test uses the two smaller grids 16 and 64. These finite calculations give
no certified interval.

## Independent global propagation check

For stock transform $q$ and variance exponent $t$, write $b$ for carry,
$B=\xi^2/2$ and
$$
 M_s=\exp\left\{s\begin{pmatrix}
 \rho\xi q-k & (q^2-q)/2\\ -B&0
 \end{pmatrix}\right\},\qquad
 (a_s,b_s)^\top=M_s(t,1)^\top.
$$
Then the Riccati solution is $D_s=a_s/b_s$, by differentiation of a quotient.
At log spot zero the full transform is
$\phi=e^{qbT+v_0D_T}b_T^{-k\theta/B}$ with the continuous log chosen at time zero.
Put $r=T-s$, $d_s=b_T/b_r$ and use one-based matrix indices. By the semigroup
identity $d_s=(M_s)_{21}D_r+(M_s)_{22}$. Differentiating the prefix transform
in its terminal variance exponent at $D_r$ gives the normalized tilted
first moment at time $s$,
$$
 m_s^*=v_0\det(M_s)/d_s^2-k\theta (M_s)_{21}/(B d_s).
$$
For the tested strip $\Re q<1$ this differentiation along the imaginary
direction is justified by the first stock moment and second variance
moment for $\Re q\le 1/2$. The local symbol $H$ from the
[operator calculation](INDEPENDENT_PROOF_AUDIT.md) is affine in its last
argument. Thus the integral coefficient is directly computable as
$$
 \phi\int_0^T[H(q,D_{T-s},m_s^*)-qH(1,0,m_s^*)]\,ds.
$$
This evaluation avoids the coupled sensitivity ODE of the main implementation.
[Four tests](../../tests/test_qem_duhamel.py) use adaptive time quadrature in
both parameter sets at $(q,t)=(3i,0),(1/2+3i,-2+i)$. In these cases
$\Re(\rho\xi q-k)<0$, $\Re D\le0$ and
$|\log b_T|\le B(T|t|+T^2|q^2-q|/4)<1$ by the radial inequality, so the
principal branch for the full denominator is safe. At arbitrary frequency
a principal matrix-log power with no continuation control would be unsafe.
All four checks passed against the forced affine implementation within
absolute $10^{-13}$ or relative $10^{-10}$ tolerances. These share the
mathematical defect formula. The separate commutator and multiprecision
checks address local algebra.

## Attempts to break the rate and inversion arguments

* **Boundary interpolation.** The historical auxiliary process need not
  be positive, so a direct comparison of its square root is invalid.
  For the new anchored interpolation test against the square of
  $\sqrt v+\xi(W_t-W_j)/2$ on each interval instead. Their difference
  consists of a drift of expected magnitude $O(h)$, the partial centered
  residual of $L^2$ norm $O(h)$, and a Brownian square of expectation
  $O(h)$. The positive-part root distortion therefore costs $O(h)$ in
  mean square. In the smoothing argument, the occupation estimate uses
  the exact marginal, never a negative power of the numerical atom.
  At $\nu<1$ direct gamma integration supplies the endpoint power
  despite the divergence of $E V_s^{-\nu}$.
* **Root stability.** With $D=\delta-1\ge1$, $t=(dy^2+Dc)/c$ and
  $S^2=t^2+D$, the weighted derivative bound reduces to
  $(t-D)[t^2/S^3+2(1-t/S)^2/(1+t-S)]\le1$.
  Independent sufficient inequalities are $1+t-S\ge1/2$,
  $1-t/S\le D/(2t^2)$ and $D/t^2\le1$.
  The weighted contraction must absorb a correlated martingale residual.
  A simpler check for $p$ close to two uses
  $\|\alpha+N\|_p^2\le\alpha^2+(p-1)\|N\|_p^2$ for centered $N$,
  by the second derivative along a line in $L^p$. With $N=\Delta l Z+G$
  the coefficient $(p-1)\|Z\|_p^2$ is strictly below two near $p=2$,
  leaving a margin for Young's inequality. The larger moment range in
  the [strong proof](QEM_STRONG_ALGEBRAIC_CONVERGENCE.md) uses the
  additional Gaussian interpolation followed by a mixed derivative bound.
  Stopping before summing moment increments matters for a grid maximum.
* **Missing noise.** If $W$ is known, the best constant approximation to
  its increment process on a step in time $L^2$ is the step average.
  Its expected integrated squared residual is $h^2/2-h^2/3=h^2/6$.
  The QE-M endpoint average instead gives $h^2/4$, since the covariance
  of $W_s-W_j$ and $\Delta W_j$ equals $s-t_j$. After the Lamperti
  factor $\xi/2$ and independent-noise factor $\sqrt{1-\rho^2}$, this
  gives the proposed terminal mean-square constant $(1-\rho^2)\xi^2T/16$.
  Orthogonal stochastic integration here is conditional on the entire
  variance driver. Treating the trapezoidal factor as predictable in
  the original filtration would be erroneous.
* **Shifted inversion.** The additional damping estimate is essential.
  An alternative common bound for the conditional variance Laplace
  transform at $z\ge0$ is $\exp[-mz/(1+C h z)]$, valid also for exact
  CIR by its noncentral chi-square transform. In the discrete estimate
  retain just the left half of the trapezoid. With killing $B u^2$,
  $B>0$, iterate the lower bound for its negative exponent via
  $z_{j+1}=Bh u^2/2+d z_j/(1+C h z_j)$ from zero. This map is increasing.
  For $|u|\ge1$ and $z_j\le\epsilon|u|$ its increment is at least
  $Bh u^2/4$ for sufficiently small fixed $\epsilon$, so it reaches
  and stays above $\epsilon|u|$ over any macroscopic interval for large
  frequency. Positive initial variance gives exponential damping.
  The exact interval bound follows also by taking Riemann limits.
  This argument alone would miss the exact suffix started at zero,
  where the integrated immigration drift in the [payoff proof](NONSMOOTH_PAYOFF_CONVERGENCE.md)
  supplies the missing decay. The nonvanishing criterion there uses
  holomorphy strictly inside the strip and a one-sided limit on its
  boundary. It does not identify any particular exceptional strikes.

The checked arguments concern ideal kernels. No material defect remained in
these steps of the reviewed versions. This internal review does not cover an
extension to spot in strong norms, to arbitrary payoffs or to finite-bit inputs.
