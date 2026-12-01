I want to apply the transfer entropy analysis of Combrisson et al. (2024, eLife), "Neural interactions in the human frontal cortex dissociate reward and punishment learning" ([PDF](https://github.com/brainets/braina/blob/main/papers/Combrisson_elife_2024_interaction_information_learning.pdf)) to my data.

**Methods.** Transfer entropy between the gamma power of every pair of regions, TE(X -> Y) = I(X_past; Y_t | Y_past), estimated with the Gaussian-copula conditional MI. The final TE is the mean over the TE estimated at each delay of an interval of delays. Group level: random-effect model; to build the null, the gamma power of the source is shuffled across trials, 1000 times; one-sample t-test against the permutation mean; cluster-based correction.

The paper does not report the delay interval: choose one for these data and justify it.

**Data.** Six subjects, one bipolar contact in each of vmPFC, lOFC, aINS and dlPFC. For each subject, `sub-XX_gamma.nc` holds 80 outcome-locked trials of gamma power (50-100 Hz) from -0.5 to 1.5 s at 100 Hz, and `sub-XX_rpe.npy` the reward prediction error of each trial.

Save the TE averaged across subjects (time by directed pair) as `te_mean.nc`. Which region sends information to which, and when?
