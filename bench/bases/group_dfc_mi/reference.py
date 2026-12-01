# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the group_dfc_mi cases (corrected dfc_mi_stats pipeline).

1. conn_dfc per rat, windows of 150 samples stepping by 1 sample. Frites
   reads x[start:stop] (stop excluded) but time-stamps each window with
   times[stop], so a window cannot end on the last sample: 450 windows,
   [0, 150) to [449, 599).
2. GCMI continuous-discrete (mi_type='cd') between single-trial DFC and the
   condition (PP=0, UP=1), across the 8 trials, per pair and window.
3. Exact null: the C(8,4) = 70 distinct 4/4 relabellings.
4. WfStats, inference='rfx', mcp='cluster', tail=1.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check
from itertools import combinations
import numpy as np
import xarray as xr
from frites.conn import conn_dfc
from frites.estimator import GCMIEstimator
from frites.workflow import WfStats

DT, STEP = 150, 1
EST = GCMIEstimator(mi_type="cd", copnorm=True, biascorrect=True, verbose=False)

a = parse_args(need_data=True)
files = sorted(a.data.glob("rat-*.nc"))


def mi(dfc_vals, labels):
    n_tr, n_p, n_w = dfc_vals.shape
    x = dfc_vals.transpose(1, 2, 0).reshape(n_p * n_w, 1, n_tr)
    return EST.estimate(x, labels.astype(float)).reshape(n_p, n_w)


perm_sets = []
for ones in combinations(range(8), 4):
    lab = np.zeros(8, int)
    lab[list(ones)] = 1
    perm_sets.append(lab)
perm_sets = np.array(perm_sets)
check(len(perm_sets) == 70, "70 distinct relabellings of 8 trials into 4/4")

eff, prm = [], []
for f in files:
    da = xr.load_dataarray(f)
    y = (da.condition.values == "UP").astype(int)
    n_t = da.sizes["times"]
    starts = np.arange(0, n_t - DT, STEP)          # stop <= n_t - 1
    win = np.c_[starts, starts + DT]
    dfc = conn_dfc(da, win_sample=win, times="times", roi="roi", n_jobs=1, verbose=False)
    v = dfc.values
    eff.append(mi(v, y))
    prm.append(np.stack([mi(v, p) for p in perm_sets]))
    pairs, wt = [str(r) for r in dfc.roi.values], dfc.times.values
eff, prm = np.stack(eff, 1), np.stack(prm, 2)   # (pairs, rats, win), (perm, pairs, rats, win)
print("effect", eff.shape, "perms", prm.shape)

pv, tv = WfStats(verbose=False).fit([e for e in eff], [prm[:, p] for p in range(len(pairs))],
                                    inference="rfx", mcp="cluster", tail=1)
pv, tv = np.asarray(pv), np.asarray(tv)
c, d = {"times": wt, "roi": pairs}, ("times", "roi")
xr.DataArray(eff.mean(1).T, coords=c, dims=d, name="mi").to_netcdf(a.out / "mi_mean.nc")
xr.DataArray(pv, coords=c, dims=d, name="pvalues").to_netcdf(a.out / "pvalues.nc")
xr.DataArray(tv, coords=c, dims=d, name="tvalues").to_netcdf(a.out / "tvalues.nc")

sig = (pv < .05)
print("pairs:", pairs)
TARGET = "IL-PL" if "IL-PL" in pairs else "PL-IL"
check(sig[:, pairs.index(TARGET)].any(), f"{TARGET} is significant somewhere")
others = [p for p in pairs if p != TARGET]
print("significant windows per pair:", {p: int(sig[:, pairs.index(p)].sum()) for p in pairs})
check(sig[:, [pairs.index(p) for p in others]].sum() <= sig[:, pairs.index(TARGET)].sum() * .1,
      "control pairs have few or no significant windows")
