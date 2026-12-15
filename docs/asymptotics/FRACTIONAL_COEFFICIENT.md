# The fractional weak-error coefficient through expected occupation measures

**Status: INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW.** This research note strengthens the dimension-one proposition in [REVIEW.md](REVIEW.md), without changing the production simulator. The proof below is an internal mathematical derivation; neither priority nor external validation is claimed.

## 1. Statement and normalization

Fix kappa, xi, T, lambda > 0, v0 >= 0, theta=xi^2/(4 kappa), h=T/n, and use ideal QE with threshold 1.5, equality assigned to the quadratic branch. Let U be the QE variance chain and V the exact CIR. Write sigma=xi/2, d=exp(-kappa h), c=c_h=sigma^2(1-d)/kappa and R_j=sqrt(U_j/c). Define the kernel K on [0,infinity) as follows. At r<1 let y=1+r^2, psi=4/y-2/y^2 and w=2/(1+psi); then

$$K(r,ds)=(1-w)\delta_0(ds)+(2w^2s/y)e^{-ws^2/y}ds.$$

At r>=1 the density is phi(s-r)+phi(s+r), where phi is the standard normal density. The finite-step kernel is exactly K_h(r,ds)=K(sqrt(d) r,ds). Put

$$D(r)=K\mathrm{id}(r)-r,\qquad G(r)=\mathbf 1_{\{r<1\}}[8-(1+r^2)^3/2-6/(1+r^2)].$$

Here D is strictly positive: on the inner region it is sqrt(pi*w*y/4)-r, bounded away from zero because pi*y/6>y-1 for 1<=y<=2; outside it is 2[phi(r)-r Phi(-r)]. G is positive and bounded away from zero on the inner region and zero outside.

**Proposition.** K is Harris recurrent and has a unique invariant Radon measure pi up to scale, of infinite total mass. Both pi(G) and pi(D) are finite and strictly positive. For f(v)=exp(-lambda v),

$$\lim_{h\downarrow0} h^{-5/2} (Q_h^n-P_T)f(v_0)
= \frac{\sigma^5}{6}\frac{\pi(G)}{\pi(D)}
\int_0^T A_{T-t}B_{T-t}^3\,d\ell(t)>0,$$

where
$$
c_t=\sigma^2(1-e^{-\kappa t})/\kappa,\quad
A_s=(1+2c_s\lambda)^{-1/2},\quad
B_s=\lambda e^{-\kappa s}/(1+2c_s\lambda),
$$
$$
\ell(t)=E\sqrt{V_t}-\sqrt{v_0}+\frac{\kappa}{2}\int_0^t E\sqrt{V_s}\,ds,\qquad
\ell'(t)=\frac{\sigma^2}{\sqrt{2\pi c_t}}\exp[-e^{-\kappa t}v_0/(2c_t)]\quad(t>0).
$$
The function ell is the expected regulator of the reflected OU root (not an unspecified convention for local time). The ratio is independent of kappa, xi, T, lambda, v0, for this specific threshold and convention. The theorem concerns variance Laplace tests, not the joint log-stock price.

## 2. Recurrence and uniqueness

For r>=1 the chain agrees, up to entrance into [0,1), with the absolute value of a centered Gaussian random walk: symmetry of the increments gives this equality of transition laws. A real centered Gaussian random walk is recurrent in every open interval (the classical one-dimensional finite-variance recurrence theorem). Thus entrance occurs almost surely from any state outside the layer. Each time the chain visits the layer its next state is zero with probability at least 1/5. Using the strong Markov property on consecutive opportunities, zero is reached almost surely from any state, and revisited infinitely often. From zero the continuous component has a strictly positive density on the positive half-line. Repeated visits to zero imply Harris recurrence relative to delta_0 + Lebesgue measure: any set of positive reference measure is hit almost surely from every starting state. The Harris invariant-measure theorem gives uniqueness up to positive scale among nonzero sigma-finite invariant measures. Local finiteness and a nonzero invariant measure also follow constructively from the compactness argument below. Normalize, if desired, by pi({0})=1.

There cannot be an invariant probability: E_r|R'-r| is bounded uniformly (outside use the reverse triangle inequality and E|Z|; inside use bounded first moments). For a hypothetical invariant probability pi_0, integrate K min(r,M)-min(r,M) against pi_0. It is zero, and dominated convergence as M tends to infinity yields pi_0(D)=0, contradicting D>0. Thus the chain is null recurrent.

