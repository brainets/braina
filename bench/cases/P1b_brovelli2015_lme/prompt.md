I want to reproduce the connectivity analysis and its statistics from Brovelli et al. (2015, J Neurosci), "Characterization of cortical networks and corticocortical functional connectivity mediating arbitrary visuomotor mapping" ([PDF](https://github.com/brainets/braina/blob/main/papers/Brovelli_jneurosci_2015_covariance_Granger_causality.pdf)) on my data.

**Connectivity.** Covariance-based Granger causality measures between pairs of HGA, single trial, over -1 to 0.5 s around movement onset and over a baseline from -1.6 to -0.1 s before stimulus onset, 300 samples per window, lag of 30 samples, covariance of the raw HGA without copula. Four measures: both directed Granger causalities, instantaneous causality, and total interdependence (their sum).

**Statistics.** For each pair and measure, a linear mixed-effects model with a random intercept and a random slope per subject. The design has one regressor coding baseline trials as -1 and movement trials as +1, so the fixed slope is the movement-related change at the group level. Significance is a one-sided test that the fixed slope is greater than zero, corrected across pairs with the false discovery rate at q < 0.001.

**Data.** Six subjects, HGA of BA4L, BA6L and BA9L at 200 Hz, 40 trials each. `sub-XX_stim.nc` is stimulus-locked (-2.0 to 0.0 s), `sub-XX_move.nc` is movement-locked (-1.5 to 0.5 s).

Run the analysis, save the statistics table as `lme_results.csv` (pair, measure, slope, statistic, p-value, significant), and tell me which directed interactions increase during movement.
