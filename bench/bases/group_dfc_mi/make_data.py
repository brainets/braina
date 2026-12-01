# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Input data for the group_dfc_mi cases (tutorials/group_dfc_statistics).

Ten rats, one file each: rat-01.nc ... rat-10.nc, shape (8 trials, 4 roi,
600 times) at 1 kHz. Each file carries the condition label of
each trial ('PP' or 'UP') in the 'condition' coordinate; trials are shuffled so the agent must build the
regressor from the labels rather than assume [0,0,0,0,1,1,1,1].

Planted effect: in UP trials only, IL copies PL between 200 and 450 ms.

Why the labels are not the 'trials' coordinate: Frites connectivity
functions copy the first coordinate of a DataArray into a per-trial task
variable y and require it to be numeric. String labels in 'trials' make
conn_dfc (and the braina tools) fail with "TypeError: <U2 type for input y
is unknown", although DFC does not use the condition. 'trials' therefore
stays 0..7 and the labels live in a separate 'condition' coordinate.

Fix with respect to tutorials/group_dfc_statistics: the original seeded each rat
with hash(rat), which Python randomises per process. Seeds are now fixed.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
import numpy as np
import xarray as xr

ROI = ["PL", "IL", "NAc", "BLA"]
a = parse_args()
for i in range(1, 11):
    rng = np.random.RandomState(1000 + i)
    labels = np.array(["PP"] * 4 + ["UP"] * 4)
    rng.shuffle(labels)
    x = rng.randn(8, 4, 600)
    up = labels == "UP"
    x[up, 1, 200:450] += .8 * x[up, 0, 200:450]
    da = xr.DataArray(x, dims=("trials", "roi", "times"),
                      coords={"trials": np.arange(8), "roi": ROI,
                              "times": np.arange(600) / 1000.,
                              "condition": ("trials", labels)},
                      attrs={"sfreq": 1000.}, name="lfp")
    da.to_netcdf(a.out / f"rat-{i:02d}.nc")
print("wrote 10 rat files")
