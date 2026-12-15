# Independent reconstruction via symmetric splitting

**Status.** INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW. The calculation below uses operator products in place of the direct time expansion of two joint log transforms. It is an internal cross-check. The arguments share the model, transition, and some standard identities with the direct derivation. External validation and priority remain open.

## A. Reduction to a scalar problem

Take fixed $T>0$, $k,\theta,\xi>0$, $|\rho|<1$, constant carry $b$, deterministic initial $(x,v)$ with $v\ge0$, and $h=T/N$. Use the usual nonnegative CIR solution with drift $\mu=m_0-kv$, $m_0=k\theta$, noise $\xi\sqrt V dW$, and log spot with drift $b-V/2$ and noise $\sqrt V(\rho dW+\sqrt{1-\rho^2}dB)$ for independent Brownian motions. We use the exact-arithmetic, threshold 1.5, equal-weight QE-M kernel with continuous independent innovations. All asymptotics hold for fixed parameters, including small positive $m_0$. The constants need not remain bounded as $m_0$ goes to zero.

Write $d=\xi^2/2$, $c=\rho/\xi$, $A=\mu\partial_v+dv\partial_{vv}$ and

$$
f=e^{qx+tv},\quad z=t+qc,\quad J=(kc-1/2)q+(1-\rho^2)q^2/2,\quad W_J=Jv
$$

where $W_J$ is a multiplication operator. Initially take $q$ imaginary, $\Re t\le0$. Integrating the equation for $V$ eliminates the correlated Brownian integral. Conditional on the variance driver, the exact log increment is Gaussian with mean $(b-cm_0)h+c(V_h-v)+(kc-1/2)I$ and variance $(1-\rho^2)I$, $I=\int_0^h V_s ds$. Thus after factoring out $e^{qx+q(b-cm_0)h-qcv}$ the exact expectation acts on $e^{zv}$ by the Feynman–Kac operator with generator $A+W_J$. Trapezoidal $I=h(v+V_h)/2$ with **exact** endpoint gives instead

$$
S_h=e^{hW_J/2}e^{hA}e^{hW_J/2}.
$$

Here and below only a short-time calculation is needed for the uncorrected kernel, including at $q=1,t=0$. To justify the operator algebra on exponentials, the exact scalar transform has coefficients $a'=m_0 r$, $r'=-kr+dr^2+J$, $a(0)=0,r(0)=z$. Solutions are analytic near time zero uniformly for bounded inputs by the polynomial ODE. The formula follows by stopped Itô and uniform integrability on a sufficiently short interval. Indeed for any fixed $L>0$, choose $R(0)>2L$ and solve $R'=kR-dR^2$ until $R>L$. Then $\exp(R(s)V_s-m_0\int_0^s R(u)du)$ is a nonnegative local martingale. Stopping at level $y$ gives $P(\sup V_s\ge y)\le C(v)e^{-Ly}$ there. One can choose $L$ larger than twice the required transform exponents and shorten time further. The same argument applies to endpoint products. Differentiating the ODE representation gives precisely the generator powers at zero, also at $v=0$. No assertion about operator-norm analyticity or a choice of principal logarithm is needed.

## B. Two commutators and one endpoint replacement

Let $[A,B]=AB-BA$. Multiplication of the three Taylor polynomials gives

$$
S_h-e^{h(A+W_J)}
=h^3\left(\frac{[A,[A,W_J]]}{12}-\frac{[W_J,[W_J,A]]}{24}\right)+O(h^4)
$$

on these modes locally uniformly in $v$. In particular the $AW_JA$ coefficient is $-1/6$ and the $W_JAW_J$ coefficient is $1/12$. Direct differentiation gives

$$
[A,W_J]=J(\mu+2dv\partial_v),\qquad
[A,[A,W_J]]=J(-k\mu+2d\mu\partial_v+2d^2v\partial_{vv}),
\qquad [W_J,[W_J,A]]=2dvJ^2 .
$$

