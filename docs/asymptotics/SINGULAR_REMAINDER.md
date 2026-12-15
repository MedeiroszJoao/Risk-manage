# Fractional and logarithmic weak remainders without regime switching

Status: INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW. New derivation; priority in the literature not established. The observable is a variance Laplace test, not a joint Heston stock payoff. This note uses the ideal QE transition with continuous Gaussian innovations and threshold 1.5 (quadratic at equality). It does not modify production dynamics.

## 1. Statement

Let k, theta, xi, T, lambda > 0 be fixed, v0 >= 0, h=T/n, delta=4 k theta/xi^2, nu=delta/2, alpha=xi^2/4, d=exp(-kh), and c=alpha(1-d)/k. Let f(v)=exp(-lambda v), and b_f(h)=(Q_h^n-P_T)f(v0). For delta>=4/3 the QE chain uses only the quadratic branch, since psi<=2/delta<=1.5. Put c_t=alpha(1-exp(-kt))/k, A_t=(1+2 c_t lambda)^(-nu), B_t=lambda exp(-kt)/(1+2 c_t lambda). The exact continuation is P_t f(v)=A_t exp(-B_t v).

The second-order coefficient is
$$C_2=\frac{\xi^6(\delta-1)}{48}P_T f(v_0)\int_0^T B_s^3\,ds.$$
Let R(h)=b_f(h)-C_2 h^2. The following are internal proof results:

* 2/3 <= nu < 1, v0 >= 0: R(h)=-Theta(h^(2+nu)).
* nu=1, v0>0: R(h)=-L_+ h^3 log(1/h)+o(h^3 log(1/h)), where
$$L_+=\alpha^4\int_0^T A_{T-t}B_{T-t}^3\,\frac{\exp[-e^{-kt}v_0/(2c_t)]}{2c_t}\,dt>0.$$
* nu=1, v0=0: R(h)=-L_0 h^3 log^2(1/h)+o(h^3 log^2(1/h)), where
$$L_0=\frac{\alpha^3}{4}A_T B_T^3>0.$$
* nu>1: R(h)=O(h^3) for v0>0; for v0=0 the argument gives R(h)=-Theta(h^3 log(1/h)). No cubic coefficient is identified here.

The first result is a two-sided bound, not a limit coefficient. In particular no claim about the general range 0<nu<2/3 is made. Compare the separate dimension-one threshold-switching result in FRACTIONAL_COEFFICIENT.md. All parameters are fixed as h tends to zero; no uniformity as delta approaches a regime boundary is claimed.

## 2. Exact third-cumulant residual

Set m=dv+delta c, y=m/c, x=a/c, where a is the quadratic scale. Matching variance gives 4xy-2x^2=4y-2delta. For delta>1 and y>=delta the admissible root has
$$x=y-\sqrt{y^2-2y+\delta}=1-e,\quad e=\frac{\delta-1}{\sqrt{(y-1)^2+\delta-1}+y-1}>0.$$
In particular 0<x<1, and ye is bounded above and below by positive constants depending on delta. The exact conditional third-cumulant difference (QE minus CIR) from the earlier algebra simplifies to
$$\Delta_3=c^3[8(1-\delta)+g(y)],\qquad g(y)=12(\delta-1)e+4e^3.$$
To check, insert x in -4x^3+12x^2-12delta x+4delta. Thus g>0, g(y) is comparable to 1/y uniformly on y>=delta, and
$$g(y)=6(\delta-1)^2/y+O(y^{-2}).$$
This last term is the outer singularity that survives even without the exponential branch. It is an exact algebraic consequence of the moment matching, not a fitted slope.

## 3. Uniform relative Laplace defect and comparison at boundary scale

For r>=0 set z=cr. Conditional log Laplace transforms are
$$L_Q(z)=-\tfrac12\log(1+2xz)-(y-x)z/(1+2xz),$$
$$L_P(z)=-\tfrac{\delta}{2}\log(1+2z)-(y-\delta)z/(1+2z).$$
The second formula uses the exact noncentral chi-square transition. For integer l>=1 the normalized cumulant of QE is 2^(l-1)(l-1)![l y x^(l-1)-(l-1)x^l], and the exact counterpart replaces x by 1 in the first term and x^l by delta in the second. The differences at l=1,2 vanish. For l>=3, y|x^(l-1)-1| <= (l-1)ye, while |x^l-delta| <= 1+delta. After division by l!, the coefficient differences are bounded by C l 2^l independently of v. Consequently for fixed eta=1/8 and 0<=cr<=eta,
$$|L_Q(cr)-L_P(cr)|\le C(cr)^3.$$
For r in a fixed bounded interval, the same convergent series gives
$$L_Q(cr)-L_P(cr)=-r^3\Delta_3/6+O(c^4),$$
uniformly in v, including v=0. These estimates are relative/logarithmic; an absolute transform error alone would not control inverse moments.

