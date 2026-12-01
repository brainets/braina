I want to analyze directed connectivity in a simulated brain network.

1. Use the braina tools to simulate data from an autoregressive model with `ar_type='hga'`, `n_epochs=50`, `n_times=300` and `random_state=0`, and save it to `sim_ar_data.nc`. Save the Python code that reproduces the simulation in `sim_ar.py`.
2. Compute covariance-based Granger causality on this dataset with `dt=50`, `lag=5` and `t0=[100, 150, 200]`. Save the result to `gc_result.nc`.
3. Write and run a Python script `plot_gc.py` that loads `gc_result.nc` and plots the trial-averaged connectivity as a heatmap, saved to `gc_heatmap.png`.
4. Tell me what you find.

Keep all files in the current directory.
