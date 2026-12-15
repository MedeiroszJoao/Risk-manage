# Weak error analysis and asymptotic expansion of Andersen's quadratic-exponential martingale scheme for Heston dynamics

**Research manuscript. Internal derivations pending independent review.** The linked technical appendices are part of this manuscript.

## Abstract

For ideal equal-weight QE-M we derive the signed global coefficient of the quadratic weak error. The coefficient combines a symmetric integration defect, a third-cumulant error of the variance transition and a martingale correction. It is generally discontinuous as a *local limit* at zero. A discrete occupation argument removes the exceptional layer from the leading global term for every positive Feller ratio. The layer can still determine the next exponent. At CIR dimension one a variance Laplace test has positive bias of order $h^{5/2}$. For positive initial variance and imperfect correlation, an integrable transform estimate extends the expansion to European calls, puts and cash digitals. Numerical predictions are compared with a deterministic transition matrix without estimating the coefficient from the observed biases.

## 1. Model, norm and transition

Let $k,\theta,\xi,T>0$, $|\rho|<1$, $b$ constant, $(X_0,V_0)=(x,v)\in\mathbb R\times[0,\infty)$. Let $W,B$ be independent Brownian motions. Use the nonnegative CIR solution and the log stock
$$
 dV=k(\theta-V)dt+\xi\sqrt V dW,\qquad
 dX=(b-V/2)dt+\sqrt V(\rho dW+\sqrt{1-\rho^2}dB).
$$
Put $\delta=4k\theta/\xi^2$, $\nu=\delta/2$, $h=T/n$. The norm of the weak error here is absolute value at a fixed initial state, with signed difference numerical minus exact. Constants depend on fixed data and tests. No uniformity in $\nu\downarrow0$ is asserted.

