# `frites_conn_dfc` - dynamic functional connectivity

Undirected, time-resolved coupling between ROI pairs, per trial
(`frites.conn.conn_dfc`). Output dims `(trials, roi, times)` with `roi` =
pairs `A-B` and `times` = one value per window (window centre).

## Parameters

- `win_sample` - `[[start, stop], ...]` in samples. Frites reads
  `x[start:stop]`, so **stop is excluded**: `[0, 40]` is a 40-sample window.
  Frites also time-stamps each window with `times[stop]`, so `stop` must be
  at most `n_times - 1`: the last window of an epoch cannot end on its last
  sample (`IndexError`); drop or shift that window rather than shortening
  all of them. `None` = one window over the whole epoch. When scripting
  directly, `frites.conn.define_windows(times, slwin_len=..., slwin_step=...)`
  builds the same array, and `estimator` must be an object such as
  `frites.estimator.GCMIEstimator(mi_type='cc')`, not a string.
- `agg_ch` - when several channels belong to the same ROI name, `True`
  aggregates them into one multivariate estimate per ROI pair instead of
  computing every channel pair.
- `estimator` - dependency measure:
  - `'gcmi'` (default) Gaussian-copula mutual information;
  - `'pearson'`, `'spearman'` - linear / rank correlation (signed);
  - `'dcorr'` - distance correlation (captures some nonlinear dependence);
  - `'binmi'` - binning-based MI (few bins; for discrete-ish data).
- `n_jobs` - parallel pairs.

## Interpretation

- GCMI values are in bits and non-negative; correlation estimators are
  signed in [-1, 1]. Say which one was used.
- Shorter windows = better time resolution, noisier estimate; typical LFP
  windows are 50-200 ms.
- DFC is zero-lag: it compares x(t) and y(t) inside each window. A coupling
  that acts with a delay (x(t-1) -> y(t), as in `frites_sim_ar` models) can
  leave DFC flat; use `frites_conn_covgc` or `frites_conn_te` for directed,
  lagged interactions.
- For group statistics on the trial-averaged DFC use `frites_wf_stats`; for
  instantaneous comodulation with built-in statistics use
  `frites_wf_conn_comod` instead of `dfc` + stats.

API: https://brainets.github.io/frites/api/generated/frites.conn.conn_dfc.html