The resulting order-three symbol on $e^{zv}$ is
$H_S=J(-k\mu+2d\mu z+2d^2vz^2-dvJ)/12$.
The difference of the **logs** of these exponential-affine outputs has the same coefficient because the relative errors start in degree three. Their log remainders are bounded by $Ch^4(1+v)$ globally by analyticity of the scalar coefficients. This step avoids an exponential-in-$v$ remainder bound.

Now replace the exact endpoint. Set $s=\xi^2(1-e^{-kh})/(4k)$, $\delta=4m_0/\xi^2$, $m=e^{-kh}v+\delta s$. The exact endpoint has cumulants

$$
K_j(u,l)=2^{j-1}(j-1)! [jm u^{j-1}-(j-1)l u^j]
$$

at $(u,l)=(s,\delta)$, by expanding $-l\log(1-2u z)/2+(m-lu)z/(1-2u z)$. Matching the second cumulant to the quadratic endpoint $(a,1)$ gives $2m(a-s)=a^2-\delta s^2$. Substitution into $K_3(a,1)-K_3(s,\delta)$ gives

$$
12(a+s)(a^2-\delta s^2)-16(a^3-\delta s^3).
$$

Both scales are $O(h)$ uniformly, and $m|a-s|=O(h^2)$. Consequently the sum of log-series differences for $j\ge4$ at bounded arguments is $O(h^4)$ by factoring the difference of powers and summing a geometric series with polynomial weights. On compact subsets of $v>0$, $a/s\to1$. The normalized third cumulant difference tends there to $\xi^6(1-\delta)/8$. In the exponential regime $m=O(h)$, the atom plus exponential law has positive weight $2/(1+\psi)$ bounded below and exponential scale $O(h)$. Matching the first two moments still leaves an $O(h^3)$ log difference, with no assertion that the cubic coefficient agrees. Each logarithm uses its power series at the identity or the displayed analytic affine exponent, never a wrapped log of the final transform.

The endpoint log is evaluated at $z+hJ/2$, so the interior uncorrected symbol is

$$
H(q,t,v)=H_S+\xi^6(1-\delta)z^3/48.
$$

The martingale step subtracts the log of the **uncorrected** conditional stock multiplier less $bh$ from the raw log increment. The exact log multiplier at $(1,0)$ is $bh$ by the same short-time ODE. Thus the correct centered symbol is

$$
R(q,t,v)=H(q,t,v)-qH(1,0,v),\qquad Df=R(q,t,v)f .
$$

This derivation gives a differential operator by replacing $q,t$ by $\partial_x,\partial_v$, holding coefficients on the left. The sign is numerical minus exact. A sign reversal in the splitting commutator, centering the variance term alone, or assuming exact CIR sampling implies exact integration of the stock all fail this calculation. For example $\rho=0$ gives $J=(q^2-q)/2$, $H(1,0,v)=0$ and a generally nonzero $H_S$ even if $\delta=1$.

## C. Passage to the global error

For imaginary $q$ and $\Re t\le0$ both complete exponents have nonpositive real part. Integration of the exponential on the segment joining them yields a local bound $Ch^3(1+v)$, uniform in $x$. For exact continuation times in $[0,T]$ the input coefficients remain bounded. Indeed the variance exponent $D_0$ obeys

$$
D_0'=dD_0^2+(\rho\xi q-k)D_0+(q^2-q)/2 .
$$

The drift at the imaginary axis points inward by completing a square, and the cubic term of $(|D_0|^2)'$ is nonpositive in the left half plane. Grönwall gives boundedness. The bounded backward martingale then identifies the exact continuation. Summing local bounds under the exact first moment recursion of the numerical chain proves the previous $O((1+v)h^2)$ bound, uniformly also at intermediate grid horizons.

