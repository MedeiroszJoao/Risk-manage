# Conditional cumulants, endpoint error and joint symbol

**Independent derivation.** Throughout, $k,\theta,\xi>0$, $|\rho|<1$, $v\ge0$,
$d=e^{-kh}$, $c=\xi^2(1-d)/(4k)$, $\delta=4k\theta/\xi^2$, $\nu=\delta/2$,
$m=dv+\delta c$. Constants may depend on fixed parameters and compact sets of exponents.
All limits below use real time $h\downarrow0$.

## Exact and approximating laws

The conditional CIR transform is
$(1-2cz)^{-\delta/2}\exp[(m-\delta c)z/(1-2cz)]$ by solving the scalar affine equation.
Its variance is $s^2=4cm-2\delta c^2$. For the quadratic branch
$\psi=s^2/m^2\le1.5$, set $a=m-\sqrt{m^2-s^2/2}$.
Replace $(c,\delta)$ in the transform by $(a,1)$, keeping $m$ fixed.
Expanding the analytic logarithm at zero yields for every $r\ge1$
$$
 K_r(c,\delta)=(r-1)!(2c)^{r-1}[r m-(r-1)\delta c].
$$
In particular $K_3=24mc^2-16\delta c^3$, and likewise for $a,1$.
Because $2m(a-c)=a^2-\delta c^2$, multiplication by $12(a+c)$ gives
$$
 \Delta_3=-4a^3+12a^2c-12\delta ac^2+4\delta c^3 .
$$
No division by $a-c$ is needed. Since $0<a\le s^2/(2m)\le2c$,
$m|a-c|\le C c^2$. Consequently $\Delta_r=O_r(c^r)$ for $r\ge3$ by
factoring $a^{r-1}-c^{r-1}$. On a compact set separated from zero,
$a/c=1+(1-\delta)c/(2m)+O(c^2/m^2)$. For fixed $v>0$,
$$
 \lim_{h\downarrow0}\Delta_r/h^r
 =(r-1)!2^{r-1}(r-1)(r/2-1)(1-\delta)(\xi^2/4)^r .
$$
Thus the proposed limit for $r=3$ is $\xi^6(1-\delta)/8$.
The sign changes with dimension. For $\delta=1$ the smaller root is exactly
$c$ since $m\ge c$, giving the exact endpoint law on quadratic rows.
These identities do not fix integration of variance over a time interval.

On exponential rows put $w=2/(1+\psi)$, rate $\lambda=w/m$.
The atom has weight $1-w$. The cumulants are
$(r-1)![1-(1-w)^r]\lambda^{-r}$, from the difference of two log series.
Since $m\le 4c/1.5$ and $w$ has a positive lower bound, the same
$O_r(c^r)$ difference holds. The constants grow at most factorially
times an exponential in $r$ by the explicit formulas. Thus the difference
of the two log MGFs equals $\Delta_3 z^3/6+O(h^4)$ uniformly in all $v$
on each fixed complex disk for small $h$. The log branches are those
of the power series equal to zero at zero. No global principal-log
multiplication rule is used. The [layer profile](BOUNDARY_LAYER_ANALYSIS.md)
explains why replacing the scaled cumulant by its interior limit is a separate step.

## Joint log increment

Let $b$ be carry, $X$ log price, $I$ integrated variance, and use exponents
$(q,t,l)$ on their increments ordered as $(X,V,I)$. Write
$$
 r_0=\rho/\xi,\quad y=t+qr_0,\quad
 J_0(q)=(kr_0-1/2)q+(1-\rho^2)q^2/2,\quad J=J_0(q)+l,
 \quad F(z)=-kz+\xi^2z^2/2,\quad B(z)=k\theta z+vF(z).
$$
Put $A=r_0+hJ_0(1)/2$. Let $G_Q$ be the log transform of $U'-v$.
The trapezoid is $h(v+U')/2$. Integrating the independent Gaussian and
normalizing the stock gives exactly
$$
 K_Q=qbh+G_Q(y+hJ/2)+hv[J-qJ_0(1)]-qG_Q(A).
$$
This also describes the imaginary integrated-variance mode. With
$D(0)=t$, $C(0)=0$, $D'=F(D+qr_0)+J$, $C'=qb+k\theta D$,
$K_P=C(h)+(D(h)-t)v$. A nonpositive real part for $l$ preserves
the inward half-plane inequality. For derivatives at zero one may use
short-time exponential integrability. Indeed conditioning out the orthogonal
shock reduces this to small real exponential moments of $V_h$ and
$\int_0^h V_s ds$, finite by the CIR MGF, Jensen and Hölder. Bounded
backward verification for imaginary modes also suffices for moment identities.

Write $R=F(y)+J$. Taylor expansion gives
$$
 K_P=h[qb+B(y)+vJ-qk\theta r_0]+h^2 B'(y)R/2
 + h^3[B''(y)R^2+B'(y)F'(y)R]/6+O((1+v)h^4).
$$
For $G_P$ take $q=l=0,t=z$ in this formula. Substitute
$G_Q(z)=G_P(z)+\Delta_3 z^3/6+O(h^4)$ into $K_Q$.
The additional cubic terms of the uncentered shifted $G_P$ over its unshifted value are
$B''J^2/8+J(B''F+B'F')/4$ in the coefficient.
Subtract the corresponding exact terms and use $F(r_0)+J_0(1)=0$ to obtain
$$
 K_Q-K_P=h^3[H_h(q,t,l,v)-qH_h(1,0,0,v)]+O((1+v)h^4),
$$
$$
 H_h=\frac{J}{12}\left[B'F'-B''F-B''J/2\right](y)
       +\frac{\Delta_3}{6h^3}y^3.
$$
The notation evaluates only $B,F$ and their derivatives at $y$.
The interior $H$ uses $\xi^6(1-\delta)/48$ in place of $\Delta_3/(6h^3)$.
The joint symbol $R_*(q,t,l,v)=H(q,t,l,v)-qH(1,0,0,v)$ is affine in
$v$ and polynomial in the exponents. Replacing them by partial derivatives
with coefficients on the left defines the interior defect operator.

In particular every mixed cumulant through time order three is obtained
by applying $\partial_q^i\partial_t^j\partial_l^a$ at zero to the displayed
$K_P$ and adding the differentiated defect. Uniform analytic remainders on
a larger disk justify differentiation. For example with $\mu=k(\theta-v)$,
the leading price-variance covariance is $\rho\xi vh$, the integrated
variance mean defect is $-k\mu h^3/12$, and its variance defect is
$-\xi^2 v h^3/12$. The coefficient of $qt$ in the defect is
$(kr_0-1/2)\xi^2\mu/12$. The price normalization removes a term linear
in $q$ only. The joint defect vanishes at $(1,0,0)$ for every row.
The [operator-product audit](INDEPENDENT_PROOF_AUDIT.md) checks this by a
second route, and the [one-step data](../../reports/asymptotics/local.csv)
compare transforms before any global propagation.
