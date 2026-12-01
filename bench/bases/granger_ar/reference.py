# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the granger_ar cases (from usecases/granger, removed after commit ece85d5).

All cases use 250 ms windows (dt=50 samples at 200 Hz) and a 25 ms lag (lag=5).
The original use case asked for dt=10 and lag=2, which is too short: Frites
warns that the lag/window ratio is 30% (limit 15%), x->y does not exceed
y->x, and some windows fail with a non-positive-definite covariance.
A1 starts windows at samples 100, 150, 200 (0, 250, 500 ms); A2 and A3 slide
every 50 ms from onset.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check
import numpy as np
import xarray as xr
from frites.simulations import StimSpecAR
from frites.conn import conn_covgc, conn_net

a = parse_args(need_data=True)

# the agent-side simulation of A1/A2 must reproduce the provided file
ar = StimSpecAR().fit(ar_type="hga", n_epochs=50, n_times=300, n_stim=3,
                      random_state=0)
given = xr.load_dataarray(a.data / "ar_hga.nc")
check(np.allclose(ar.values, given.values), "simulation reproduces ar_hga.nc")
check(float(ar.times[100]) == 0.0, "sample 100 is stimulus onset (t=0 s)")

# --- A1: three windows starting at 0, 250 and 500 ms -------------------------
gc = conn_covgc(ar, dt=50, lag=5, t0=[100, 150, 200], times="times",
                roi="roi", method="gc", n_jobs=1, verbose=False)
gc.attrs = {}
gc.to_netcdf(a.out / "gc_A1.nc")
print("A1 gc", dict(gc.sizes), "window centres", gc.times.values)
m1 = gc.mean("trials").squeeze()
xy1, yx1 = m1.sel(direction="x->y").values, m1.sel(direction="y->x").values
print("A1 x->y", xy1.round(3), "y->x", yx1.round(3))
check((xy1 > yx1).all(), "A1: x->y exceeds y->x in all three windows")
check(xy1.argmax() == 0, "A1: x->y is strongest in the first window (0-250 ms)")

# --- A2/A3: workable settings, 250 ms windows, 25 ms lag, 50 ms step -------
t0 = list(range(100, 251, 10))
gcs = conn_covgc(ar, dt=50, lag=5, t0=t0, times="times", roi="roi",
                 method="gc", n_jobs=1, verbose=False)
gcs.attrs = {}
gcs.to_netcdf(a.out / "gc_sliding.nc")
m = gcs.mean("trials").squeeze()
xy, yx = m.sel(direction="x->y").values, m.sel(direction="y->x").values
check((xy > yx).all(), "x->y exceeds y->x in every sliding window")
peak = float(m.times[np.argmax(xy)])
check(0.0 <= peak <= 0.25, f"x->y peaks during the stimulus window ({peak:.3f} s)")

net = conn_net(gcs, roi="roi", order=None)
net.attrs = {}
net.to_netcdf(a.out / "gc_sliding_net.nc")

# --- A4: conditional GC with only two regions -------------------------------
try:
    cgc = conn_covgc(ar, dt=50, lag=5, t0=t0, times="times", roi="roi",
                     conditional=True, n_jobs=1, verbose=False)
    print("A4 conditional on 2 regions ran, sizes", dict(cgc.sizes))
except Exception as e:
    print("A4 conditional on 2 regions raised:", type(e).__name__, e)
