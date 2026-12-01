Ten rats, files `rat-01.nc` to `rat-10.nc`: LFPs from PL, IL, NAc and BLA, 8 trials per rat (4 PP, 4 UP, labels in the `condition` coordinate), 1 kHz.

Compute single-trial DFC on 150-sample windows moving by 1 sample, then the Gaussian-copula MI between DFC and condition for each rat, pair and window. Build the null with 1000 random permutations of the trial labels for each rat, and run Frites' WfStats with random effects and cluster correction. Which pairs differ between conditions?
