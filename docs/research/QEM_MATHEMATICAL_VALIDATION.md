# QE-M • transition and reference audit

## Risk-neutral convention

Time is measured in years. Under $Q$, spot is ex-dividend, rates are continuously compounded,
and $W,B$ are independent Brownian motions. We use positive $\kappa,\theta$, $\xi\ge0$,
$|\rho|<1$ and $v_0\ge0$.

$$
dV=\kappa(\theta-V)dt+\xi\sqrt V\,dW,\qquad
d\log S=(r-q-V/2)dt+\sqrt V(\rho\,dW+\sqrt{1-\rho^2}\,dB).
$$

For positive initial variance, $2\kappa\theta\ge\xi^2$ precludes a CIR boundary hit.
Below that threshold the process may reach zero. The QE atom is an approximation and
does not measure the exact probability of a hit. The decimal boundary case has ratio
one by construction (0.9999999999999998 in binary arithmetic).

## Conditional moments and matching

Apply Itô to $V,V^2$. The first moment solves $m'=\kappa(\theta-m)$ and
the conditional variance solves $(s^2)'=-2\kappa s^2+\xi^2m$ with initial variance zero.
Writing $d=e^{-\kappa h},l=1-d$ gives

$$
m=vd+\theta l,\quad s^2=\xi^2(l/\kappa)(vd+\theta l/2),\quad \psi=s^2/m^2.
$$

`_qe_transition` uses `expm1` and a sum of positive contributions. Given $Z\sim N(0,1)$:

* For $\psi\le\psi_c$, $V'=(\sqrt{m-a}+\sqrt a Z)^2$.
  Solving $4am-2a^2=s^2$ yields $a=m(\psi/2)/(1+\sqrt{1-\psi/2})$.
  Evaluate $V'-m=a(Z^2-1)+2\sqrt{a(m-a)}Z$ separately to avoid subtracting close values.
* Otherwise $w=2/(1+\psi)$, $\lambda=w/m$. Set
  $V'=\max(0,\log w-\log\Phi(-Z))/\lambda$.
  The atom has weight $1-w$, and the positive part has exponential rate $\lambda$.
  Its raw moments are $w/\lambda$ and $2w/\lambda^2$. Log survival avoids the previous tail clipping.

Both laws are nonnegative and match the same two moments. Higher moments and the quantile
map need not be continuous at the switch. A real quadratic scale requires $\psi\le2$,
and a valid atom requires $\psi\ge1$. Hence the public threshold is constrained to [1,2].
Tests cover either side, the exact threshold, MGF derivatives, small time and far tails.

## Why centering preserves the scheme

Replace $\sqrt V dW$ by $(dV-\kappa(\theta-V)dt)/\xi$ and use a trapezoid
for integrated variance. The coefficient on $V'$ in log spot is
$K_2=(1+\kappa h/2)\rho/\xi-h/4$. Conditional orthogonal variance is
$H=h(1-\rho^2)(v+V')/2$. Integrating out its Gaussian shock adds $H/2$ to the exponent.
Thus $A=K_2+h(1-\rho^2)/4$. The martingale correction absorbs all terms known at step start.
Writing $M(A)=E[e^{AV'}\mid v]$ gives the implemented increment

$$
\Delta\log S=(r-q)h+A(V'-m)-[\log M(A)-Am]-H/2+\sqrt H Z_\perp.
$$

For the quadratic law, $\log M=-\tfrac12\log(1-2Aa)+A(m-a)/(1-2Aa)$
requires $2Aa<1$. For the mixture, $\log M=\log(1+wA/(\lambda-A))$
requires $A<\lambda$. The centered quadratic expression uses `log1p`.
All exponents are dimensionless. Integrating first over $Z_\perp$ and then over $V'$
leaves growth $e^{(r-q)h}$. The check is conditional on a valid exponential moment,
independent exact innovations and exact arithmetic. The deliberate 20-year probe fails
the exponential branch gate as recorded in [rejection.txt](../../reports/heston/reference/rejection.txt).
At $\xi=0$ the scheme uses the exact integrated variance
$\theta h+(v-\theta)(1-d)/\kappa$ with no division by $\xi$.

The conditional estimator accumulates $H$ and the log conditional forward $F$ (in levels after exponentiation).
For $J=\sum H>0$ it prices $e^{-rT}(F\Phi(d_1)-K\Phi(d_1-\sqrt J))$ with
$d_1=(\log(F/K)+J/2)/\sqrt J$. At $J=0$ use intrinsic value. Conditioning is valid
because no stock residual affects the variance recursion. The conditional control is $e^{-rT}F$.
This integrates the ideal stock Gaussian, while the direct Sobol benchmark uses finite cells.

## Independent inversion and failure sensitivity

For $u$ on the real or Lewis contour, solve from zero
$D'=\xi^2D^2/2+(\rho\xi iu-\kappa)D-(u^2+iu)/2$, $C'=\kappa\theta D$.
Then $\phi(u)=\exp(iu[\log S_0+(r-q)T]+C+Dv_0)$.
With $\phi_R(u)=e^{-iu\log S_0}\phi(u)$ the call is

$$
S_0e^{-qT}-\frac{e^{-rT}\sqrt{S_0K}}{\pi}
\int_0^\infty \Re\left[\frac{e^{ix\log(S_0/K)}\phi_R(x-i/2)}{x^2+1/4}\right]dx .
$$

`generate_heston_fourier_reference.py` reproduces 16 ODE samples and six split-integral
prices with mpmath at 50 dps. `audit_heston_reference.py` expands the design to six
regimes with a second precision and cutoff ladder. ODE values check selected frequencies.
Integration uses a separate arbitrary-precision closed form, sharing the affine model
and inversion identity with production. The put is constructed by parity, so this is a
consistency check. Production also tests independent deterministic Black–Scholes prices.

At $u=-i$ the exact forward resolves a removable singularity. For small positive $\xi$
the difference $\beta-d$ in the closed form loses significant digits. Rationalization via
$(\beta-d)/\xi^2=-(u^2+iu)/(\beta+d)$ and a local complex log expansion correct this limit.
The regression at $\xi=10^{-10}$ recovered 7.96556746 from 0.18329554 despite the old
quadrature estimate of zero. The final code reproduced the six archived reference rows
byte-for-byte after decompression. Maximum absolute double discrepancy was $4.11\,10^{-14}$
(rounded up), maximum cutoff shift $2.59\,10^{-26}$, maximum quadrature estimate
$8.13\,10^{-11}$. These are diagnostics, not rigorous enclosures.

## Competitor and pathwise boundary

Log full truncation Euler uses the unprojected state $U$, $v=U^+$ in both drift and
diffusion, $U'=U+\kappa(\theta-v)h+\xi\sqrt{vh}Z$ and a log stock Euler step
with the same $Z$ entering through $\rho$. Its variance update is independent of QE code.
Broadie–Kaya would require sampling the integrated variance conditional on both endpoints,
validating transform inversion, tail truncation and root finding. That effort has no
advantage over affine inversion for these European expectations. No approximate inversion
is called exact. A pathwise reference sharing the driving Brownian motion is absent.
Summing latent Gaussian innovations preserves required Gaussian marginals but does not
identify them with exact CIR Brownian increments. No strong order follows.
