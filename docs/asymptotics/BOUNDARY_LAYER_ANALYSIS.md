# Nonuniform conditional limits and occupation

Use the [cumulant notation](QEM_CUMULANT_DEFECT_ANALYSIS.md).
Write $y=m/c=\delta+dv/c$ here. At $v=hz$, $y\to\delta+4z/\xi^2$,
and $\psi=4/y-2\delta/y^2$. It decreases for $y\ge\delta$.
Exponential rows exist only for $\delta<4/3$. They end at
$y_*=(4+\sqrt{16-12\delta})/3$, with equality assigned to the quadratic law.

The following *finite-step* profiles give $\Delta_3/c^3$ exactly.

* Quadratic. Put $a_*=y-\sqrt{y^2-2y+\delta}$. The profile is
  $-4a_*^3+12a_*^2-12\delta a_*+4\delta$.
* Exponential. The profile is
  $y^3(1/2+3\psi^2/2)-24y+16\delta$.

The interior limit is $8(1-\delta)$ in these units. At the switching
surface the two one-sided limits can differ. Use the actual branch for
each $h$ on sequences approaching it. The fixed positive-state limit
is uniform on compact parameter sets away from zero with $v$ bounded
below. The quadratic cancellation as $\delta\to1$ need not persist
on the exponential rows. At $\delta=1,v=0$ the profile is $-3/2$,
while at every fixed positive $v$ it is eventually zero. The profile
also prevents a uniform continuous third-order local expansion down to zero.

## Removing the layer after propagation

For $U_j$ the QE chain let $A_h(\epsilon)=h\sum_{j<n}\Pr(U_j\le\epsilon)$.
For any fixed $z>0$ the second-order transform bound, uniform in horizons
$jh\le T$ at that frequency, gives
$$
 A_h(\epsilon)\le e^{z\epsilon}
 \left(h\sum_{j<n} E e^{-zV_{jh}}+C_z T(1+v_0)h^2\right).
$$
Take the upper limit in $h$ first. The sum converges by continuity to
the integral, bounded by $\int_0^T(1+2c_s z)^{-\nu}ds$ by the CIR transform.
Then set $z=1/\epsilon$ and send $\epsilon$ to zero. Since $c_s\ge C_T s$,
this bounds the upper limit by a constant times $\epsilon^\nu$ for
$\nu<1$, $\epsilon\log(1+T/\epsilon)$ for $\nu=1$, and $\epsilon$ for
$\nu>1$. The exact time occupation obeys the same estimate.
It follows by monotonicity that every shrinking strip contributes vanishing
time mass, including an initial zero state and any atoms of the chain.
This iterated argument gives no numerical rate for the diagonal $\epsilon=h$.

The uniform third-order log bound follows directly from the two bounded
profiles, before any occupation argument. Hence the preceding use of
second-order convergence is noncircular. Polynomial weights on the state
are uniformly integrable by higher moments. For $0\le p<1$, use a moment
of order $r>1$ with $rp<1$ for $e^{pX_j}(1+U_j)$, by the first stock moment
and Hölder. Thus weighted contributions vanish as well. On compact subsets
of the interior convergence of the normalized defect is uniform over the
continuation time by boundedness of the Riccati trajectory. This proves
that the interior symbol determines the leading global coefficient.

## A surviving fractional remainder

For $\delta=1$, $f(v)=e^{-\lambda v}$, $\lambda>0$, the interior variance
defect vanishes. The [separate occupation proof](REVIEW.md) gives
$\sum_{j<n}\Pr(dU_j<c)=\Theta(h^{-1/2})$. The signed defect has constant
positive sign on this layer and size comparable to $h^3$ there. Consequently
the global bias is $\Theta(h^{5/2})$. A pure integer-power expansion through
order three fails even for this bounded smooth test. The argument uses
the QE atom and the fold of the Gaussian outside the layer, and does not
substitute the exact marginal small-ball law for the discrete one.
