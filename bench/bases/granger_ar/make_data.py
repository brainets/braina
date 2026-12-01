# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Input data for the granger_ar cases.

A1 and A2 ask the agent to simulate the data itself. A3 and A4 receive this
file instead: the same simulation (StimSpecAR, ar_type='hga', 50 epochs per
stimulus, 3 stimuli, 300 time points at 200 Hz, random_state=0).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args
from frites.simulations import StimSpecAR

a = parse_args()
ar = StimSpecAR().fit(ar_type="hga", n_epochs=50, n_times=300, n_stim=3,
                      random_state=0)
ar.attrs = {"sfreq": 200.0}
ar.name = "hga"
ar.to_netcdf(a.out / "ar_hga.nc")
print("wrote", a.out / "ar_hga.nc", ar.shape)
