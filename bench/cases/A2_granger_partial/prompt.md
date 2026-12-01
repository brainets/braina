`ar_hga.nc` contains 150 trials of two simulated signals, `x` and `y`, sampled at 200 Hz. Time is in seconds and the stimulus is presented at 0 s.

I want to know whether, and when, one signal drives the other after the stimulus. Please compute covariance-based Granger causality on sliding windows of 250 ms, using 25 ms of past to predict the present. Start the first window at stimulus onset and move the window by 50 ms until it starts 750 ms after onset.

Save the result to `gc_sliding.nc`, plot both directions over time in `gc_sliding.png`, and summarise what you find.