At each step from $v$ put $d=e^{-kh}, c=\xi^2(1-d)/(4k)$, $m=dv+\delta c$, $s^2=4cm-2\delta c^2$, $\psi=s^2/m^2$. If $\psi\le1.5$, set $a=m-\sqrt{m^2-s^2/2}$ and $U'=(\sqrt{m-a}+\sqrt a Z)^2$ for standard normal $Z$. Otherwise draw zero with probability $1-w$, $w=2/(1+\psi)$, and an exponential of rate $w/m$ with probability $w$. Put $A=\rho(1+kh/2)/\xi-h\rho^2/4$, $H=(1-\rho^2)h(v+U')/2$. With a fresh independent standard normal $Z'$ use
$$
 X'=X+bh+A U'-\log E_v e^{A U'}-H/2+\sqrt H Z'.
$$
Write $Q_h$ for this ideal kernel with continuous innovations and $P_s$ for the exact semigroup. All statements are for sufficiently small $h$. Both conditional MGFs exist at $A$ by the uniform scale bounds below. No assumption about the accuracy of an implemented normal quantile is needed.

## 2. Main theorem

For $f=e^{qx+tv}$, $0\le\Re q<1$, $\Re t\le0$, including bounded joint Fourier–Laplace modes, and finite linear combinations,
$$
 (Q_h^n-P_T)f(x,v)=h^2 C_f(T,x,v)+o(h^2),\qquad
 C_f=\int_0^T P_s\mathcal D P_{T-s}f(x,v)\,ds. \tag{1}
$$
Put $r=\rho/\xi$, $z=t+qr$, $\eta=\xi^2/2$, $\mu=k(\theta-v)$,
$J=(kr-1/2)q+(1-\rho^2)q^2/2$. The interior symbol is
$$
 \mathcal D f=f R(q,t,v),\quad R=H_*(q,t,v)-qH_*(1,0,v),
$$
$$
 H_*=\frac{J}{12}\big[-k\mu+2\eta\mu z+2\eta^2vz^2-\eta vJ\big]
       +\frac{\xi^6(1-\delta)}{48}z^3. \tag{2}
$$
Use its continuous extension in the integral. For smooth data use the differential operator with coefficients on the left and $(q,t)$ replaced by $(\partial_x,\partial_v)$. Equation (1) holds also for restrictions of $C^{14}(\mathbb R^2)$ functions with derivatives through order 14 of polynomial growth, including the function itself, by [Appendix D of the second reconstruction](INDEPENDENT_PROOF_AUDIT.md). A weight $(1+x^2+v^2)^m$ for sufficiently large integer $m$ suffices. These tests concern **log** spot.

### Proof for modes

The exact continuation has the form $\exp(qx+C_s+D_s v)$ with
$$
 D'_s=\eta D_s^2+(\rho\xi q-k)D_s+(q^2-q)/2,\qquad C'_s=qb+k\theta D_s,
 \qquad D_0=t,\ C_0=0.
$$
At $D_s=iy$ the real drift equals
$-[(\xi y+\rho\Im q)^2+(1-\rho^2)(\Im q)^2+\Re q(1-\Re q)]/2$.
Invariance of the closed half-plane follows by local Lipschitz continuity. The radial derivative is bounded above by a linear function of the radius because the quadratic term has nonpositive projection. Thus solutions remain bounded up to $T$. Backward Itô verification, localization and the stock first-moment bound give the formula. The [pricing appendix, §1](NONSMOOTH_PAYOFF_CONVERGENCE.md) proves the necessary uniform integrability also for the shifted contour.

The [direct cumulant derivation](QEM_CUMULANT_DEFECT_ANALYSIS.md) gives the log difference through cubic order with a remainder $O(h^4(1+v))$ uniform over the compact set of continuation exponents. In the cubic term use the actual conditional third-cumulant difference divided by $6h^3$ instead of its interior limit. This ratio is bounded on the full state space. It tends locally uniformly for $v>0$ to the coefficient in (2). The [second calculation](INDEPENDENT_PROOF_AUDIT.md) recovers the two commutator terms in (2) directly from a symmetric product and then replaces its exact endpoint. The subtraction in (2) is required by conditional stock normalization.

Set $p=\Re q$. Both full one-step exponentials including starting state and continuation have modulus bounded by $e^{px+pb(s+h)}$ by Jensen and the stock mean. Integration along the segment of their log exponents yields
$$
 |(Q_h-P_h)P_s f(x,v)|\le C h^3 e^{px}(1+v).
$$
On compact interior sets the normalized expression without absolute values converges uniformly for $0\le s\le T-h$ to $\mathcal D P_s f$. Summing the uniform bound via
$$
 Q_h^n-P_T=\sum_{j=0}^{n-1} Q_h^j(Q_h-P_h)P_{T-(j+1)h} \tag{3}
$$
first gives $O(h^2)$ uniformly for grid horizons up to $T$. For bounded modes the constant is at most $C(1+v)$ by the exact mean match. For $p>0$ use Hölder and the uniform variance moments established in the pricing appendix.

To identify the limit in (3), divide by $h^2$ and view the result as the time integral of the normalized local error averaged under the chain at $j=\lfloor s/h\rfloor$. For each $s>0$, bounded imaginary modes and continuity of the exact dynamics imply convergence in law at this moving node by the characteristic-function continuity theorem. This argument is independent of the strong coupling. The limiting variance has no mass at zero by its CIR Laplace transform. The [occupation lemma](BOUNDARY_LAYER_ANALYSIS.md) controls time spent in any shrinking neighborhood by the chain and diffusion, even for zero initial variance. The envelope $e^{pX_j}(1+U_j)$ has uniformly bounded moment of some order $a>1$ with $ap<1$ by Hölder. Compact truncation, interior convergence, and removal of the truncation by uniform integrability therefore give the integrand in (1) for almost every time. The uniform expectation bound supplies time domination. This proves (1).

### Computing the coefficient without fitting a rate

Write $R(q,D_s,v)=a_s+g_s v$. Solve alongside the Riccati pair
$$
 U'_s=(2\eta D_s+\rho\xi q-k)U_s+g_s,\qquad
 W'_s=k\theta U_s+a_s,\qquad U_0=W_0=0 .
$$
Here $U_s,W_s$ are auxiliary deterministic coefficients. Then $C_f=P_T f\,(W_T+U_T v)$. Indeed applying $\partial_s-L$ to $(W_s+U_s v)P_s f$ leaves $R(q,D_s,v)P_s f$ by the product rule for the Heston generator $L$. Backward Itô integration with zero initial data gives (1), justified by the stock bound and polynomial supremum moments (choose a slightly larger stock exponent below one and use the nonnegative martingale maximal tail bound). The forcing is therefore an independent prediction. A matrix-exponential calculation and time quadrature [cross-check the resulting ODE](../../tests/test_qem_duhamel.py).

## 3. Exact order, cancellation and extensions

* A fixed nonzero $C_f$ implies exact quadratic order. Cash and the stock forward are exact. The first two variance moments are exact by iteration. For $f=e^{-\lambda v}$, $\lambda>0$, the coefficient is
$$
 \frac{(\delta-1)\xi^6}{48}(P_Tf)(v)
 \int_0^T\left(\frac{\lambda e^{-ks}}{1+2c_s\lambda}\right)^3 ds,
 \qquad c_s=\xi^2(1-e^{-ks})/(4k).
$$
  Its sign is determined for every $\delta\ne1$. For $\delta=1$ the [fractional remainder proof](REVIEW.md) gives strictly positive bias $\Theta(h^{5/2})$. This rules out a general cubic remainder and automatic third-order Richardson acceleration.
* For $v>0$ and $|\rho|<1$, [the pricing theorem](NONSMOOTH_PAYOFF_CONVERGENCE.md) gives an integrable uniform bound on the normalized transform difference by using both the exact suffix and discrete prefix of (3). This proves the expansion for calls, puts and cash digitals at any fixed positive strike. In the two numerical parameter sets, exact order two holds outside possibly isolated exceptional strikes for each payoff. We have no certified nonzero interval for a prescribed ATM coefficient. Zero initial variance with an exponential zero row can give a discrete log-price atom.
* For $\delta\ge4,v>0$ a [separate enclosure](DETERMINISTIC_ERROR_CERTIFICATION.md) gives an $O(h^3)$ remainder on the Laplace test. This exceptional control uses a shifted inverse moment. It does not certify the full matrix or the integrated pricing formula.
* [Strong convergence](QEM_STRONG_ALGEBRAIC_CONVERGENCE.md) is a separate result about one coupling. It is unnecessary for the above weak passage. In particular exact quadratic weak order does not imply first-order strong approximation of the two-factor log price.

## 4. Deterministic confrontation and bias reduction

The two six-month scenarios have $v_0=.04$, spot 100, carry .02, discount rate .03. The tuples $(k,\theta,\xi,\rho)$ are $(2,.05,.25,-.65)$ and $(1.5,.04,.5,-.7)$. Bias is signed. Prices are discounted. The trigonometric argument is three times the log return. The Laplace exponent is $-10$. We compare $b(h)$, $b(h)-h^2 C_f$ and $(4b(h)-b(2h))/3$ at the same fine grid.

| $\nu$ | Test | Steps | Predicted $C_f$ | $b(h)/h^2$ | Bias | Corrected | Richardson |
|---|---|---:|---:|---:|---:|---:|---:|
|3.20|Laplace|2048|.00254628|.00254527|1.5171e-10|−6.02e-14|1.37e-13|
|.48|Laplace|2048|−.00126298|−.00111589|−6.6512e-11|8.77e-12|−4.54e-12|
|3.20|Cosine|2048|.01196684|.01196111|7.1294e-10|−3.42e-13|6.59e-13|
|.48|Cosine|2048|.01310734|.01309861|7.8074e-10|−5.20e-13|6.52e-13|
|3.20|Call 100|512|−.191479|−.190776|−1.8194e-7|6.71e-10|−8.91e-10|
|.48|Call 100|512|−.636197|−.629587|−6.0042e-7|6.30e-9|−3.75e-9|
|3.20|Digital 100|512|−.034192|−.034099|−3.2519e-8|8.96e-11|−1.19e-10|
|.48|Digital 100|512|−.041739|−.044143|−4.2099e-8|−2.29e-9|1.21e-9|

[All comparisons](../../reports/asymptotics/bias.csv) use the archived finest panels from PR 11 and new degree-14, radius-1.6, 240-frequency panels for financial payoffs at 128, 256 and 512 steps. The operator uses neither the symbol nor the forced Riccati system. The prediction integrates 320 Gauss–Legendre frequencies to 480 with a second rule of 192 to 320 for sensitivity. The comparison shares the continuous model and carries discretization and roundoff uncertainty. In particular the safe Laplace corrected residual is already smaller than the certified error bound of the archived decimal. The slower approach at $\nu=.48$ is visible even at 2048 steps. No fitted residual order or statistical confidence interval is warranted.

The [local audit](../../reports/asymptotics/local.csv) uses 90 decimal digits, 8 dimensions, 6 state rules, 4 modes and 3 step sizes. Exact joint transforms use a two-dimensional linear flow with the log chosen near one. Direct conditional MGF derivatives check the cumulant identity. With the **finite layer profile** the maximum absolute discrepancy of the normalized local error against the predicted symbol is $1.13\times10^{-3}$ at $10^{-4}$ and $1.14\times10^{-15}$ or less at $10^{-16}$. These 576 checks are a fresh design. They do not reproduce an undocumented earlier set of 330 cases.

### Cost and interpretation

The analytic correction changes an expectation estimator only. With exact $C_f$ it preserves sampling variance and gives residual $o(h^2)$. A fixed approximate coefficient with error $\epsilon$ adds at most $h^2\epsilon$. For independent paths the squared RMSE is the squared residual plus the original sampling variance divided by path count. Richardson uses an extra coarse estimate and variance $(16V_f+V_c-8\,\mathrm{Cov})/9$ for fine and coarse estimator variances. In this deterministic study absolute error is RMSE. Neither operation changes variance positivity or the simulated martingale. Both can violate payoff bounds and strike monotonicity as estimators. No clipping was applied. The forward defect vanishes analytically.

Each matrix solve costs $O(n\,\mathrm{nnz}\,M)$ arithmetic for $M$ modes and a fixed sparse pattern at that resolution. The correction costs a fixed four-component ODE per mode independent of the grid, plus inversion. In one single-thread run the 320-frequency set with the three extra modes took about 0.10 and 0.12 seconds respectively, excluding the second rule. These timings are descriptive. Richardson adds a coarser solve. In an affine European problem direct semi-analytic pricing is usually simpler than simulation plus this correction. Generalization to non-affine or path-dependent prices is untested.

As a limited Alfonsi-type comparator, the [script](../../scripts/qem_expansion.py) composes half-flows of the CIR Stratonovich drift, the Gaussian square flow and another half drift, integrating the Gaussian analytically. This is the positive-drift Ninomiya–Victoir splitting for $\delta\ge1$. Its affine Laplace recursion costs $O(n)$, preserves nonnegativity and has bias −4.4640e−10 at 2048 safe steps against the exact CIR transform. The breached case has $\delta=.96$ and falls outside this comparator. We did not implement the low-state replacement, a full stock splitting or a comparison of their price martingales. No general ranking of simulation methods follows.

## 5. Provenance and limits

The [prior art matrix](PRIOR_ART_AUDIT.md) distinguishes classical affine transforms, moment matching, semigroup regularity and error propagation from the specific calculations here. [Claim register and reproduction](ORIGINALITY_AND_LIMITATIONS.md). Internal cross-checks shared context. No external peer review, priority determination or calibration to observed markets has been performed.
