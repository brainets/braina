# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "xarray", "netcdf4"]
# ///
"""Input data for the brovelli2015 cases (Brovelli et al. 2015, J Neurosci).

Six subjects, single-trial high-gamma activity (HGA) of three Brodmann areas
(BA4L, BA6L, BA9L) at 200 Hz, 40 trials per subject, two epochings:

- sub-XX_stim.nc  stimulus-locked, -2.0 to 0.0 s   (baseline: -1.6 to -0.1 s)
- sub-XX_move.nc  movement-locked, -1.5 to 0.5 s   (analysis: -1.0 to 0.5 s)

Planted effect: in the movement-locked epochs only, BA6L drives BA4L with a
15 ms delay (3 samples) from -0.8 s onwards. BA9L is independent.
Epochs start 0.4-0.5 s before each analysis window so that the 30-sample
lag of the covariance-based GC has past samples available.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
import numpy as np
import xarray as xr

SF, ROI = 200., ["BA4L", "BA6L", "BA9L"]
a = parse_args()


def simulate(rng, n_tr, times, couple_from=None):
    n_t = len(times)
    x = np.zeros((n_tr, 3, n_t + 50))
    e = rng.randn(n_tr, 3, n_t + 50)
    on = None if couple_from is None else np.searchsorted(times, couple_from) + 50
    for t in range(3, n_t + 50):
        x[:, :, t] = .6 * x[:, :, t - 1] - .2 * x[:, :, t - 2] + e[:, :, t]
        if on is not None and t >= on:
            x[:, 0, t] += .5 * x[:, 1, t - 3]          # BA6L -> BA4L
    return x[..., 50:]


for s in range(1, 7):
    rng = np.random.RandomState(2015 + s)
    for kind, (t_start, t_stop), cpl in (("stim", (-2.0, 0.0), None),
                                         ("move", (-1.5, 0.5), -.8)):
        times = np.round(np.arange(t_start, t_stop + 1e-9, 1 / SF), 6)
        x = simulate(rng, 40, times, cpl)
        xr.DataArray(x, dims=("trials", "roi", "times"),
                     coords={"trials": np.arange(40), "roi": ROI, "times": times},
                     attrs={"sfreq": SF}, name="hga").to_netcdf(a.out / f"sub-{s:02d}_{kind}.nc")
print("wrote", len(list(a.out.glob('*.nc'))), "files")