Let $j=\lfloor s/h\rfloor$ for $0<s<T$. This bound for joint characteristic functions gives convergence in law of the numerical node to $(X_s,V_s)$ by Lévy continuity. Its variance component has a bounded second moment by exact matching of conditional first and second moments. The CIR marginal has no atom at zero since $\delta>0$, seen by sending the Laplace frequency to infinity in the exact endpoint transform. Hence the expected normalized local defect applied to $P_{T-(j+1)h}f$ converges to $P_sDP_{T-s}f$. To see this, truncate to compact sets away from zero, use local uniform convergence there, then remove truncation by tightness, uniform integrability and the vanishing limiting mass of shrinking neighborhoods of zero. In particular the limsup of the numerical occupation fraction of $[0,\epsilon]$ is at most $T^{-1}\int_0^T P(V_s\le\epsilon)ds$ by the closed-set inequality and bounded reverse Fatou. This bound tends to zero. Uniform expectation bounds permit dominated convergence in $s$ for the piecewise-constant telescoping sum. The result, including $v_0=0$, is

$$
h^{-2}(Q_h^N-P_T)f\longrightarrow\int_0^T P_sDP_{T-s}f\,ds .
$$

The integrated result uses the interior operator only. Its assigned value at zero in this integral has no effect. In contrast a one-step claim with the interior coefficient at zero can fail.

## D. Smooth tests with polynomial growth

**Additional internal proposition.** The same global expansion holds for restrictions to $\mathbb R\times[0,\infty)$ of $C^{14}(\mathbb R^2)$ functions whose derivatives through order 14, including order zero, grow at most polynomially. This is a sufficient regularity assumption. The variables are **log** spot and variance. This proposition alone excludes ordinary call and digital payoffs. Constants may depend on the polynomial degree and the corresponding weighted derivative suprema.

**Regularity argument.** Write $L$ for the exact log-Heston generator and $P^{[n]}$ for its semigroup with carry shifted by $n\rho\xi$ and variance immigration by $nd$. The drift of variance is then $m_0+nd-kv$. Put $B=(\partial_{xx}-\partial_x)/2$. For $u_n(s)=\partial_v^nP_s f$, differentiation of the affine coefficients of $L$ suggests

$$
u_n(s)=e^{-nks}P_s^{[n]}\partial_v^n f
+n\int_0^s e^{-nk(s-r)}P_{s-r}^{[n]}B u_{n-1}(r)\,dr .
$$

For a pure Fourier mode this identity follows directly by applying $\partial_s-L^{[n]}+nk$ to $D_0(s)^nP_s f$ and using the ODE above, then integrating along the shifted process. All mode derivatives on a fixed frequency are bounded. The ODE also gives $|D_0(s)|\le C_T(1+|t|+|q|^2)$ for imaginary inputs by the radial inequality. Thus the formula integrates against a Schwartz transform for smooth compactly supported data. Log derivatives commute with all shifted evolutions by translation invariance.

Iterate this formula for $\partial_x^a u_n$ with $a+n\le7$. Each reduction in $n$ costs at most two log derivatives, so all terms use at most $a+2n\le14$ input derivatives. All shifted processes have uniform finite moments of arbitrary polynomial order up to $T$ with polynomial dependence on initial conditions by Itô on powers of $V$, followed by the drift bound and Brownian moment inequalities for $X$. This also bounds finite compositions of the shifted operators. Approximate the given global extension by smooth cutoffs of increasing radius and mollification. Derivatives through order 14 converge locally uniformly and satisfy common polynomial bounds by Leibniz and convolution. The iterated formulas converge locally uniformly in states and $s\in[0,T]$ by truncation using higher moments. This proves continuity and polynomial bounds for all continuation derivatives through order seven, including one-sided variance derivatives at zero.

