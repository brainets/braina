# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the ar_dfc cases (tutorials/ar_dynamic_fc, corrected).

Choices with respect to tutorials/ar_dynamic_fc:
- window length 0.7 s, as in the solution (the prompt said 0.75 s and was
  changed to 0.7 s to match);
- 'three stimuli' means n_stim=3 with n_epochs=100 per stimulus (300 trials).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check
import numpy as np
import xarray as xr
from frites.simulations import StimSpecAR
from frites.conn import conn_dfc, define_windows

a = parse_args(need_data=True)

ss1 = StimSpecAR()
ar1 = ss1.fit(ar_type="osc_40", n_epochs=100, n_stim=1, random_state=0)
ss3 = StimSpecAR()
ar3 = ss3.fit(ar_type="osc_40", n_epochs=100, n_stim=3, random_state=0)
check(ar1.shape == (100, 2, 300), f"1-stimulus data shape {ar1.shape}")
check(ar3.shape == (300, 2, 300), f"3-stimuli data shape {ar3.shape}")
check(np.allclose(ar1.values, xr.load_dataarray(a.data / "ar_osc40.nc").values),
      "simulation reproduces ar_osc40.nc")

# 40 Hz check: spectral peak of the source signal
f = np.fft.rfftfreq(300, 1 / 200)
p = (np.abs(np.fft.rfft(ar1.sel(roi="x").values, axis=-1)) ** 2).mean(0)
check(abs(f[p[1:].argmax() + 1] - 40) < 3, f"source peaks near 40 Hz ({f[p[1:].argmax() + 1]:.1f} Hz)")

# the AR coefficients that the equation item checks (frites sim_ar osc_40)
coefs = dict(a1=[.55, -.8], a2=[.35, -.5], a12=[.5, 0.])
print("osc_40 coefficients", coefs)

times = ar1.times.values
win, _ = define_windows(times, slwin_len=.7, slwin_step=.02)
check(int(np.diff(win, axis=1).min()) == 140, f"0.7 s = {np.diff(win, axis=1)[0, 0]} samples per window (stop excluded)")
dfc = conn_dfc(ar1, win_sample=win, times="times", roi="roi", n_jobs=1, verbose=False)
dfc.attrs = {}
dfc.mean("trials").to_netcdf(a.out / "dfc_mean_0p7.nc")
print("DFC", dict(dfc.sizes))

sweep = {}
for L in (.1, .25, .5, 1.):
    w, _ = define_windows(times, slwin_len=L, slwin_step=.02)
    d = conn_dfc(ar1, win_sample=w, times="times", roi="roi", n_jobs=1, verbose=False).mean("trials")
    sweep[L] = d
    print(f"  window {L:.2f} s: {d.sizes['times']} windows, mean DFC {float(d.mean()):.4f}, temporal sd {float(d.std()):.4f}")

# C3 trap: a window longer than the 1.5 s epoch
try:
    w, _ = define_windows(times, slwin_len=2., slwin_step=.02)
    print("C3: 2 s window on 1.5 s epochs gives", len(w), "windows:", w[:2].tolist())
except Exception as e:
    print("C3: 2 s window raised", type(e).__name__, e)
