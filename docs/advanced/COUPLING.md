# Paper III appendix • an ideal-arithmetic convergence argument

**Claim and scope.** Fix positive $k,\theta,\xi$, $|\rho|<1$, deterministic finite
$v_0\ge0$, log spot and carry $b$, and finite $T$. On the usual augmented
filtration of independent Brownian motions $W,B$, take the nonnegative strong
CIR solution $V$ and log price $X$ with drivers $W$ and
$\rho W+\sqrt{1-\rho^2}B$. Assume the standard CIR existence result.
Use exactly $\Delta W/\sqrt h,\Delta B/\sqrt h$ in the two QE-M coordinates,
threshold 1.5, $h=T/n$, no clipping or finite digits. The following argument
gives convergence in **expected maximum absolute error at grid nodes** for
variance and log price as $n\to\infty$. No polynomial rate is inferred.
This is a manuscript derivation, open to external review.

### One-step residual

Write $v=U_j$ for numerical variance. Given the past let
$m=dv+\theta(1-d)$, $d=e^{-kh}$ and
$s^2=\xi^2(1-d)(dv+\theta(1-d)/2)/k$.
The exact conditional QE moments imply uniformly bounded first and second
moments at grid nodes by iteration (the conditional second moment is
$m^2+s^2\le(1+Ch)v^2+Ch$). Constants below can depend on fixed parameters.
Decompose
$$
U_{j+1}=v+k(\theta-v)h+\xi\sqrt v\,\Delta W_j+D_j+R_j,
\quad D_j=m-v-k(\theta-v)h .
$$
Here $|D_j|\le Ch^2(1+v)$ and $R_j$ is conditionally centered.
We show $E_jR_j^2\le Ch^2(1+v)$ without negative moments.

On quadratic rows put $a=m(1-\sqrt{1-s^2/(2m^2)})$.
Then $a\le s^2/(2m)\le Ch$ and for $Z=\Delta W_j/\sqrt h$,
$U_{j+1}-m=2\sqrt{a(m-a)}Z+a(Z^2-1)$.
The squared linear coefficient is $s^2-2a^2$.
By orthogonality and $(\sqrt x-\sqrt y)^2\le |x-y|$,
$E_jR_j^2\le |s^2-\xi^2 vh|+4a^2\le Ch^2(1+v)$.
On exponential rows $1.5m^2<s^2\le Chm$ forces $m,v=O(h)$,
so $E_jR_j^2\le2s^2+2\xi^2vh=O(h^2)$ regardless of the atom.
Doob's squared maximal inequality for the adapted partial sums gives
$E\max_{\ell\le n}|\sum_{j<\ell} R_j|^2\le4\sum_j E R_j^2=O(h)$.
The accumulated drift remainder has expected absolute maximum $O(h)$.

### Square-root stability

Let $U_s^-=U_j$ on each left-closed step and define the continuous auxiliary process
$$
Y_t=v_0+\int_0^t k(\theta-U_s^-)\,ds+\xi\int_0^t\sqrt{U_s^-}\,dW_s .
$$
This process can be negative. Its diffusion evaluates only nonnegative grid states.
The previous residual bound and the within-step Itô isometry imply
$\delta_h=\sup_{s\le T}E|Y_s-U_s^-|=O(\sqrt h)$, defining $U_T^-=U_n$.
Put $L=Y-V$. Choose $a_0=1$, $a_j=e^{-j(j+1)/2}$. On $(a_j,a_{j-1})$
choose a smooth nonnegative density bounded by $2/(jx)$ (the envelope integrates to two).
Integrate it twice from zero at $|x|$ to obtain $\phi_j$ with
$|\phi'_j|\le1$ and $|x|\le\phi_j(x)+a_{j-1}$.
Itô's formula, $|\sqrt{U^-}-\sqrt V|^2\le |L|+|Y-U^-|$, and the
support of the density yield
$$
E|L_t|\le a_{j-1}+k\int_0^t E|L_s|ds+kT\delta_h+
\xi^2 T(1/j+\delta_h/(j a_j)).
$$
All stochastic integrals here have finite second moments by the first moment
bounds. Gronwall, first $h\downarrow0$ with fixed $j$, then $j\to\infty$,
gives $\sup_t E|L_t|\to0$. Consequently $\int_0^T E|U_s^--V_s|ds\to0$.
The drift integral of the difference tends to zero in expected absolute maximum.
The martingale difference tends to zero in squared maximum by Doob and isometry.
Adding the node residuals proves the stated variance claim.

### Log price