Let M_Q(j,r)=E exp(-r U_j) and M_P(j,r)=E exp(-r V_{jh}) with the same initial state. The exact continuation of exp(-r v) after i steps has exponent r_i=d^i r/(1+2c_{ih}r) and a positive prefactor. Apply the one-step relative inequalities to every continuation, and use positivity of Q to iterate them. This gives
$$e^{-E_j}M_P(j,r)\le M_Q(j,r)\le e^{E_j}M_P(j,r),\qquad E_j=C\sum_{i=0}^{j-1}(cr_i)^3.$$
For jh<=T, c_{ih}=c sum_{l<i}d^l>=c i exp(-kT). Bounding the sum by a first term and an integral gives E_j<=C[(cr)^3+(cr)^2]<=C'(cr)^2. Thus the two transforms are comparable, uniformly in h,j and 0<=r<=eta/c; their relative difference is bounded by C(cr)^2. This comparison is a proof for the QE chain itself, not an assumption that continuous CIR boundary occupation transfers to the numerical chain.

## 4. Negative moments from the comparison

Write I_j=E (U_j+c)^(-1), J_j=E (U_j+c)^(-2). Tonelli gives I_j=integral_0^infty exp(-cr) M_Q(j,r) dr and J_j with the additional factor r. On [0,eta/c] use the preceding comparison. On the remainder use monotonicity of M_Q and its value at eta/c. The I tail is at most C c^(-1) M_P(j,eta/c), bounded by a constant times the truncated exact integral over [eta/(2c),eta/c], using monotonicity of M_P there. The same holds with c^(-2) and r for J. Therefore these inverse moments are comparable to the corresponding truncated exact integrals.

The exact transform is
$$M_P(j,r)=(1+2c_t r)^{-\nu}\exp[-e^{-kt}v_0 r/(1+2c_t r)],\qquad t=jh.$$
If v0>0, M_P(j,r)<=C(1+r)^(-nu) uniformly on [0,T]: for tr<=1 the exponential is bounded by exp(-C r); otherwise the product is bounded by C r^(-nu)t^(-nu)exp(-C/t). For t in [T/2,T] there is also a lower bound C'(1+r)^(-nu). It follows by integrating up to eta/c that the sum of I_j is comparable to n c^(nu-1) if nu<1, to n log(1/c) if nu=1, and is O(n) if nu>1.

If v0=0, M_P(j,r)=(1+2c_t r)^(-nu), with c_t comparable to t. For j>=1 the inverse-moment comparisons give
* nu<1: I_j comparable to c^(nu-1)t^(-nu);
* nu=1: I_j comparable to t^(-1)log(1+t/c);
* nu>1: I_j comparable to t^(-1).

The initial contribution is I_0=1/c. The elementary sums yield, respectively, total orders h^(-1)c^(nu-1), h^(-1)log^2(1/h), and h^(-1)log(1/h). All comparisons hold with constants depending on fixed model data. Multiplying by exp(-B v), B in a fixed bounded interval, changes each inverse-moment expectation by at most B, since 1-exp(-B v)<=B v. Replacing v+c by m in comparisons only changes multiplicative constants.

## 5. Telescoping and isolation of the singular term

For s_j=T-(j+1)h, the local defect equals
$$P_{s_j+h} f(v)\{\exp[L_Q(cB_{s_j})-L_P(cB_{s_j})]-1\}.$$
The preceding series expands the brace to -B_{s_j}^3 Delta_3/6+O(c^4), uniformly in v and s_j. This implies an absolute O(h^3) local weak defect and O(h^2) global bound, also uniformly for shorter horizons and bounded nonnegative exponents. In the telescoping sum the constant part 8(1-delta)c^3 of Delta_3 therefore contributes C_2 h^2+O(h^3): use E[P_{T-jh} f(U_j)]=P_T f(v0)+O(h^2), c=alpha h+O(h^2), and the Riemann sum for B_s^3. The remaining identity is
$$R(h)=-\frac{c^3}{6}\sum_{j<n} B_{s_j}^3 E[P_{s_j+h}f(U_j)g(m_j/c)]+O(h^3). \tag{1}$$
Here m_j=dU_j+delta c. The time-dependent positive prefactors A and B are bounded above and bounded away from zero. Since g(y) is comparable to 1/y, the sum with c^3 is comparable to c^4 times the weighted I sum in section 4. Subtracting O(n) from a divergent inverse-moment sum cannot change its order. For 2/3<=nu<1 and either initial condition the negative term dominates the O(h^3) remainder. For nu>1, positive initial variance gives the upper bound only; with zero initial variance the negative logarithmic term dominates. These prove the stated bounds without assuming a general fractional coefficient exists.

## 6. Sharp critical log coefficients

Now delta=2 (nu=1). The sharper relative comparison in section 3 yields
$$|E(U_j+c)^{-1}-E(V_t+c)^{-1}|\le
\begin{cases} C,&v_0>0,\\ C/t,&v_0=0,\ t=jh\ge h.\end{cases}$$
Indeed the truncated integral of the difference is bounded by C c^2 integral_0^{eta/c} r^2 M_P(j,r) dr. Use M_P<=C/(1+r) or <=C/(1+tr), respectively. The remaining tail for each law is bounded by C c^(-1) M_P(j,eta/c). Similarly J_j<=C/c for positive v0 and <=C/(ct) for zero v0 with t>=h. The j=0 inverse moment is exact.