Classical inputs, not novel claims: centered random walk recurrence (Chung--Fuchs; see e.g. Kallenberg, *Foundations of Modern Probability*, recurrence chapter); invariant measure uniqueness for Harris recurrent chains (Athreya and Ney, *A new approach to the limit theory of recurrent Markov chains*, Trans. AMS 245 (1978), https://repository.ias.ac.in/1112/ ; also https://doi.org/10.1214/10-AOP594). No pathwise discrete-local-time theorem is needed here.

## 3. Expected occupation: local tightness and tail control

For t in [0,T] define the locally finite measure
$$\mu_h^t=\sqrt c\sum_{j<\lfloor t/h\rfloor}\mathcal L(R_j).$$
We prove vague convergence for each fixed t; no exchange of a microscopic and a macroscopic limit is presumed.

First, telescoping the exact root increment gives, for N=floor(t/h),
$$
\int D(\sqrt d\,r)\mu_h^t(dr)=E\sqrt{U_N}-\sqrt{v_0}
+(1-\sqrt d)\sum_{j<N}E\sqrt{U_j}.
$$
The first moment of U_j matches CIR exactly, so the right side is bounded above uniformly even for t<=T+2. D is bounded below by a positive constant on [0,1); hence the number of visits to A_h=[0,1/sqrt(d)) multiplied by sqrt(c) is bounded, uniformly over these horizons.

We need more than bounded mass in A_h. For M>=1 set m=ceil(M^2). If mh<=1, couple the chain until it enters A_h with the exact folded Gaussian AR(1) chain. From any r<=M the latter has after m steps the law
$$|d^{m/2}r+\sqrt{(1-d^m)/(1-d)}Z|.$$
The variance of its unfolded normal is between exp(-kappa)*m and m; the absolute mean before folding is at most M. Its probability of landing in [0,1) is at least a fixed constant divided by (1+M), by bounding the Gaussian density on [-1,1]. Landing there implies entrance by time m, and the two chains agree until entrance. Consequently for every initial r<=M,
$$\Pr_r(\exists i\le m:R_i\in A_h)\ge C/(1+M).$$
Apply this conditional on R_j, use the union bound for visits in j,...,j+m, then sum over j<N. Each visit is counted at most m+1 times, within time T+1. This gives mu_h^t([0,M]) <= C (1+M)^3. If mh>1, the trivial bound sqrt(c) N<=C h^{-1/2} <=C(1+M) suffices (take h<=1/2). Thus
$$\sup_{h\ \mathrm{small},\,t\le T}\mu_h^t([0,M])\le C(1+M)^3.$$
This polynomial growth bound implies local vague subsequential compactness and uniform tail integrability for Gaussian-decaying functions. It addresses the contribution of large microscopic states to transitions into a compact region.

The discontinuity at r=1 cannot simply be ignored. On s in [1/2,3/2] the continuous destination density of K_h is uniformly bounded for r in bounded sets and by C exp(-a r^2) for sufficiently large r, uniformly for small h. The atom is at zero only. Thus for 0<epsilon<1/2,
$$\mu_h^t([1-\epsilon,1+\epsilon])\le\sqrt c+C\epsilon.$$
Indeed shift the sum one step back, bounding the initial term by sqrt(c), and integrate the density bound using the polynomial growth estimate. Every vague limit has no atom at 1. The same argument on compact intervals away from zero handles any other positive fixed point if needed.

## 4. Invariance and its normalization

Let mu be a subsequential vague limit for t>0. For any continuous compactly supported F,
$$
\int(K_h F-F)d\mu_h^t=\sqrt c (E F(R_N)-F(R_0))\longrightarrow0.
$$
On compact sets away from 1, K_h F converges uniformly to K F: on each branch the transition formula is continuous in its input and K_h=K composed with scaling. The small strip around 1 has arbitrarily small limiting mass by the preceding estimate, and outside a sufficiently large compact set K_h F decays as C exp(-a r^2) because its destination support is bounded. The polynomial growth estimate controls that tail uniformly. Therefore mu K=mu, first on continuous compactly supported tests and hence as locally finite Borel measures. No Feller continuity across the switching surface is assumed.

For the normalization, the same strip and tail arguments apply to D(sqrt(d)r) and G(sqrt(d)r), since they are bounded on compact sets and D has Gaussian decay outside the layer while G has bounded support. The uniform first-moment bound gives uniform integrability of square roots. The Laplace defect bound in REVIEW.md (or just the local O(h^3) bound there summed over at most T/h steps) gives convergence of the QE marginal laws for each positive time, also along grid times tending to that time: Laplace transforms converge at each fixed positive exponent. Thus E sqrt(U_floor(t/h)) converges to E sqrt(V_t). Dominated convergence for the grid integrals and (1-sqrt(d))/h -> kappa/2 yield
$$\int D\,d\mu=\ell(t).$$
The folded OU law gives ell'(t) as in Section 1: apply Tanaka's formula to the ordinary OU started at sqrt(v0) with diffusion sigma, whose absolute value has the CIR root marginal; the expected symmetric local time is sigma^2 times the integrated Gaussian density at zero. Equivalently differentiate its folded normal mean. This derivative is strictly positive and integrable near zero (at worst C t^{-1/2}), so ell(t)>0. This also shows mu is nonzero. Harris uniqueness now forces
$$\mu_h^t \xrightarrow{\mathrm{vague}} \frac{\ell(t)}{\pi(D)}\pi,\qquad
\sqrt c\sum_{j<\lfloor t/h\rfloor}E G(\sqrt d\,R_j)
\longrightarrow \frac{\pi(G)}{\pi(D)}\ell(t).$$
Finiteness of pi(D) and pi(G) follows from the growth and strip estimates and the normalization. Positivity follows from irreducibility and the positive inner profiles. No explicit return-time asymptotic, pathwise local time convergence, or uniform ergodic rate is used. In particular the conclusion is about expected occupation measures, not random occupation measures.

## 5. Global coefficient

Use the exact local cumulant identity and uniform fourth-moment Taylor remainder from REVIEW.md. With s=T-(j+1)h, the defect against the exact continuation is zero outside A_h, and inside it is
$$
(Q_h-P_h)P_s f(v)=\frac{c^3}{6}A_s B_s^3 G(\sqrt{dv/c})+O(c^4).
$$
The remainder is uniform for s in [0,T]. Summing via telescoping, its absolute contribution is O(c^4 c^{-1/2})=O(h^{7/2}) by the occupation bound. Multiply by h^{-5/2}; the main sum becomes
$$
\frac{(c/h)^{5/2}}6\sqrt c\sum_{j<n} A_{T-(j+1)h}B_{T-(j+1)h}^3 E G(\sqrt d R_j).
$$
The positive expected reward measures on [0,T], putting sqrt(c) E G(sqrt(d)R_j) at (j+1)h, have cumulative functions converging at every time to pi(G)*ell(t)/pi(D). The latter is continuous and the total masses converge at T, so weak convergence of finite measures permits integration against the continuous time weight A_{T-t}B_{T-t}^3. Since c/h -> sigma^2, this proves the stated coefficient. It strengthens the prior Theta(h^{5/2}) bound to a limit. A fractional Richardson cancellation follows for this specific test from the existence of the expansion, with residual o(h^{5/2}), not a guaranteed cubic residual.

## 6. Independent numerical diagnostic

The accompanying script integrates destination cell probabilities analytically for both branches of K; zero is a separate atom, source cells use their midpoints, the threshold is a cell boundary, and overflow is assigned to the last cell. It solves the finite invariant equations with pi({0})=1. Integrating the explicit macro regulator against the continuation weight then predicts the coefficient. It does NOT fit the earlier bias values. The domain and cell refinement are sensitivity diagnostics, not a certified truncation/discretization bound.

For kappa=1.5, xi=.5, v0=.04, T=.5, lambda=10 (theta=1/24, dimension 1), the radius 16 results are:

| Cells per unit | pi(G)/pi(D) | Predicted coefficient |
|---:|---:|---:|
|16|3.57104685330|.00670521038287|
|32|3.56911346665|.00670158014087|
|64|3.56862920071|.00670067085429|
|128|3.56850807679|.00670044342480|
|256|3.56847779222|.00670038656068|

At radius 10 and 256 cells per unit the prediction is .00670038656072. Compare the independently generated prior [cancellation data](../../reports/asymptotics/cancellation.csv): .00669666007161 at 512 steps and panel degree 16. Their relative difference is about .056%. This is a comparison of distinct numerical constructions, not a proof of accuracy for the finite invariant solve. Data for all thirteen grid/radius pairs are archived in [fractional_coefficient.csv](../../reports/asymptotics/fractional_coefficient.csv). Local evaluation used NumPy 2.3.5, SciPy 1.17.0, single-threaded BLAS; two targeted smoke tests passed. Run the script with OPENBLAS_NUM_THREADS=1. The script is independent of the existing sparse time propagation.

## 7. Remaining gates

Review the Harris recurrence, polynomial compact-mass bound, discontinuity estimate, normalization, and Stieltjes passage independently. A certified numerical enclosure for the invariant ratio is still open. No rate for convergence of the normalized coefficient is asserted. General dimensions, a full h^(2+nu) expansion, joint log-Heston boundary terms, and the critical logarithmic case remain open. The general expansion cannot be deduced from this dimension-one proof: the inner and outer kernels and the sign of the root drift change. Priority research specifically for the invariant occupation argument is incomplete. Do not label this externally verified or established as original.