**Consistency argument.** The joint increment logs in B are analytic near the origin in $(q,t)$ with difference uniformly bounded there by $Ch^3(1+v)$, and divided by $h^3$ they converge to $R$ locally uniformly in the interior. Both logs individually are $O(h(1+v))$ by the moment formulas. Cauchy bounds apply to each fixed cumulant. Moment-cumulant polynomials therefore imply that each raw increment moment difference through degree six is bounded by $Ch^3(1+v)^6$ and its normalized interior limit is the corresponding derivative of $R$ at zero, because every product involving another cumulant contributes an extra $h$.

For every fixed $p\ge2$, each exact or numerical joint increment has conditional absolute moment of order $p$ bounded by $C_p h^{p/2}(1+v)^p$ for $h\le1$ sufficiently small. For the exact process this follows by integrating the drift and applying BDG and Jensen to the diffusion terms. For the numerical variance use the centered quadratic polynomial in a Gaussian with coefficients $O(\sqrt{hm}),O(h)$ or the exponential mixture of scale $O(h)$, plus $m-v$. For log spot use the bounded endpoint multiplier, a centered log-MGF drift $O(h(1+v))$, and orthogonal Gaussian with variance proportional to $h(v+V')$. Numerical node moments of all fixed degrees are uniformly bounded as well. Taylor-expand $(1+x^2+v^2)^l$ to first order with second-order remainder bounded by $C_l|\Delta|^2(1+|x|+v+|\Delta|)^{2l-2}$. The conditional mean increment is $O(h(1+v))$, so a one-step factor $1+C_l h$ suffices for every integer $l\ge1$.

Taylor expansion of the continuation along each state increment through degree six leaves $O(h^{7/2})$ times a fixed polynomial in the state uniformly in continuation time, by the derivative and increment bounds. The moment comparison proves a polynomial envelope and the required interior limit of the normalized local defect. The argument in C applies using higher moments for uniform integrability. This completes the smooth-test argument without a uniform pointwise cubic expansion at zero.

## E. Source comparison and falsification log

The commutator calculation is an alternative algebraic route. The baseline text and earlier review messages were available in the shared context. This is not a blinded independent replication.

| Check | Finding and scope |
|---|---|
| [Baseline weak proof](../advanced/weak.md) | No essential error found for its fixed modes. Its log expansion and the product approach agree through degree two. Its stated upper bound alone did not identify the leading coefficient. |
| [Production variance transition](../../src/riskmanage/heston.py) | The rationalized scale equals $a$. The high-branch normal survival probability is uniform, giving exactly the stated mixture in ideal arithmetic. Equality at the threshold selects the quadratic law. Finite digits and threshold rounding remain separate. |
| Production log multiplier | The exponent is $c+hJ(1)/2$. Centering around $m$ cancels in the drift difference. In a centered-increment notation the term $hv[J(q)-qJ(1)]$ is required and is present in the audited baseline. Testing $q=1$ alone cannot detect omission of this term because it vanishes there. A mixed or nonunit frequency is required. |
| Normalization | Evaluating the normalized log at $(1,0)$ must give $bh$ for every row. Evaluating at $(0,t)$ removes every stock correction. These isolate different failure modes. |
| Complex branches and prices | The short-time analytic exponent proof supplies no blanket validation of the numerical complex log for arbitrary input contours. Production pricing uses a shifted contour and clips to bounds after a tolerance check. The expansion concerns the ideal kernel before discretization of the inversion. |
| Strong and weak interpretation | Matching marginal transforms does not choose a coupling. The distinct same-driver analysis belongs to the [strong audit](QEM_STRONG_ALGEBRAIC_CONVERGENCE.md). |
| Review scope | Neither this analysis nor finite arithmetic tests establish priority, external review or financial model validity. The unrestricted generalization to arbitrary nonsmooth functions remains unsupported. |

An [exact rational regression](../../tests/test_qem_commutators.py) compares the cubic product against the reduced commutator symbol and checks the endpoint cancellation directly. It tests the algebra at selected inputs, with no claim of proving the analytic remainder or propagation.
