# Scrambled Sobol and bridge audit

SciPy generates a base-two Sobol net with a left linear matrix scramble and a digital
shift (LMS+shift). It is distinct from fully nested Owen scrambling. Draw exactly
$2^p$ points from a fresh engine using `random_base2`, with no burn-in, thinning or
post-optimization. In the direct study dimensions are $2g$ for $g$ steps.
Columns 1 through $g$ drive variance, then $g$ residual stock columns. Chronological
means chronological **within each block**. Conditional studies use only $g$ variance
columns, including the highest grid before coupling.

## Finite nets and reproducibility

`_sobol_normals` adds half of a 52-bit digital cell before applying the Gaussian quantile.
The endpoints $2^{-53}$ and $1-2^{-53}$ are finite, symmetric and exactly representable.
Every point has discrete uniform cell marginals over ideal random shifts. The midpoint
rule introduces finite-precision integration error, particularly for unbounded payoffs.
We do not assume unbiasedness for a continuum integral at fixed digit depth. Legacy
30-bit defaults, clipping and arithmetic offsets are superseded. Public argument names
are unchanged. Exact seeded values can change. Reproduce old paths on the old commit.

Public pricing reserves child zero for the pilot and each other SeedSequence child for
a scramble. The diagnostic t interval holds that pilot fixed. The separate runner
instead redraws the pilot in every independent replication, thus including its sampling
variation. Both use $e^{-rT}S_T$ with target $S_0e^{-qT}$. In the conditional experiment
the corresponding conditional expectation replaces the terminal stock. Path or pair
covariance in the pilot supplies a feasible coefficient. For RQMC the optimal covariance
ratio would use whole-net means across independent pilot scrambles. A control can hurt.
`pilot_interaction_rms` measures the RMS change from replacing each coefficient by the
across-replication mean coefficient. It is a diagnostic, not an additive variance component.

## Exact Gaussian argument

On an equal grid initialize $W_0=0,W_g=\sqrt T Z_1$. For a span $[l,r]$ with interior,
choose $m=\lfloor(l+r)/2\rfloor$ and draw

$$
W_m=\frac{r-m}{r-l}W_l+\frac{m-l}{r-l}W_r+
\sqrt{\frac{(m-l)(r-m)}{r-l}\frac Tg}\,Z_j .
$$

The Gaussian conditional law follows from $\operatorname{Cov}(W_s,W_t)=\min(s,t)$.
Disjoint subbridges are conditionally independent. Recursing breadth-first consumes one
coordinate per newly filled point, including on odd grids. The linear transform to
increments divided by $\sqrt{T/g}$ has Gram matrix $I_g$ and terminal sum $\sqrt g Z_1$.
For independent normal inputs its two-block extension is orthogonal and the blocks are
independent. This distributional argument applies to individual ideal Gaussian vectors.
Different points of the same net remain dependent. `test_exact_bridge_matrix` checks the
linear map on a basis for seven grids. `test_qmc.py` adds empirical moments, parity and replay.

## Inference

Let $Y_r$ denote one complete replicate. Report $s^2=\sum(Y_r-\bar Y)^2/(R-1)$,
$\mathrm{SE}=s/\sqrt R$ and pointwise $\bar Y\pm t_{R-1,.975}\mathrm{SE}$.
This studentization is approximate. It needs independent replicates and finite variance
and has no universal finite-sample guarantee under skew. No IID pointwise error enters
the RQMC intervals. Bridge performance is an empirical question about the integrand.
Increasing nominal dimension tests sensitivity without identifying ANOVA effective dimension.
