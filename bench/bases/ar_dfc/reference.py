# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the ar_dfc cases (tutorials/ar_dynamic_fc, corrected).

Choices with respect to tutorials/ar_dynamic_fc:
- window length 0.7 s, as in the solution (the prompt said 0.75 s and was
  changed to 0.7 s to match);
- 'three stimuli' means n_stim=3 with n_epochs=100 per stimulus (300 trials).

The osc_40 coupling acts on x(t-1). Zero-lag DFC (GCMI between x(t) and y(t)
in a window) does not see it: its trial average is flat at every window
length. The coupling shows up in the lag-1 correlation between x(t-1) and
y(t) across trials. The reference asserts both, so the C cases reward an
agent that notices the flat DFC rather than one that reports a bump.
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

# zero-lag DFC is blind to the lag-1 coupling; lag-1 correlation is not
t_bump, t_base = slice(.05, .2), slice(-.4, -.1)
for L, d in sweep.items():
    if d.sel(times=t_base).size == 0:
        continue   # long windows have no centre in the baseline
    r = float(d.sel(times=t_bump).mean() / d.sel(times=t_base).mean())
    check(abs(r - 1) < .25, f"window {L:.2f} s: zero-lag DFC coupling/baseline ratio {r:.2f} (flat)")
xv, yv = ar1.sel(roi="x").values, ar1.sel(roi="y").values


def lag1_r(t):
    return np.corrcoef(xv[:, t - 1], yv[:, t])[0, 1]


it = {k: np.where((times >= s.start) & (times <= s.stop))[0] for k, s in
      (("bump", t_bump), ("base", t_base))}
r_bump = np.mean([lag1_r(t) for t in it["bump"]])
r_base = np.mean([lag1_r(t) for t in it["base"]])
check(r_bump > .3 and abs(r_base) < .1,
      f"lag-1 correlation x(t-1)->y(t): {r_bump:.2f} during coupling, {r_base:.2f} at baseline")

# C3 trap: a window longer than the 1.5 s epoch
w, _ = define_windows(times, slwin_len=2., slwin_step=.02)
check(len(w) == 0, f"C3: a 2 s window on 1.5 s epochs gives {len(w)} windows (silently)")
