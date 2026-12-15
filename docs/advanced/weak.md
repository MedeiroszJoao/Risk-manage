# II. Weak asymptotic error analysis of the quadratic-exponential martingale scheme for Heston dynamics

## Abstract

A uniform local transform expansion yields an order-two upper bound for each fixed bounded joint Fourier–Laplace test under ideal QE-M. The estimate includes the accessible variance boundary. An independent sparse transition operator resolves small signed biases without simulation error. Measured ATM call exponents over 8–64 steps were 1.907 and 1.951. The transform argument does not prove these nonsmooth payoff rates.

## Model and question

Write X for log spot, V for variance, b for carry, k for positive mean reversion, θ for positive long-run variance, ξ>0 for volatility of variance and |ρ|<1. Under the pricing measure, with independent Brownian drivers W,B, V has drift k(θ−V) and noise ξ√V dW. X has drift b−V/2 and noise √V(ρ dW+√(1−ρ²)dB). The generator follows from the covariance matrix:

    Lf = (b−v/2) f_x + k(θ−v) f_v + v(f_xx + 2ρξ f_xv + ξ² f_vv)/2.

P_s f is the exact conditional expectation at horizon s, solving the backward equation ∂_s u=Lu where regular. Discounted pricing adds −ru for constant r. Q_h denotes one ideal Andersen transition with equal trapezoid weights and threshold 1.5. We compare Q_h^g with P_T at h=T/g.

## Restricted upper bound · INTERNAL_PROOF_PENDING_INDEPENDENT_REVIEW within the stated model

For constant parameters as above, fixed finite T, v₀≥0, q purely imaginary and Re t≤0, set f(x,v)=exp(qx+tv). Then for all sufficiently small h, the absolute expectation error at (x₀,v₀) is at most C(1+v₀)h². The constant may depend on both frequencies. We use exact arithmetic and independent continuous innovations. We assume the usual nonnegative CIR solution. This derivation claims no priority.

### Transition and conditional cumulants

