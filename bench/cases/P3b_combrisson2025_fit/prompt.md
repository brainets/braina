I want to apply the information transfer analysis of Combrisson et al. (2025, Nat Commun), "Higher-order and distributed synergistic functional interactions encode information gain in goal-directed learning" ([PDF](https://github.com/brainets/braina/blob/main/papers/Combrisson_natcomms_2025_higher_order_interactions_synergy_meg.pdf)) to my data.

**Methods.** Feature-specific information transfer (FIT, Celotto et al. 2023) about information gain between all pairs of clusters, at delays from 5 to 200 ms, averaged over delays. Group level: random-effect model; information gain shuffled across trials 1000 times; one-sample t-test against the permutation mean across subjects; cluster-based correction over time with the cluster-forming threshold at the 95th percentile of the permutation t-values.

**Data.** Six subjects, high-gamma activity (60-120 Hz) averaged within five clusters of cortical regions (`L_Vis`, `R_Vis`, `R_dlPFC`, `L_vmPFCOFC`, `R_MotPM`), 100 outcome-locked trials from -0.2 to 0.8 s at 200 Hz. For each subject, `sub-XX_hga.nc` holds the data and `sub-XX_ig.npy` the information gain of each trial (z-scored).

Save the across-subject mean FIT (time by directed pair) as `fit_mean.nc` and the corrected p-values as `fit_pvalues.nc`. Which cluster transfers information about information gain to which, and when?
