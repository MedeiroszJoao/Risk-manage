# Joint budget selection protocol

Use PR 10 as pilot. For each half-year contract and raw bridge or controlled MC,
choose the lowest pilot worker time among recorded (g,N) cells with g in 8,32,128.
For target RMSE ε in .01 and .002 reserve the pilot simultaneous absolute bound B
plus 1e-7 and exclude B ≥ ε. Request R=max(8,ceil(s²/(ε²−B²))) repeats.
Use seed 817104 and the previous benchmark's key structure for 64 new estimates
per selected cell, including independent coefficient pilots. Raw BB excludes pilot
time. Project the continuous RMSE of R repeats from new mean error and variance.
Report 4,000 percentile bootstrap draws, resampling whole estimates. Pointwise,
exploratory only. No family-wide precision claim, no reselection. Pilot SD/8 is
the anticipated SE of mean error, as high as .009. This cannot certify .002.
Budget approximately 20 worker seconds. Stop at the fixed sample, abort on error.
Replay repeats the same seeds. It cannot increase statistical power.
