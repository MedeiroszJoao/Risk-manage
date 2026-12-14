# II • Frozen deterministic protocol

T=.5, K=90,100,110, safe and breach as in contract(). Explore g=8,32,256
on four panels (pilot.csv). The small domain lost up to 9e-9 of probability.
An unused square root on exponential rows emitted a warning in the pilot.
Guard its dummy argument. Hold out the larger domain, finer inversion and
remaining grids. Confirm at g=4,8,...,2048 for moments, Laplace(10) and
log-return CF(3), through 64 for call and cash digital biases (cost scales
approximately as g^1.5 per frequency). Budget estimate under 120 CPU seconds.
Use GL degree, sqrt variance cap, Fourier nodes, cutoff in this order
(8,1,96,320), (11,1,128,320), (11,1.3,128,320), (14,1.3,160,320),
(14,1.6,240,480). No random draws. For each bias use last result and
sensitivity e=max(5e-13,2×max successive absolute changes among last three).
Reject order if any final four biases change sign, fail |bias|>10e or
fail to decay, if adjacent log2 orders differ by >0.20 in range, or if
either mass or forward residual on largest panel exceeds 1e-9. Report
endpoint exponent and propagate ±e through absolute ratios. This is a
deterministic sensitivity analysis with no frequentist coverage.
Use prior independent fixed-grid scrambled results as a check at g=8.
No adaptive deletion or extrapolation into unresolved ranges. Compare
second-order Richardson on last pair only for smooth functions passing
the gate with local slopes within .1 of two. No proof by slope fitting.
Reproduce pilot from rm with PYTHONPATH=scripts python -c 'from advanced_weak import study; from pathlib import Path; study(Path("/tmp/pilot.csv"),True)'.
