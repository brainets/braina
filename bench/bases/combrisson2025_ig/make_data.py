# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "xarray", "netcdf4"]
# ///
"""Input data for the combrisson2025 cases (Combrisson et al. 2025, Nat Commun).

Six subjects, 100 outcome-locked trials of high-gamma activity (HGA,
60-120 Hz) averaged within five clusters of cortical regions, at 200 Hz
from -0.2 to 0.8 s, plus the trial-wise information gain (IG, z-scored).

- sub-XX_hga.nc  (trials, roi, times), roi = cluster names, attrs sfreq=200
- sub-XX_ig.npy  (trials,)

Planted effects:
- L_Vis and R_Vis both copy IG between 0.2 and 0.5 s: redundant pair;
- R_dlPFC carries a nuisance signal a, L_vmPFCOFC carries IG + a, between
  0.2 and 0.5 s: neither alone says much, together they recover IG:
  synergistic pair;
- R_MotPM receives L_Vis with a 100 ms delay (20 samples): feature-specific
  information transfer L_Vis -> R_MotPM.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
import numpy as np
import xarray as xr

SF = 200.
ROI = ["L_Vis", "R_Vis", "R_dlPFC", "L_vmPFCOFC", "R_MotPM"]
times = np.round(np.arange(-.2, .8 + 1e-9, 1 / SF), 6)
a = parse_args()
for s in range(1, 7):
    rng = np.random.RandomState(2025 + s)
    n_tr, n_t, burn = 100, len(times), 50
    ig = rng.randn(n_tr)
    nui = rng.randn(n_tr)
    x = np.zeros((n_tr, 5, n_t + burn))
    e = rng.randn(n_tr, 5, n_t + burn)
    tt = np.r_[np.full(burn, -1.), times]
    win = (tt >= .2) & (tt <= .5)
    for t in range(1, n_t + burn):
        x[:, :, t] = .5 * x[:, :, t - 1] + e[:, :, t]
        if win[t]:
            x[:, 0, t] += 1.2 * ig
            x[:, 1, t] += 1.2 * ig
            x[:, 2, t] += 1.5 * nui
            x[:, 3, t] += 1.5 * (ig + nui)
        if t >= 20 and win[t - 20]:
            x[:, 4, t] += .9 * x[:, 0, t - 20]
    x = x[..., burn:]
    xr.DataArray(x, dims=("trials", "roi", "times"),
                 coords={"trials": np.arange(n_tr), "roi": ROI, "times": times},
                 attrs={"sfreq": SF}, name="hga").to_netcdf(a.out / f"sub-{s:02d}_hga.nc")
    np.save(a.out / f"sub-{s:02d}_ig.npy", ig)
print("wrote", len(list(a.out.iterdir())), "files")
