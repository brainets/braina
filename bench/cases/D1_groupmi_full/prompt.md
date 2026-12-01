I recorded LFPs from four regions (PL, IL, NAc, BLA) in 10 rats, one file per rat: `rat-01.nc` to `rat-10.nc`. Each file has 8 trials, 4 per condition. The condition of each trial (`PP` or `UP`) is stored in the `condition` coordinate. Data are sampled at 1 kHz.

Please run this pipeline and write it as a reusable script, `pipeline.py`:

1. Single-trial dynamic functional connectivity between every pair of regions, on sliding windows of 150 samples moving by 1 sample.
2. For each rat, pair and window, the mutual information between single-trial DFC and the condition (PP = 0, UP = 1), estimated with the Gaussian-copula MI for a continuous and a discrete variable.
3. A null distribution built from the exact permutation set: every distinct relabelling of the 8 trials into 4 PP and 4 UP.
4. Group-level statistics across rats with Frites' `WfStats`, random-effect inference and cluster-based correction for multiple comparisons, testing for MI above chance.

Save the mean MI across rats as `mi_mean.nc` and the corrected p-values as `pvalues.nc` (both time by pair), and tell me which pairs differ between conditions and when.
