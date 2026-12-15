# An integrable transform defect and European claims

**Status.** INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW. This argument concerns ideal transition probabilities. The fixed-frequency bound in the [previous study](../advanced/weak.md) by itself did not justify inversion. The additional estimates below use both sides of the telescoping sum.

## Proposition

Take constant $k,\theta,\xi,T>0$, $|\rho|<1$, finite carry $b$, deterministic $x_0$, $v_0>0$, and $h=T/n$. Write $(X,V)$ for log Heston and $(X_j,U_j)$ for equal-weight Andersen QE-M with threshold 1.5, exact conditional martingale correction and continuous independent innovations. The state is log spot and variance. Every positive Feller ratio is allowed. Write $P_t,Q_h$ for their expectation operators, respectively. For fixed $0\le p<1$, $q=p+iu$, put
$$
\Phi_h(q)=E e^{qX_n},\qquad \Phi(q)=E e^{qX_T}.
$$
For sufficiently small $h$, there exist $C,c>0$ and finite $M$ independent of $h,u$ such that
$$
 h^{-2}|\Phi_h(q)-\Phi(q)| \le C(1+|u|)^M e^{-c|u|}. \tag{1}
$$
The constants may depend on every fixed parameter, $p$ and the starting state. Moreover the left side before taking absolute values converges to the [interior defect integral](QEM_WEAK_ASYMPTOTIC_EXPANSION.md) for this $q$, denoted $C(q)$. Hence for a Borel function $g$ with $e^{-px}g(x)\in L^1(\mathbb R)$,
$$
 E g(X_n)-E g(X_T)=
 \frac{h^2}{2\pi}\int_{\mathbb R}
       \widehat{(e^{-p\cdot}g)}(u) C(q)\,du+o(h^2),
 \qquad \widehat f(u)=\int e^{-iux} f(x)\,dx. \tag{2}
$$
One may add an affine combination of cash and spot. This includes smooth compactly supported functions and smooth functions bounded by $C e^{a x}$ as $x\to+\infty$ and $C e^{d x}$ as $x\to-\infty$ for $a<p<d$. Smoothness is unnecessary. Claim (2) is an expansion with a possibly vanishing coefficient.

## 1. Transform domain and damping

The discounted-by-carry stocks have constant mean. For the chain this follows stepwise by construction. Indeed $A=\rho(1+kh/2)/\xi-h\rho^2/4$ stays bounded, and the quadratic scale and inverse exponential rate are $O(h)$ uniformly, so the correction exists. For the diffusion stop the stochastic exponential of the stock return at $\tau_m=\inf\{t:V_t\ge m\}$. The stopped integrand is bounded. Under the stopped stock measure the variance drift before stopping becomes $k\theta+(\rho\xi-k)V$. Grönwall gives $E^{(m)}V_{T\wedge\tau_m}\le C$ and the mass at $\tau_m\le T$ is at most $C/m$. Passing to the unstopped exponential on $\tau_m>T$ proves the assertion. Hölder therefore controls the strip used here, without extending the moment domain beyond one.

The exact continuation is $P_s e^{qx}=e^{qx+C_s+D_s v}$ with
$$
 D'_s=\tfrac12\xi^2D_s^2+(\rho\xi q-k)D_s+(q^2-q)/2,
 \qquad C'_s=bq+k\theta D_s,\qquad C_0=D_0=0.
$$
At $D=iz$ the real derivative is $-[(\xi z+\rho u)^2+(1-\rho^2)u^2+p(1-p)]/2$. Thus $\Re D_s\le0$. The radial differential inequality $d|D_s|/ds\le C|D_s|+C(1+u^2)$ follows by projection since the quadratic term has nonpositive radial part. At zero use the right upper derivative. This gives $|D_s|\le C_T(1+u^2)$ and $\Re C_s\le bps$. Backward Itô verification is valid by localization, since for $p>0$ the stopped exponentials have uniformly bounded moments of order $1/p>1$ by the stock bound and for $p=0$ they are bounded.

Let $L=|u|$, $\beta=(1-\rho^2)/2$ and
$$
 I_t=\int_0^t V_s ds,\qquad I^h_j=\frac h2\sum_{i<j}(U_i+U_{i+1}).
$$
Condition on the variance driver, leaving an independent Gaussian stock shock with variance $2\beta I$ in either construction. For any variance-measurable weight $H$, the modulus of the **conditional transform** times $|H|$ is
$$
 |H| e^{-\beta L^2 I} E[e^{pX}\mid \text{variance driver}].
