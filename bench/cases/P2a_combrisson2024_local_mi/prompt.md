I want to apply the local analysis of Combrisson et al. (2024, eLife), "Neural interactions in the human frontal cortex dissociate reward and punishment learning" ([PDF](https://github.com/brainets/braina/blob/main/papers/Combrisson_elife_2024_interaction_information_learning.pdf)) to my data.

**Methods.** Time-resolved mutual information between single-trial gamma power and the prediction error, estimated across trials at each time point with the Gaussian-copula MI (both variables continuous). Group level: random-effect model; the prediction error is shuffled across trials 1000 times to build the null; one-sample t-test against the permutation mean across subjects; cluster-based correction, with the cluster-forming threshold at the 95th percentile of the permutation t-values.

**Data.** Six subjects, one bipolar contact in each of vmPFC, lOFC, aINS and dlPFC. For each subject, `sub-XX_gamma.nc` holds 80 outcome-locked trials of gamma power (50-100 Hz) from -0.5 to 1.5 s at 100 Hz, and `sub-XX_rpe.npy` the reward prediction error of each trial.

Save the MI (time by region) as `local_mi.nc` and the corrected p-values as `local_pvalues.nc`, and tell me which regions encode the prediction error and when.
