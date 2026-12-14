# Frozen protocol III · coupled approximations

Pilot 941001 used six batches of 128 paths per case. FTE-2048 terminal V RMS slope
half-widths were at most .072 across the six cases (bootstrap, preliminary). For a
planning target .03, choose eight times the paths (.072/√8=.0255 assuming regular
variance scaling). Confirmation seed 817103, fixed 24 independent batches of 256
paths per case. Two executions including replay, budget about two minutes each.
Stream [seed,0,batch] for exact GBM validation, [seed,1,case,batch] for Heston,
[seed,2] for bootstrap, PCG64. Case indices follow short, safe, positive, boundary,
breach, stress in heston_study.contract. No optional stopping or outlier removal.
Abort on nonfinite states or GBM Euler/Milstein slopes outside .5±.12 and 1±.12.

On a common Brownian filtration define independent W,B and use actual standardized
increments as QE innovations. Above zero on compact sets QE has stochastic term
ξ√v ΔW plus centered O(h) in L2 and drift κ(θ−v)h+O(h²). In log spot the centered
shift contributes ρ√v ΔW while the orthogonal term supplies √((1−ρ²)v) ΔB.
Hence this tests a consistent interior coupling. Uniform control at zero is absent.
Compare 8 through 256 steps by doubling to FTE at 512,1024,2048 and backward Euler
on √V when 4κθ>ξ². Positive projection only for FTE reporting and coefficients.
Primary descriptive endpoint is terminal V RMS versus 2048, also log spot,
spot, integrated variance, common-node maxima and near-zero conditional V error
(minimum reference variance over positive reference nodes below .005).
Record raw independent batch moments. Estimate descriptive slopes by equal-weight
OLS log norm versus log step length across six and last four levels. Resample
whole batches jointly, 999 bootstrap draws, pointwise 95% percentile intervals.
No joint significance claims. Suppress conditional rows with any empty bootstrap
denominator. Flag a slope unstable for a last-four change >.10, reference family
or finest-refinement change >.10, or last reference increment >25% of terminal
256-step discrepancy. Even stable results remain proxy slopes without a bound
on the unresolved reference tail. No fitted rate for the exact SDE.