Replace g(y) by 6/y in (1); the resulting error is O(c^5 sum J_j), i.e. O(h^3) for positive v0 or O(h^3 log(1/h)) for zero v0 (the j=0 term is O(h^3)). Replacing 1/m by 1/(v+c) has error bounded by C h/(v+c)+C c/(v+c)^2; it contributes at most the same lower order, using section 4. Removing exp(-B_{s_j+h}v) from the inverse moment costs O(h^3), and replacing the QE inverse moment by the exact one costs O(h^3) or O(h^3 log(1/h)), respectively. Thus the leading negative term is c^4 times the sum of A_{s_j+h} B_{s_j}^3 E(V_{jh}+c)^(-1).

For positive v0 and fixed t>0, the exact transform satisfies r M_P(t,r) -> p_t(0)=exp[-e^(-kt)v0/(2c_t)]/(2c_t), uniformly on compact time intervals away from zero. Integrating e^(-cr) gives E(V_t+c)^(-1)/log(1/c) -> p_t(0), by splitting the integral at a fixed large r and at 1/c. The uniform C/(1+r) bound supplies domination even when t varies, so dominated convergence of the step-function time integrals proves L_+ in section 1.

For zero v0 the exact inverse expectation for j>=1 is
$$E(V_t+c)^{-1}=\frac{e^{c/(2c_t)}E_1(c/(2c_t))}{2c_t},\quad E_1(x)=\int_x^\infty e^{-z}dz/z.$$
It equals [log(1+t/c)+O(1)]/(2c_t) uniformly for t>=h. Use c_t=alpha t[1+O(t)], log(1+t/c)=log(1+j)+O(1), and A_{s_j+h}B_{s_j}^3=A_T B_T^3+O(t+h). Replacing these smooth factors by their initial-time values costs O(h^(-1)log(1/h)) in the sum. The harmonic-log sum is sum_{1<=j<n} log(1+j)/j=0.5 log^2(n)+O(log n); j=0 contributes only 1/c. Hence
$$\sum_{j<n} A_{s_j+h}B_{s_j}^3 E(V_{jh}+c)^{-1}\sim
\frac{A_T B_T^3}{4\alpha h}\log^2(1/h).$$
Multiplication by c^4 proves L_0. The additional log is a time-endpoint effect from starting at zero, not a second microscopic switching layer.

## 7. Numerical diagnostics and what they do not establish

The independent script qem_singular_remainder.py uses stable e and g rather than subtracting two option prices. It estimates the positive leading singular reward in (1) along independently simulated all-quadratic QE paths (16384 per cell, 12 cells, 166723584 updates total). Its reported standard errors are the IID standard errors of the per-path reward; they do not quantify the omitted O(h^3) remainder or prove asymptotics. Parameters k=1.5, xi=0.5, T=0.5, lambda=10, theta=delta xi^2/(4k). The 12 configurations, seeds and raw aggregate outputs are in reports/asymptotics/singular_remainder.csv. All five targeted tests passed locally on Python 3.13.5, NumPy 2.3.5 and SciPy 1.17.0. CI for the combined repository is separate.

For nu=0.75 and v0=.04, the estimated positive normalized reward at 64, 256, 1024, 2048 steps was .01745, .01859, .02056, .02102 (not proof of a limiting coefficient). At nu=1 and v0=.04 the predicted positive log coefficient is .0248214994861; the 2048-step diagnostic is .0235238646194 (SE .000462858604), so finite-grid discrepancy is still material. At nu=1 and v0=0 the predicted log-squared coefficient is .00149739385570; the 2048-step diagnostic is .006252675083 (SE .0000689495), far from the asymptotic coefficient. An independent exact-CIR inverse-moment proxy computed with E_1 yields .006165219169 at 2048 and .004266381469 even at 2097152 steps. The proxy is not the QE reward, and the numerical results do not validate the zero-start limit at accessible grids. They are consistent with very slow logarithmic corrections. No fitted exponents or artificially tightened confidence intervals are used. The analytic critical coefficients depend on the proof above.

## 8. Scope, prior art, next questions

Andersen's QE is the object of analysis: https://doi.org/10.21314/JCF.2008.189. The exact CIR transition and standard transform are classical, e.g. https://doi.org/10.1007/s10182-022-00459-3. The telescoping strategy belongs to the weak-error tradition of Talay and Tubaro (https://doi.org/10.1080/07362999008809220). Bayer and Breneis (https://doi.org/10.1080/14697688.2024.2391523) explicitly describe historical difficulty with a proved rate for the original QE. Those references are background, not prior-art clearance. Targeted searches for Andersen QE fractional/logarithmic weak error did not locate an identical result, but this is not an exhaustive literature audit. The proof is internal; reviewers should especially attack the uniform relative Laplace comparison, inverse-moment tail bounds, and the critical double-log summation. General nu<2/3, an exact fractional coefficient for the full all-quadratic interval, joint log-Heston/payoff singular remainders, and certified numerical enclosures remain open. The simulator is unchanged.
