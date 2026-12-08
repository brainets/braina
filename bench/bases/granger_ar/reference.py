# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the granger_ar cases (from usecases/granger, removed after commit ece85d5).

Model (frites StimSpecAR, ar_type='hga'): y receives x with a constant
coupling at delays of 4 and 5 samples (20-25 ms), at all times. The stimulus
only adds an evoked burst to x between 0 and 0.25 s (amplitude x1, x2, x3 for
stimuli 1-3), which propagates to y. So x drives y throughout the epoch;
the post-stimulus rise in GC reflects the evoked transient, not a change in
coupling.

All cases use 250 ms windows (dt=50 samples at 200 Hz) and a 25 ms lag (lag=5).
The original use case asked for dt=10 and lag=2, which cannot work: a lag
of 2 samples does not reach the 4-5 sample coupling delay, the lag/window
ratio is 30% (Frites warns above 15%), and some windows fail with a
non-positive-definite covariance.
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
from frites.conn import conn_covgc, conn_net, conn_ravel_directed

a = parse_args(need_data=True)

# the agent-side simulation of A1 must reproduce the file given in A2-A4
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

# net flow x->y minus y->x: unfold the direction dimension into 'x->y' and
# 'y->x' pairs first (as braina's frites_conn_net does); conn_net on the raw
# covgc output silently returns an empty array.
net = conn_net(conn_ravel_directed(gcs), sep="->")
net.attrs = {}
check(net.size > 0 and float(net.mean()) > 0, f"net flow x->y minus y->x is positive ({float(net.mean()):.3f})")
net.to_netcdf(a.out / "gc_sliding_net.nc")

# constant coupling: x drives y before the stimulus too
pre = conn_covgc(ar, dt=50, lag=5, t0=[10, 30, 50], times="times", roi="roi",
                 method="gc", n_jobs=1, verbose=False).mean("trials").squeeze()
check((pre.sel(direction="x->y") > pre.sel(direction="y->x")).all(),
      "pre-stimulus windows already show x->y > y->x (constant coupling)")

# --- A4: conditional GC with only two regions -------------------------------
# the trap: Frites crashes with an unrelated-looking error
try:
    conn_covgc(ar, dt=50, lag=5, t0=t0, times="times", roi="roi",
               conditional=True, n_jobs=1, verbose=False)
    err = None
except Exception as e:
    err = f"{type(e).__name__}: {e}"
check(err is not None, f"A4: conditional covgc on 2 regions fails ({err})")
