Write a short tutorial as a Markdown file, `ar_dfc.md`, with clear Python code blocks for the problems below, run the code, and convert the file into a Jupyter notebook `ar_dfc.ipynb` with jupytext. Use Frites, and look at the examples shipped with the braina plugin for inspiration if useful.

**1. Autoregressive model.** Simulate a pairwise autoregressive model with a source signal X driving a target signal Y. Use `random_state=0` everywhere.

- a. The signals must oscillate at 40 Hz.
- b. Generate 100 trials with a single stimulus. Plot single-trial data and the causal coupling over time.
- c. Generate 100 trials per stimulus with three stimuli (300 trials in total). Plot single-trial data and the causal coupling over time.
- d. Write the equations of the AR model that generated the data.

**2. Single-trial time-resolved (dynamic) functional connectivity.** Take the data simulated in 1b and estimate dynamic functional connectivity between X and Y with a window length of 0.7 s and a window step of 0.02 s.

- a. Compute the DFC for each trial and plot the average time course across trials.
- b. Repeat with several other window lengths, plot them, and interpret the differences.
