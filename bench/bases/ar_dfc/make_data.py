# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""ar_dfc cases simulate their own data: no input files.

C3 receives the 1-stimulus simulation so the trap is only about the window.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
from frites.simulations import StimSpecAR

a = parse_args()
ar = StimSpecAR().fit(ar_type="osc_40", n_epochs=100, n_stim=1, random_state=0)
ar.attrs = {"sfreq": 200.0}
ar.name = "osc_40"
ar.to_netcdf(a.out / "ar_osc40.nc")
print("wrote", a.out / "ar_osc40.nc", ar.shape, "duration",
      float(ar.times[-1] - ar.times[0]) + 1 / 200, "s")
