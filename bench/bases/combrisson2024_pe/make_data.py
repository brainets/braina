# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "xarray", "netcdf4"]
# ///
"""Input data for the combrisson2024 cases (Combrisson et al. 2024, eLife).

Six subjects, one bipolar contact in each of vmPFC, lOFC, aINS and dlPFC,
80 outcome-locked trials of gamma power (50-100 Hz) at 100 Hz from -0.5 to
1.5 s. Each subject also has a trial-wise reward prediction error (RPE).

- sub-XX_gamma.nc  (trials, roi, times), attrs sfreq=100
- sub-XX_rpe.npy   (trials,)

Planted effects between 0.2 and 0.8 s after outcome:
- vmPFC power encodes the RPE;
- lOFC receives vmPFC with a 30 ms delay (3 samples) and therefore carries
  the same RPE information: redundant pair, vmPFC -> lOFC transfer;
- aINS and dlPFC are noise.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
import numpy as np
import xarray as xr

SF, ROI = 100., ["vmPFC", "lOFC", "aINS", "dlPFC"]
times = np.round(np.arange(-.5, 1.5 + 1e-9, 1 / SF), 6)
a = parse_args()
for s in range(1, 7):
    rng = np.random.RandomState(2024 + s)
    n_tr, n_t = 80, len(times)
    # RPE: large early in learning, shrinking towards zero, random sign
    rpe = rng.choice([-1, 1], n_tr) * np.exp(-np.arange(n_tr) / 30) + .2 * rng.randn(n_tr)
    burn = 50                                   # AR burn-in, discarded
    x = np.zeros((n_tr, 4, n_t + burn))
    e = rng.randn(n_tr, 4, n_t + burn)
    win = np.r_[np.zeros(burn, bool), (times >= .2) & (times <= .8)]
    for t in range(1, n_t + burn):
        x[:, :, t] = .5 * x[:, :, t - 1] + e[:, :, t]
        if win[t]:
            x[:, 0, t] += 1.5 * rpe
            x[:, 1, t] += .8 * x[:, 0, t - 3]
    x = x[..., burn:]
    xr.DataArray(x, dims=("trials", "roi", "times"),
                 coords={"trials": np.arange(n_tr), "roi": ROI, "times": times},
                 attrs={"sfreq": SF}, name="gamma").to_netcdf(a.out / f"sub-{s:02d}_gamma.nc")
    np.save(a.out / f"sub-{s:02d}_rpe.npy", rpe)
print("wrote", len(list(a.out.iterdir())), "files")