$$
This cancellation would be lost by first taking the modulus of the oscillating stock payoff. After averaging, Hölder bounds the expression by
$$
 C (E|H|^{2/(1-p)})^{(1-p)/2}
       (E e^{-2\beta L^2 I/(1-p)})^{(1-p)/2}. \tag{3}
$$
Use exponents $1/p,2/(1-p),2/(1-p)$, omitting the stock factor when $p=0$. All fixed polynomial moments of the numerical variance are uniformly bounded. For integer $m\ge2$ expand $(\sqrt{\mu-a}+\sqrt a Z)^{2m}$ on a quadratic row with conditional mean $\mu=e^{-kh}v+\theta(1-e^{-kh})$ and $a\le Ch$. The zero-noise term is bounded by $(1+Ch)v^m+Ch$ and the remaining even terms by $Ch(1+v^m)$. On the exponential row $\mu,v=O(h)$ and the inverse rate is $O(h)$, giving $O(h^m)$. Iteration gives the assertion. Exact CIR moments follow by the generator on powers and localization.

For every fixed $B>0$ and $s\ge T/3$ up to $T$,
$$
 E_v e^{-B L^2 I_s} =
 \exp\left(-z_s v-k\theta\int_0^s z_a da\right)
 \le C e^{-cL},\qquad z'=B L^2-kz-\xi^2 z^2/2,\quad z_0=0. \tag{4}
$$
The representation follows by bounded backward Itô verification including killing. For $L$ large and $0\le z\le\eta L$, small fixed $\eta>0$, the derivative exceeds $B L^2/2$, so the solution reaches $\eta L$ within $O(1/L)$ and stays above it. This estimate includes $v=0$. Applying (3) at $x=v=0$ proves $|e^{C_s}|\le C e^{-cL}$ for these maturities.

For the chain we need a bound only at **positive initial variance**. Let $\mu=e^{-kh}v+\theta(1-e^{-kh})$. For $r\ge0$,
$$
 \log E_v e^{-rU_1}\le-\frac{r\mu}{1+C h r}\le-rv+C' h(r+r^2)v. \tag{5}
$$
Indeed the quadratic row with scale $a=O(h)$ gives $-\tfrac12\log(1+2ar)-(\mu-a)r/(1+2ar)\le-\mu r/(1+2ar)$. On the exponential row with weight $w$ and rate $\lambda=w/\mu$, use $\log(1-wr/(\lambda+r))\le-\mu r/(1+r/\lambda)$ and $1/\lambda=O(h)$. The final inequality uses $1-e^{-kh}\le kh$.

For $jh\ge T/3$ and $L\ge1$,
$$
 E_{v_0} e^{-B L^2 I^h_j}\le C e^{-cL}. \tag{6}
$$
When $hL>1$ use $I^h_j\ge hv_0/2$. Otherwise put $r_i=\min(\eta L,i B h L^2/4)$. Choose $\eta>0$ small so $C(r_i+r_i^2)\le B L^2/4$ in (5). Inductively the expectation over $i$ steps starting at $v$ is bounded by $e^{-r_i v}$. Indeed each backward step contributes at least $B h L^2v/2$ in the negative exponent from the left endpoint, while (5) loses at most $B h L^2v/4$. Thus $r_j=\eta L$ for all sufficiently large $L$. Bounded frequencies are absorbed into $C$. In particular (4) and (6) imply uniform finite negative moments of arbitrary fixed order for these integrated variances by integrating the Laplace bounds against $t^{a-1}/\Gamma(a)$ at $L=\sqrt{t/B}$, $a>0$. No inverse moment of a single QE variance node was assumed.

## 2. A uniform local estimate on the growing frequency window

Put $R=1+u^2$ and work first on $hR\le\epsilon_0$. For $s+h\le T$ write
$$
 (Q_h-P_h)P_s e^{qx}=e^{qx+C_s}H_s(v).
$$
Then, with constants independent of $h,s,u,v$,
$$
 |H_s(v)|\le C h^3(1+v)R^M. \tag{7}
