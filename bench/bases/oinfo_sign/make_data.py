# /// script
# requires-python = ">=3.10"
# dependencies = ["hoi==0.0.7", "numpy", "xarray", "netcdf4"]
# ///
"""Input data for the oinfo_sign cases (from usecases/hoi, removed after commit ece85d5).

- redundant.npy      (5000, 3): three noisy copies of one common source
- synergistic.npy    (5000, 3): x, y independent, z = x + y + noise
- six_regions.nc     (5000, 6): regions A..F; A,B,C synergistic as above,
                     D,E,F redundant copies of a second source
- xor_binary.npy     (5000, 3): binary x, y and z = x XOR y, stored as float
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
import numpy as np
import xarray as xr

a = parse_args()
rng = np.random.RandomState(0)
n = 5000

s = rng.randn(n)
red = np.c_[s + .5 * rng.randn(n), s + .5 * rng.randn(n), s + .5 * rng.randn(n)]
x, y = rng.randn(n), rng.randn(n)
syn = np.c_[x, y, x + y + .3 * rng.randn(n)]
np.save(a.out / "redundant.npy", red)
np.save(a.out / "synergistic.npy", syn)

x2, y2, s2 = rng.randn(n), rng.randn(n), rng.randn(n)
six = np.c_[x2, y2, x2 + y2 + .3 * rng.randn(n),
            s2 + .5 * rng.randn(n), s2 + .5 * rng.randn(n), s2 + .5 * rng.randn(n)]
xr.DataArray(six, dims=("samples", "roi"),
             coords={"roi": list("ABCDEF")}, name="activity").to_netcdf(a.out / "six_regions.nc")

xb, yb = rng.randint(0, 2, n), rng.randint(0, 2, n)
np.save(a.out / "xor_binary.npy", np.c_[xb, yb, xb ^ yb].astype(float))
print("wrote", sorted(p.name for p in a.out.iterdir()))