Put $A=\rho(1+kh/2)/\xi-h\rho^2/4$, $H=(1-\rho^2)h(v+U_{j+1})/2$,
and $K=\log E_j e^{A(U_{j+1}-m)}$. The numerical increment is
$bh+A(U_{j+1}-m)-K-H/2+\sqrt H\,\Delta B_j/\sqrt h$.
Uniformly for small $h$, $K=A^2s^2/2+O(h^2(1+v))$.
Indeed the quadratic log MGF has remainder bounded by $C(a^3+ma^2)$
after the quadratic term, since $2|A|a<1/2$ eventually. On exponential rows
the weight $2/(1+\psi)$ stays bounded below since $\psi\le\xi^2/(2k\theta)$,
so the inverse rate is $O(h)$ and the centered log MGF remainder is $O(h^3)$.
Thus $K=\rho^2vh/2+O(h^2(1+v))$.

Replacing the centered variance shock by $\xi\sqrt v\Delta W_j$ costs a
martingale with squared maximum $O(h)$ by the first step. Replacing $A\xi$
by $\rho$ adds squared maximum $O(h^2)$. Since $E|U_{j+1}-v|=O(\sqrt h)$,
replacing $H$ by $(1-\rho^2)hv$ costs $O(\sqrt h)$ in accumulated absolute
drift and $O(\sqrt h)$ in squared martingale maximum. For the latter bound,
condition also on the current W increment before integrating the independent B
increment. The remaining log Euler integrals converge by the same integrated
variance difference and maximal inequality as above. Trapezoidal integrated
variance follows from the drift estimate. Exponentiation gives grid convergence
of spot in probability by tightness of the continuous log supremum. An L2 spot
rate does not follow. The argument does not identify the measured proxy slopes.

Methodological reference for the smoothing construction:
[Altay and Schmock, Yamada–Watanabe uniqueness notes](https://fam.tuwien.ac.at/~schmock/notes/Yamada-Watanabe.pdf).
The discrete residual and stability estimates above are specific to this coupling.

### Strengthening to squared maximum at grid nodes

In fact the grid result above extends to the $L^2$ norm of the maximum.
By Minkowski the accumulated absolute drift residual has $L^2$ norm
bounded by $\sum_j Ch^2(1+\|U_j\|_2)=O(h)$. The same decomposition
at each left node plus the within-step second moment estimate now gives
$\sup_s E|Y_s-U_s^-|^2=O(h)$. Denote the martingale part of $Y-V$
by $M$. Its squared maximal expectation already tends to zero by the
first-moment argument. Pathwise Gronwall yields
$$
\sup_{s\le T}|Y_s-V_s|\le e^{kT}
\left(\sup_{s\le T}|M_s|+k\int_0^T|U_s^--Y_s|ds\right).
$$
Cauchy–Schwarz gives convergence of the right side in $L^2$. Add the
discrete residual maxima to pass to variance nodes. For log price, the
centered MGF drift remainders sum to $O(h)$ in $L^2$ by the same
Minkowski estimate, while $E|U_{j+1}-U_j|^2=O(h)$ follows by conditioning
on the past. Hence replacing the variance trapezoids by left endpoints
costs $O(\sqrt h)$ in $L^2$ for integrated variance and log drift.
Replacing the left endpoints by the exact variance inside the time integral
costs $o(1)$ in $L^2$ by the continuous comparison above. The martingale
estimates already control squared maxima. This proves the qualitative
strengthening for variance, log spot and integrated variance, including their
finite-dimensional joint maximum, under the same assumptions.

### A conservative non-polynomial upper bound

One may quantify the preceding argument without fitting an exponent. Measure
time in years, take $0<h<1$, and write $\ell=\log(1/h)$. Replace the
smoothing density by a smooth probability density supported in
$(h^{1/3},h^{1/6})$ below $12/(x\ell)$. Such a density exists by smoothing
a cutoff inside the interval since the envelope integrates to two. The
approximation error of absolute value is at most $h^{1/6}$. Repeating the
Itô estimate and applying Gronwall at fixed T gives

$$
\sup_{t\le T}E|Y_t-V_t|\le C\left[h^{1/6}+\delta_h+
(1+h^{-1/3}\delta_h)/\ell\right]=O(1/\ell).
$$

Thus $\int E|U^- -V|\,ds=O(1/\ell)$. Isometry and Doob bound the
squared martingale maximum by $C/\ell$ for both the variance comparison
and the log Euler diffusion comparison. In the squared-maximum argument
the remaining squared terms are $O(\sqrt h)$ or smaller except the drift
propagation of variance error, controlled by the same Gronwall estimate.
Consequently the grid maximum **in RMS** for each of variance, log price
and integrated variance is $O(1/\sqrt{\log(1/h)})$. This upper bound says
nothing about sharpness or the existence of a positive algebraic order.
It applies to the ideal coupling only and has no calibrated finite-grid constant.