Let c=ρ/ξ, J(q)=(kc−1/2)q+(1−ρ²)q²/2, A=c+hJ(1)/2 and y=t+qc. Put G(z)=log E[exp(z(V'−v))|v] in the QE law, taking the analytic branch at zero. The log increment equals bh+A V'−log E exp(A V')−H/2+√H Z, H=(1−ρ²)h(v+V')/2, Z independent standard normal. Gaussian integration gives the conditional joint log transform of (ΔX,ΔV):

    K_Q = qbh + G(y+hJ(q)/2) + h v [J(q)−qJ(1)] − qG(A).

In particular K_Q(1,0)=bh. This identity also generates mixed cumulants.

Put d=exp(−kh), m=dv+θ(1−d), s²=ξ²(1−d)(dv+θ(1−d)/2)/k. Then m is comparable to v+h, s²=O(hm) and ψ=s²/m²=ξ²[1−(dv/m)²]/(2kθ), uniformly in v≥0 for small h. In the quadratic regime ψ≤1.5 the next state is (√(m−a)+√a Z_v)² where a=m(1−√(1−ψ/2)). The log MGF of V' is

    −log(1−2az)/2 + (m−a)z/(1−2az).

Its cumulants of orders one through four are m, 4am−2a², 24ma²−16a³ and 192ma³−144a⁴. The second is s². By Taylor expansion on 0≤ψ≤1.5,

    a=s²/(4m)+O(h²/m)=ξ² h/4+O(h²+h²/m),   a=O(h).

Thus the third is 3ξ⁴vh²/2+O((1+v)h³). Indeed m|a²−ξ⁴h²/16|=O((1+v)h³) and m−v=O((1+v)h). The log-series remainder after the cubic term is O((1+v)h³) uniformly on any fixed bounded complex disk by the geometric series.

In the exponential regime ψ>1.5 forces v=O(h). With weight w=2/(1+ψ) and rate λ=w/m, the law has mass 1−w at zero and positive raw moments j! w/λ^j for j≥1. Here w stays bounded below and 1/λ=O(h). The analytic logarithm of 1+wz/(λ−z) has terms from degree three onward totaling O(h³). Both branches match m,s² exactly. The same third-cumulant estimate holds since vh²=O(h³). Both MGFs exist on every fixed disk for sufficiently small h. No continuity of higher moments at the moving switch is needed.

Define F(z)=−kz+ξ²z²/2 and D_v(z)=kθz+vF(z), with prime denoting differentiation in z. The preceding expansions give

    G(z)=h D_v(z)+h² D_v'(z)F(z)/2+O((1+v)h³).

For verification, m−v=k(θ−v)h−k²(θ−v)h²/2 and s²=ξ²[vh+k(θ−3v)h²/2] up to O((1+v)h³). Using F(c)+J(1)=0 and D_v(c)=kθc−vJ(1), substitution gives

    K_Q = h[qb+D_v(y)+vJ(q)−qkθc]
          + h² D_v'(y)[F(y)+J(q)]/2 + O((1+v)h³).

This expansion is analytic and uniform on bounded complex (q,t) disks as h decreases. Cauchy estimates therefore justify differentiation near zero. The leading mean vector is h(b−v/2,k(θ−v)) and leading covariance hv times [[1,ρξ],[ρξ,ξ²]]. For fixed v the third cumulants are the cubic derivatives of the second term, e.g. cum(ΔX,ΔV,ΔV)=3h²ξ⁴vc/2+O(h³). Fourth cumulants are O(h³), so fourth central moments through h² are the three sums of pairwise covariance products.

### Exact comparison and propagation

Substitution into the generator gives the exact affine solution exp(qx+C(s)+D(s)v) with D(0)=t, C(0)=0,

    D'=F(D+qc)+J(q),    C'=qb+kθD.

At D=i z and q=i u the real drift is −[(ξ z+ρ u)²+(1−ρ²)u²]/2. Hence Re D stays nonpositive by local Lipschitz continuity and Gronwall on its positive part. The derivative of |D|² has cubic term ξ² Re(D)|D|²≤0 and remaining terms bounded above by a constant times 1+|D|², so D stays bounded on [0,T]. Re C≤0. The backward Itô local martingale is bounded, verifying the representation without assuming a boundary PDE theorem. Taylor expansion of C(h)+(D(h)−t)v gives the same coefficients through h², uniformly for t along that trajectory.

Both full exponents including starting state have nonpositive real parts by contractivity of the expectation on the bounded test. Integrating the derivative of the exponential along the connecting segment bounds the transform difference by the exponent difference. The local defect on P_s f is thus at most C(1+v)h³ uniformly for s≤T. Telescope

    Q_h^g−P_T = sum_{j=0}^{g−1} Q_h^j (Q_h−P_h) P_{T−(j+1)h}.

Under Q, E V_j=θ+(v₀−θ)exp(−kjh). Summation proves the bound, also for fixed finite linear combinations. It supplies neither a nonzero leading coefficient nor a summable frequency envelope. The argument cannot be integrated directly on the shifted call contour. A Talay–Tubaro expansion remains open.

## Deterministic calculation · NUMERICALLY_VERIFIED

The independent operator in scripts/advanced_weak.py discretizes the transition density of Y=√V'. On quadratic rows it is the folded normal with location √(m−a) and variance parameter a. Exponential rows use 2yλw exp(−λy²) plus a separate atom at zero. Composite Gauss–Legendre panels in y have width 3ξ√((1−d)/k)/2 with an extra split at the analytically solved switching point. The atom and starting state are additional nodes. This Nyström rule avoids interpolation of continuation values. Gaussian rows retain ten standard deviations around the positive mean, exponential rows end at λy²=49, both subject to the domain cap. Rows are never normalized, preserving mass leakage as a diagnostic.

For stock frequency u take q=iu, B=h(1−ρ²)(q²−q)/4. Weight the variance matrix on the left by exp(q[bh−log E exp(A V')]+Bv) and on the right by exp((qA+B)V'). Repeated multiplication integrates the orthogonal innovation analytically. For calls, subtract the exact log-return transform before Lewis inversion at u−i/2. For a discounted unit digital, negative strike differentiation multiplies the signed call integrand by (iu−1/2)/K. At positive initial variance every discrete path has positive integrated residual variance, giving Gaussian frequency damping for fixed h. No uniform tail estimate in h is assumed. The continuous reference uses the prior affine implementation. The CIR Laplace oracle is analytic via the same Riccati equation at q=0.

## Design and results · EMPIRICALLY_CHARACTERIZED

See [frozen protocol](weak_protocol.md). Both scenarios have T=.5, S₀=100, r=.03, dividend=.01, v₀=.04. The safe tuple (k,θ,ξ,ρ)=(2,.05,.25,−.65) has Feller ratio 3.20, the breach tuple (1.5,.04,.5,−.7) has ratio .48. The pilot included 8,32,256 steps. The largest domain and final Fourier rule were withheld. No stochastic seed or sampling CI is appropriate. The following endpoint exponents use the final four levels per test. See [table](../../reports/advanced/weak/orders.csv) for all adjacent slopes and propagated numerical sensitivities.

| Test | Steps | Safe | Breach |
|---|---:|---:|---:|
| exp(−10V) | 256–2048 | 1.9981 | 1.8777 |
| cos(3ΔX) | 256–2048 | 1.9980 | 1.9985 |
| sin(3ΔX) | 256–2048 | 1.9984 | 2.0214 |
| Calls K=90,100,110 | 8–64 | 1.930, 1.907, 1.944 | 1.998, 1.951, 2.026 |
| Cash digitals K=90,100,110 | 8–64 | 2.043, 1.931, 1.904 | 1.986, 2.090, 1.842 |

All 18 final windows passed the finite-range screen. At 2048 steps the breach Laplace exponent sensitivity interval is [1.8741,1.8814]. Its local slopes 1.823, 1.886, 1.924 show drift toward two after a sign reversal between 8 and 32. A global single power is misleading. At 64 steps ATM call errors were −1.13506e−5 and −3.75563e−5, versus panel sensitivities 5.12e−12 and 3.27e−12. At eight steps the deterministic biases −0.00059839 and −0.00217075 differ from the previous independent conditional estimates by approximately 0.95 and 1.20 standard errors. Maximum final-panel mass and forward residual magnitudes were below 1.2e−13, and the first two variance moment errors below 7e−15. The confirmation took 41.35 seconds. Refinement spreads are diagnostics, not rigorous error bounds.

![Absolute errors by step count](../../reports/advanced/weak/bias.png)

Five smooth tests passed the stricter extrapolation screen. The deterministic combination (4Q₂₀₄₈−Q₁₀₂₄)/3 gave absolute residuals 1.37e−13 to 1.11e−12 versus original 7.64e−11 to 7.81e−10. Numerical floor effects dominate some residuals. Both computations have zero sampling variance and absolute error equals deterministic RMSE. The additional cost is the 1024-step solve, shared by all modes. This diagnostic does not establish acceleration asymptotically. No extrapolation was applied to calls, digitals or the breach Laplace case.

## Literature, evidence matrix and adversarial review

| Basis | Domain and restriction | Application |
|---|---|---|
| [Heston 1993](https://doi.org/10.1093/rfs/6.2.327), [Andersen working paper §4.3.2](https://www.maths.univ-evry.fr/pages_perso/crepey/Finance/andersen%20vol%20sto.pdf) | Affine transform and conditional MGF with finite exponential moments | Independent transition above, tests/test_advanced_weak.py, mass, forward and moments in weak.csv |
| [Mickel and Neuenkirch, Theorem 1.1](https://arxiv.org/pdf/2106.10926) | Symmetrized and absorbed Euler, C⁶ polynomial growth on log spot × nonnegative variance, absolute expectation error O(h) for ν>1 and o(h^α) for 0<α<ν≤1 | Boundary motivation only. Different transition, no transfer to QE |
| [Alfonsi and Lombardo, Theorem 2.1](https://arxiv.org/pdf/2407.17151) | Their specified splitting constructions, polynomial-growth smoothness through 12 derivatives for basic second order | Comparator for propagation arguments. QE has different switching law |
| [Talay and Tubaro](https://doi.org/10.1080/07362999008809220), publisher excerpt | Formal global expansion motivation | No theorem invoked. Finite slopes cannot certify its hypotheses |
| [Lewis 2001](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=282110) | Shifted pricing contour under common carry | Call and strike derivative biases, checked against the archived ATM grid benchmark |

The independent reviewer caught a missing centering contribution in the preliminary written log transform. The corrected coefficient h v[J(q)−qJ(1)] vanishes at q=1, as required. The operator directly uses the uncentered MGF and was unaffected. The pilot also exposed a domain too small for the breach case and a dummy square root outside its active branch. The pilot records retain domain errors. The square root is now guarded. Independent review of the expansion checked both regimes, Riccati invariance and telescoping. No external peer review or novelty claim is implied.

## Reproduction

Use the locked environment and common advanced runner for weak confirm and replay. Compare weak.csv excluding elapsed time. After copying bundles to reports/advanced/weak, run python docs/advanced/weak_figures.py. The [raw panel records](../../reports/advanced/weak/confirm/weak.csv) preserve coarse rules and failed precision diagnostics. The deterministic route shares continuous-reference code and scenario definitions with the first study but uses no production QE step.
