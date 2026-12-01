I want to see how coupling between two simulated brain signals evolves within a trial.

Simulate 100 trials of a pairwise autoregressive model in which a source drives a target, with both signals oscillating in the gamma band, around 40 Hz, and a single stimulus. Use `random_state=0`. Then estimate single-trial dynamic functional connectivity between the two signals on sliding windows and plot its average across trials. Choose the window length and step yourself and justify them.