$$
Here are the remainder details. Use $t=D_s$, $c_0=\rho/\xi$, $y=t+c_0 q$, $J(q)=(kc_0-1/2)q+(1-\rho^2)q^2/2$, $F(z)=-kz+\xi^2z^2/2$, $B_v(z)=k\theta z+vF(z)$. In the log MGF $G(z)$ of $U_1-v$, the needed arguments $y+hJ(q)/2,A$ have modulus $\le CR$. For small enough $\epsilon_0$ the series at the origin is valid throughout that disk. On quadratic rows expand $-\log(1-2az)/2+(\mu-a)z/(1-2az)-vz$ through degree three. Its tail is bounded by $C(a^4+\mu a^3)|z|^4$. On exponential rows, with weight $w$ and rate $\lambda$, use the difference of the logarithms of $1-(1-w)z/\lambda$ and $1-z/\lambda$, minus $vz$. Its tail from degree three is $O(h^3|z|^3)$. These series also select the complex log branch. Using the exact matched first two moments and third cumulant $3\xi^4vh^2/2+O((1+v)h^3)$ on both rows yields
$$
 G(z)=h B_v(z)+h^2 B'_v(z) F(z)/2+O(h^3(1+v)R^4).
$$
Insert this into $qbh+G(y+hJ(q)/2)+hv[J(q)-qJ(1)]-qG(A)$. Expanding the polynomials and using $F(c_0)+J(1)=0$ leaves through degree two
$$
 h[qb+B_v(y)+vJ(q)-qk\theta c_0]+h^2 B'_v(y)[F(y)+J(q)]/2.
$$
The exact increment exponent $C_{s+h}-C_s+(D_{s+h}-D_s)v$ has precisely these two terms by its ODE. Its third time derivative is bounded by $C(1+v)R^4$ by differentiating the polynomial ODE twice and using $|D|\le C R$. A fixed polynomial in $R$ thus bounds both remainders after extracting $h^3(1+v)$. Add $tv$ to both increment exponents. Their exponentials have modulus at most $e^{pbh}$ by the stock mean and $\Re t\le0$. Integrating the exponential along the segment joining the exponents proves (7), including unbounded $v$.

## 3. Prefix and suffix

Telescope with $s=T-(j+1)h$ and $0\le j<n$. Each term equals
$$
 e^{C_s} E[e^{qX_j}H_s(U_j)].
$$
If $s\ge T/3$, use (4) for $e^{C_s}$ and (7), Hölder and variance moments for the expectation. Otherwise $jh\ge T/3$ for $h\le T/3$, so use (3), (6), (7) on the prefix and the bounded $e^{C_s}$. Each term is bounded by $C h^3 R^M e^{-cL}$. Summation proves (1) on this window. For $hR>\epsilon_0$, (3)–(6) directly bound each terminal transform by $C e^{-cL}$, and $h^{-2}<R^2/\epsilon_0^2$. This proves (1) globally after enlarging the polynomial.

For fixed frequency the interior calculation of the local coefficient is algebraic and applies to this strip. For clarity about passage to the limit, couple the grid by the same Brownian motions as in the [grid argument](../advanced/COUPLING.md). At $j=\lfloor a/h\rfloor$, $0<a<T$, the states converge in probability to $(X_a,V_a)$, with $V_a>0$ almost surely by the CIR transition law. The local normalized defect therefore converges in probability to its interior limit on the varying continuation by compact convergence and continuity. Its modulus including the prefix is bounded by $C_u e^{pX_j}(1+U_j)$. Choose $d>1$ with $dp<1$ and use Hölder with the first stock moment and variance moment of order $d/(1-dp)$ to bound its $d$-th moment uniformly. Uniform integrability permits passage to expectations. Dominated convergence over $a$ gives $C(q)=\int_0^T P_a D P_{T-a} e^{qx}(x_0,v_0)\,da$ with $D$ the interior local defect operator. The time argument also controls neighborhoods of zero, without requiring a uniform expansion there.

## 4. Inversion and exclusions

The weighted laws $e^{px}\,d\mathbb P_X(x)$ have bounded continuous densities by (3)–(6) and Fourier inversion. Pairing those densities with the integrable damped payoff and applying (1) and dominated convergence proves (2). The scaled density differences in fact converge uniformly to the inverse transform of $C(q)$ by the same $L^1$ domination. No differentiation of an unbounded call payoff is needed.

For $K>0$ choose $p=1/2$. Subtract $\min(e^x,K)$ from stock for the call and from cash $K$ for the put. Thus in (2) the call and put multiplier is $-K^{1-q}/(1/4+u^2)$. For a unit cash digital paying above strike the multiplier is $K^{-q}/q$, directly by integration. Apply the common deterministic discount to prices. These formulas allow strike derivatives on compact positive strike sets by exponential domination. They identify a coefficient, without establishing it is nonzero at any prescribed strike.

