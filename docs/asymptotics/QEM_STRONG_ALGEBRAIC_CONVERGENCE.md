# Algebraic strong bounds for ideal QE-M

**INDEPENDENT_DERIVATION · INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW.**
Two stability arguments. The first accommodates the atom. The second exploits
the exact quadratic map and obtains a leading log-price mean square. Neither
uses the historical fitted exponents or a numerical reference.

## Problem and results

Fix $T,k,\theta,\xi>0$, $|\rho|<1$, carry $b$, deterministic $V_0=v_0\ge0$ and finite
$X_0$. Use the augmented natural filtration of independent Brownian motions
$W,B$. Take the usual nonnegative strong CIR solution and log price

$$
dV=k(\theta-V)dt+\xi\sqrt{V} dW,\quad I_t=\int_0^t V_s ds,\quad
dX=b dt-dI/2+\sqrt{V}(\rho dW+\sqrt{1-\rho^2}dB).
$$

Let $\nu=2k\theta/\xi^2$, $\delta=2\nu$, $h=T/n$ and $t_j=jh$. Denote the $L^p$ norm of
the maximum absolute error on these nodes by $E_p$ with its component in
parentheses. Joint errors use the maximum component norm. All constants
may depend on the fixed data, moment exponents and chosen margins. No
uniformity as $\nu$ approaches zero or an inverse-moment threshold is claimed.

* **A.** For $0<\nu<1$, $E_2(V,X,I)\le C h^{\nu/[2(1+\nu)]}$. For $\nu\ge1$
  every exponent below $1/4$ works, including $v_0=0$. If $\nu>1$ and
  $v_0>0$, the endpoint $1/4$ works. These bounds extend to $1\le p\le2$.
* **B.** If $\nu>3$ and $v_0>0$, $E_p(V,I)\le C_p h$ for
  $1\le p<\min(3,2\nu/3)$. Further, $E_2(X)$ and $E_2(V,X,I)$ have
  exact order $1/2$, with terminal limit
  $\lim_{h\to0} h^{-1}E|X^h_n-X_T|^2=(1-\rho^2)\xi^2T/16$.
  The first-order bounds on variance and integral are upper bounds only.

The scheme starts exactly. At $v=U_j$ use $Z=\Delta W_j/\sqrt{h}$,
$d=e^{-kh}$, $c=\xi^2(1-d)/(4k)$, $m=dv+\delta c$,
$s^2=4cm-2\delta c^2$, $\psi=s^2/m^2$. For $\psi\le1.5$ set
$a=m-\sqrt{m^2-s^2/2}$ and $U'=U_{j+1}=(\sqrt{m-a}+\sqrt{a} Z)^2$.
Otherwise use the increasing quantile at $\Phi(Z)$ of mass $1-w$ at zero
and weight $w=2/(1+\psi)$ on an exponential of rate $w/m$.
Use exact arithmetic and

