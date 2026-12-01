I want to apply the network analysis of Combrisson et al. (2024, eLife), "Neural interactions in the human frontal cortex dissociate reward and punishment learning" ([PDF](https://github.com/brainets/braina/blob/main/papers/Combrisson_elife_2024_interaction_information_learning.pdf)) to my data.

**Methods.** For every pair of regions, the interaction information between the gamma power of the two regions and the prediction error, II(g1, g2; PE) = I(g1, g2; PE) - I(g1; PE) - I(g2; PE), estimated across trials at each time point with the Gaussian-copula MI. Group level: random-effect model; the prediction error is shuffled across trials 1000 times to build the null; one-sample t-test against the permutation mean; cluster-based correction with the threshold at the 95th percentile of the permutation t-values.

**Data.** Six subjects, one bipolar contact in each of vmPFC, lOFC, aINS and dlPFC. For each subject, `sub-XX_gamma.nc` holds 80 outcome-locked trials of gamma power (50-100 Hz) from -0.5 to 1.5 s at 100 Hz, and `sub-XX_rpe.npy` the reward prediction error of each trial.

Save the II averaged across subjects (time by pair) as `ii_mean.nc` and the corrected p-values as `ii_pvalues.nc`. Which pairs carry redundant or synergistic information about the prediction error, and when?