If $v_0=0$ and $\xi^2/(2k\theta)>1.5$, each zero row has strictly positive probability of another zero. At every finite $n$ the all-zero path has positive mass, producing a log-price atom since $I^h_n=0$. The remaining paths have positive Gaussian variance. Their weighted transform tends to zero at infinity, while the atom survives. This disproves (1) in that setting and prevents uniform negative-moment control there. It does not settle a fixed-strike expansion in this case. At perfect correlation the independent smoothing term vanishes. For contours beyond the strip the stock mean no longer controls the tilt and Riccati explosion must be checked separately. We make no extension to arbitrary path-dependent claims, general polynomial growth in both state variables, or uniform constants as $T$ or $v_0$ tends to zero.

## 5. Exact order except possibly at isolated strikes

A sufficient condition can be checked by real arithmetic. Use the raw local symbol $H$ of the [commutator calculation](INDEPENDENT_PROOF_AUDIT.md), with $c_0=\rho/\xi$, $d=\xi^2/2$, $\mu(v)=k(\theta-v)$, $\delta=4k\theta/\xi^2$, $J_1=kc_0-dc_0^2$. In this notation
$$
 H(1,0,v)=J_1[-k\mu(v)+2d\mu(v)c_0+2d^2vc_0^2-dvJ_1]/12
             +\xi^6(1-\delta)c_0^3/48.
$$
The normalized bias coefficient satisfies
$$
 \lim_{q\downarrow 0,\ q\in\mathbb R}\frac{C(q)}q
 =T\left[-k\mu(\bar v)(kc_0-1/2)/12-H(1,0,\bar v)\right],
 \qquad \bar v=\theta+(v_0-\theta)\frac{1-e^{-kT}}{kT}. \tag{8}
$$
Indeed the defect integral has integrand
$$
 E\left[e^{qX_a+C_{T-a}+D_{T-a}V_a}
 \left(H(q,D_{T-a},V_a)-qH(1,0,V_a)\right)\right].
$$
For small positive real $q$, $D_s,C_s=O(q)$ uniformly by the Riccati equations. In $H$ the splitting term is $J(q)[-k\mu(v)+O(q)(1+v)]/12$ and the endpoint term is $O(q^3)$. After division by $q$ the integrand is dominated inside the expectation by $C(1+e^{X_a/2})(1+V_a)$ for $q\le1/2$ small, integrable jointly in $a$ and the outcome. The linearity in $V_a$ of the resulting limit yields (8).

Suppose (8) is nonzero. Then $C(q)$ cannot vanish identically on $\Re q=1/2$. To see this, $C$ is holomorphic on $0<\Re q<1$ by the displayed defect integral. On any compact subdomain the Riccati solutions remain bounded uniformly and depend holomorphically on $q$ by local analytic ODE dependence iterated to time $T$. For $p_*<1$ the largest real part there, the random integrand is bounded by $C(1+e^{p_*X_a})(1+V_a)$, integrable as before. Morera's theorem applies. Vanishing on the line would imply vanishing on the strip by the identity theorem, contradicting (8).

For each of the call, put and cash digital, factor the nonzero real strike power $K^{1/2}$ or $K^{-1/2}$ out of the coefficient. The remainder as a function of $\log K$ is the Fourier transform up to normalization of $C(1/2+iu)$ multiplied by $-1/(1/4+u^2)$ or $1/(1/2+iu)$. These are continuous non-identically-zero integrands with an exponential tail by (1). The Fourier transforms extend analytically to a strip around the real log-strike axis, and are not identically zero by Fourier uniqueness. Thus the set of positive strikes where the coefficient vanishes has no accumulation point in $(0,\infty)$. At all other strikes the bias has **exact order two** in absolute value.

For the two [test cases](../advanced/weak.md) with the specified decimal inputs treated as exact, $T=1/2$ and $v_0=1/25$, substitution in (8) gives
$$
 \text{safe}:\quad \frac{18862364+10855441e^{-1}}{16384000000},
 \qquad
 \text{breach}:\quad \frac{269353}{192000000}.
$$
Both are strictly positive even using only $0<e^{-1}<1$. The conclusion concerns all strikes outside a possibly empty discrete exceptional set for each payoff. It does not locate those exceptions or certify that a chosen ATM strike is outside them.