$$
J_j=(v+U')/2,\quad\Delta I^h=hJ_j,\quad A=\rho(1+kh/2)/\xi-h\rho^2/4,
\quad K=\log E_j e^{A(U'-m)},
$$
$$
\Delta X^h=bh+A(U'-m)-K-(1-\rho^2)hJ_j/2+
\sqrt{1-\rho^2}\sqrt{J_j}\Delta B_j .
$$

$E_j$ conditions at $t_j$. We use the following basic estimates.

1. By the CIR law $V_t$ is $2c_t$ times a gamma with unit scale and
   shape $\nu+N$, $N$ Poisson of mean $e^{-kt}v_0/(2c_t)$,
   $c_t=\xi^2(1-e^{-kt})/(4k)$. The gamma ratio for inverse powers $0<r<\nu$
   is bounded by $C(1+N)^{-r}$ by Stirling. Thus $E V_t^{-r}\le C t^{-r}$,
   uniformly bounded even at zero time for positive start by splitting at
   half the Poisson mean and using its exponential lower-tail bound.
2. Both QE branches match the first two conditional moments. For every
   $p\ge2$, $E_j|U'-m|^p\le C_p[h(v+h)]^{p/2}$ by the Gaussian polynomial with
   $a\le Ch$ or by $m=O(h)$ and $w$ bounded below on exponential rows
   ($\psi\le1/\nu$). Taylor expansion of integer moments gives
   $E_j (U')^l\le(1+Ch)v^l+Ch$ for integers $l\ge2$.
   Therefore all positive moments of the grid maximum are bounded uniformly.
   Indeed after iteration the summed drift has bounded moments by Minkowski,
   and discrete BDG bounds the martingale maximum in $L^p$ by
   $C_p(\sum_j\|U'-m\|_p^2)^{1/2}$. The exact supremum has the same
   moment property by linear growth and BDG.
3. On both branches $K=\rho^2 hv/2+O(h^2(1+v))$. In the quadratic log MGF
   the remainder beyond the variance term is bounded by $C(a^3+ma^2)$
   since $2|A|a\le1/2$ for small $h$. In the mixture it is $O(h^3)$ by
   the rate bound. These facts guarantee finiteness for the stated steps.
   The centered residual $R_j=U'-m-\xi\sqrt{v} \Delta W_j$ satisfies
   $E_j R_j^2\le Ch^2(1+v)$. In the quadratic polynomial the linear coefficient
   squared is $s^2-2a^2$, giving the bound $|s^2-\xi^2vh|+4a^2$.
   On other rows both centered terms have second moment $O(h^2)$.

## A. Continuous anchoring and occupation

On the current interval define
$$
Y_t=v+(m-v)(t-t_j)/h+\xi\sqrt{v}(W_t-W_{t_j})+M_t^j,
\qquad M_t^j=E[R_j\mid\mathcal F_t].
$$
Brownian representation gives $M_t^j=\int_{t_j}^t H_s dW_s$ there
(the variable depends only on $W$), with $E\int_0^T H_s^2 ds\le Ch$.
This is a continuous adapted interpolation exactly anchored at $U_j$.
Write $U^-=v$ on the step. Uniformly $\|Y_t-U^-\|_2\le C\sqrt{h}$, and more
importantly $E|\sqrt{Y_t^+}-\sqrt{v}|^2\le Ch$. To see this, compare first with
$(\sqrt{v}+\xi(W_t-W_{t_j})/2)^2$. Its difference from $Y_t$ in $L^1$ is
$O(h)$ by the residual bound. Use the half-Hölder property and then
the Lipschitz absolute value.

Smooth absolute value by convolution with an even smooth probability
kernel supported on $[-\varepsilon,\varepsilon]$. The error is at most $\varepsilon$, slope at most
one in magnitude, second derivative bounded by $C/\varepsilon$ on this support
and zero elsewhere. On $|Y-V|\le\varepsilon$,
$|\sqrt{Y^+}-\sqrt{V}|^2\le\varepsilon\min(1,\varepsilon/V)$ with value of the minimum set to
one at zero. Apply Itô to the smoothed difference. The drift error
is bounded by $k|Y-V|+k|Y-U^-|+Ch(1+U^-)$ and the diffusion square
by $C(|\sqrt{v}-\sqrt{Y^+}|^2+|\sqrt{Y^+}-\sqrt{V}|^2+H^2)$.
Bounded slope and square integrability permit expectation. Gronwall gives

$$
\sup_t E|Y_t-V_t|\le C\left(\varepsilon+\sqrt{h}+h/\varepsilon+
\int_0^T E\min(1,\varepsilon/V_s)ds\right).
$$

For $\nu<1$, domination from below by $2c_s$ times a central gamma of
shape $\nu$ bounds the integrand by $C(\varepsilon/s)^\nu$ by integrating separately
below and above $\varepsilon/(2c_s)$. For $\nu\ge1$ use the inverse power bound with
$r<1$, or $r=1$ under the endpoint hypotheses. Thus the integral is
$O(\varepsilon^r)$ with $r=\nu$ in the first case. Set $\varepsilon=h^{1/(1+r)}$ to obtain
$O(h^{r/(1+r)})$. By Doob and isometry the squared maximal expectation
of the martingale error is bounded by $C(h+\int E|U^--V|ds)$ of that
same order. Pathwise Gronwall on the drift bound, followed by Minkowski,
therefore yields A for variance.

Trapezoidal integration differs from left sums by $h(U_j-U_0)/2$
cumulatively. The exact integral versus exact left sums has grid maximum
$O(h)$ in every finite $L^p$, $p\ge2$, by integrating the CIR equation on
each step with deterministic kernel $t_{j+1}-s$ and applying BDG.
For log price use the exact identity
$\int_0^t \sqrt{V} dW=(V_t-v_0-k\theta t+k I_t)/\xi$.
Summing $A(U'-m)$ gives its discrete counterpart times $\rho$, with
grid maximum remainder $O(h)$ in $L^2$ by $1-d=kh+O(h^2)$ and the
trapezoid identity. The two negative drift terms sum to $-I^h/2$
up to the same size by estimate 3. Conditional on the entire $W$
trajectory, the orthogonal error has squared maximal expectation after
averaging bounded by $4\int E|J_j-V_s|ds$ by Doob and root continuity,
using the index of the interval containing $s$. This is
$O(h^{r/(1+r)})$ by the first-moment bound and $L^1$ increments of
size $O(\sqrt{h})$. This proves A.

## B. Stability of the unfolded root transition

Take $\nu>3,v_0>0$. The boundary is inaccessible and every row is quadratic.
Set $Y=\sqrt{V}$ afresh, $\sigma=\xi/2$, $D=\delta-1$, $f(y)=D\xi^2/(8y)-ky/2$.
Then $dY=f(Y)dt+\sigma dW$. The numerical root step at $y=\sqrt{v}$ equals
$|q(y)+l(y)Z|$ with $u=dy^2+Dc$, $z=\sqrt{u^2+Dc^2}$,
$q=\sqrt{z}$, $l=\sqrt{u+c-z}$. This follows by inserting $m$ and $s^2$.
Two properties will be needed.

**Weighted contraction.** For $D\ge1$ put $t=u/c\ge D$ and
$S=\sqrt{t^2+D}$. Then
$$
(q'^2+2l'^2)/d
=(t-D)\left[t^2/S^3+2(1-t/S)^2/(1+t-S)\right]
\le(t-D)(1/t+D^2/t^4)\le1 .
$$
Indeed $S-t\le D/(2t)\le1/2$ and $1-t/S\le D/(2t^2)$.
The last inequality uses $D\le t^2$. Thus differences satisfy
$|\Delta q|^2+2|\Delta l|^2\le d|\Delta y|^2$ by segment integration.

**Local residual at the exact input.** Fix $2<p<\min(3,2\nu/3)$.
Uniformly at the nodes
$$
Y_{j+1}=q(Y_j)+l(Y_j)Z+F_j+G_j,
\quad E_j G_j=0,\quad
\|F_j\|_p\le C h^2,\quad\|G_j\|_p\le C h^{3/2}
$$
with $F_j$ predictable. Indeed $z-u\le Dc^2/(2u)$, so
$|q-\sqrt{u}|\le Ch^2/y^3$ and $|l-\sqrt{c}|\le Ch^{3/2}/y^2$. Expanding
$\sqrt{u}=\sqrt{d}\,y\sqrt{1+Dc/(dy^2)}$ with remainder bounded by a constant times
the square of the ratio gives
$|q-y-hf(y)|\le Ch^2(y+1/y+1/y^3)$, while
$|\sqrt{c}-\sigma\sqrt{h}|\le Ch^{3/2}$. The drift expansion of $Y$ around $Y_j$ has
additional terms
$$
\int_{t_j}^{t_{j+1}}(t_{j+1}-s)
\left[(ff'+\sigma^2 f''/2)(Y_s)ds+\sigma f'(Y_s)dW_s\right].
$$
These are respectively $O_{L^p}(h^2)$ and $O_{L^p}(h^{3/2})$
by Minkowski and BDG, since $3p/2<\nu$ controls $Y^{-3}$ in $L^p$.
Itô on compact subintervals of the positive half-line applies by
localization and these integrability estimates justify stochastic Fubini.
Taking conditional mean of the combined residual and centering proves
the stated decomposition. The Gaussian part $Z$ need not be independent
of $G_j$.

**Propagation.** We give the stability details because direct triangle
inequalities can lose half an order. For a real variable $H$ on a
conditional probability space write $N(H)=\|H\|_p^2$. For $H\ne0$
as an element of $L^p$, differentiating twice and using Hölder gives
$$
0\le D^2N(H)[R,R]\le2(p-1)\|R\|_p^2.
$$
Indeed the positive term is
$2(p-1)\|H\|_p^{2-p}E(|H|^{p-2}R^2)$ and the other term is
nonpositive. Convexity and polarization via Cauchy–Schwarz for a positive
form give the corresponding mixed bound. The first derivative extends
continuously by zero at zero, so the integrated inequalities hold across
the origin. For real constants $a,b_1$,
$N(a+b_1Z)\le a^2+(p-1)b_1^2$ by differentiating
$(E|a+b_1 W_t|^p)^{2/p}$ up to time one via Itô and Hölder.
For centered $R$, $DN(a)[R]=0$. Integrating the mixed bound to
$a+b_1Z$ and then Taylor expanding in $R$ gives
$$
N(a+b_1Z+R)\le a^2+(p-1)b_1^2+
C_p |b_1|\|R\|_p+(p-1)\|R\|_p^2
\le a^2+2b_1^2+C'_p\|R\|_p^2
$$
using $p<3$.

Let $e_j=\sqrt{U_j}-Y_j$. Fold both next-step inputs by absolute value,
which leaves the positive exact root unchanged. Apply this conditional
inequality with the two map differences $a=\Delta q,b_1=\Delta l$ and $R=-G_j$.
The triangle inequality for the predictable residual and weighted
contraction give
$$
(E_j|e_{j+1}|^p)^{2/p}
\le(1+Ch)|e_j|^2+C\big[(E_j|G_j|^p)^{2/p}+h^{-1}|F_j|^2\big].
$$
Raising to $p/2$ by weighted convexity with weights $1-h,h$ costs
$1+Ch$ on the first term and $h^{1-p/2}$ on the second raised to
$p/2$. The resulting additive remainder has expectation $O(h^{p+1})$.
Stop at the first $|e_j|\ge\lambda$, or $n$ if none. The recurrence still holds
for the stopped errors by multiplying the increment by the predictable
survival indicator and bounding the nonnegative remainder by its unstopped
version. Gronwall gives $P(\max|e_j|\ge\lambda)\le\min(1,Ch^p/\lambda^p)$.
Integration yields order one in every $L^r$, $1\le r<p$, for the root
maximum. For any desired exponent below the cap, choose $p$ and $r$
strictly above it. Hölder with the bounded moments of the sum of roots
then gives the same order for variance. The integral follows by the
quadrature estimate in A.

### Orthogonal noise and the exact leading terminal mean square

All contributions to the log error except the orthogonal integral now have
grid maximum $O_{L^2}(h)$ by the telescoping argument in A. Given the full
$W$ path, compare $\sqrt{J_j}$ first with the root mean square of the exact
endpoint roots. This costs $O_{L^2}(h)$ uniformly by norm continuity.
For nonnegative $x,y$, the squared difference between their root mean
square and arithmetic mean is bounded by $C|x-y|^3/x$ for $x>0$ by
rationalization and the Lipschitz bound. With $x=Y_j,y=Y_{j+1}$ the
expectation is $O(h^{3/2})$ by Hölder, since $\|y-x\|_4\le C\sqrt{h}$ from
the Lamperti equation and $E x^{-4}$ is bounded. Hence uniformly in the step
$$
\sqrt{J_j}-Y_s=\sigma\left(\Delta W_j/2-(W_s-W_{t_j})\right)+O_{L^2}(h^{3/4}).
$$
The displayed Brownian difference has variance $h/4$ throughout the
interval. Isometry conditional on $W$ followed by averaging yields the
terminal limit in B. Doob gives the matching upper bound on the grid
maximum. Equivalently the missing two-factor information is visible in
the nonzero bracket of diffusion fields in $(V,X)$, with log component
$\xi\sqrt{1-\rho^2}/2$ in the interior. Even an estimator given all of $W$
and the $B$ grid cannot remove the conditional bridge variance
$(1-\rho^2) E\sum_j\int(Y_s-\bar Y_j)^2 ds$, where the bar denotes the
step average. Projection onto constants contracts in time $L^2$, so
replacing $Y_s$ by $Y_j+\sigma(W_s-W_{t_j})$ costs $O(h)$ in the integrated
RMS norm. The projected Brownian residual has expected integrated square
$h^2/6$ per step by direct covariance integration. This yields a lower
constant $(1-\rho^2)\sigma^2T/6$ after division by $h$, smaller than the QE-M
constant, as required.

## Falsification and comparison with the historical derivation

* [The old argument](../advanced/COUPLING.md) is consistent. Its auxiliary
  process carries past residuals as an external error. Bounding that
  cumulative term by $O(\sqrt{h})$ inside a singular estimate misses the
  stepwise $O(h)$ bound on the squared root discrepancy. A re-anchored
  martingale interpolation avoids differentiating the discontinuous
  quantile. No inverse moment of the numerical state is used. It may have
  an atom at zero, making such an inverse moment infinite.
* The weighted root method has no such protection across a switching
  surface. For $\nu\le3$ one cannot take $p>2$ with $3p/2<\nu$. Neither the
  endpoint in B for the variance moment exponent nor a universal order-one
  law follows. [Hefter and Jentzen](https://arxiv.org/abs/1702.08761)
  exclude terminal variance orders above $\nu$ for equidistant information
  when $0<\nu<1$. [Mickel and Neuenkirch](https://arxiv.org/abs/2212.07252)
  give the corresponding joint barrier $\min(\nu,1/2)$. The lower-bound
  mechanism and Lamperti analysis have prior art, including
  [Alfonsi's implicit method](https://arxiv.org/abs/1206.3855).
* [The runner](../../scripts/advanced_strong.py) aggregates the same
  increments, uses the trapezoid and independent orthogonal normal, and
  compares against finite references. Its proxy slopes remain inconclusive.
  The analytic rates refer to continuous inputs and ideal branch laws.
  Numerical clipping, finite random digits, error in spot under
  exponentiation and continuous-time suprema between nodes are outside
  the claims. No claim of priority or external review is made.

### Two-level falsification experiment

Under B the leading orthogonal integrand difference between nested grids
$h$ and $h/2$ equals $\sigma\Delta W_{\rm second}/2$ on the first half and
$-\sigma\Delta W_{\rm first}/2$ on the second, before multiplication by
$\sqrt{1-\rho^2}$. This follows by subtracting the two endpoint-average
expansions. Thus $E|X^h_n-X^{h/2}_{2n}|^2/h$ tends to
$(1-\rho^2)\xi^2T/32$. This is **half** the continuous-reference constant.
The other terms are negligible by B. Conditional on all variance innovations
the square expectation equals the squared difference of log drifts plus the
sum of squared differences of the orthogonal coefficients in the fine normal
basis. The [runner](../../scripts/qem_coupled_limit.py) integrates this factor
exactly. The [seven grids](../../reports/asymptotics/coupled.csv) use 4096
independent paths each, with seed and coarse step count as RNG entropy,
in the safe example. At 512 coarse steps the estimate is 0.0005636954
with sampling standard error 0.0000003977 versus limit 0.0005639648.
At eight steps the value is 0.0005265645, well outside sampling error of
the limit, as finite-step bias is allowed. The standard errors quantify
only the sampled conditional expectation. This exploratory coupled
comparison neither evaluates an exact Heston path nor establishes a rate.
