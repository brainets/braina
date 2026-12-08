# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "hoi==0.0.7", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the combrisson2025 cases.

Methods (Combrisson et al. 2025, Nat Commun, Methods):
- redundancy and synergy under the minimum mutual information (MMI) PID,
  carried by multiplets of clusters about IG, at every order (pairs up to
  all clusters), across trials at each time point, Gaussian-copula
  estimator (hoi RedundancyMMI / SynergyMMI, minsize=2, maxsize=n_roi);
- feature-specific information transfer (FIT, Celotto et al. 2023) between
  all pairs, delays from 5 to 200 ms averaged (frites conn_fit,
  max_delay=0.2 s). conn_fit returns the SUM over its 40 delays (and
  avg_delay=True keeps one value per delay instead); dividing by the number
  of delays gives the mean the paper and the prompt describe. The same
  scale on effect and permutations leaves the statistics unchanged;
- statistics: RFX, IG shuffled across trials 1000 times, one-sample t-test
  against the permutation mean, cluster-based correction with the 95th
  percentile threshold, per multiplet / pair (frites WfStats).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check, n_perm
import time
import numpy as np
import xarray as xr
from hoi.metrics import RedundancyMMI, SynergyMMI
from frites.conn import conn_fit
from frites.workflow import WfStats

a = parse_args(need_data=True)
NP_HOI = n_perm(1000)
NP_FIT = n_perm(1000)
subs = sorted(p.name.split("_")[0] for p in a.data.glob("sub-*_hga.nc"))
xs = [xr.load_dataarray(a.data / f"{s}_hga.nc") for s in subs]
ys = [np.load(a.data / f"{s}_ig.npy") for s in subs]
roi, times = [str(r) for r in xs[0].roi.values], xs[0].times.values
win = (times >= .2) & (times <= .5)
rng = np.random.RandomState(0)
print(f"{len(subs)} subjects, n_perm HOI={NP_HOI}, FIT={NP_FIT}")

# ---- P3a: redundancy and synergy MMI at all orders --------------------------
def hoi_fit(cls, x, y):
    m = cls(x.values, y=y, verbose=False)
    v = np.asarray(m.fit(minsize=2, maxsize=len(roi), method="gc"))   # (n_mult, n_times)
    return v, m.multiplets

def hoi_perms(cls, x, y, chunk=50):
    """Null by shuffling IG across trials, batched.

    Shuffling y is equivalent to shuffling the trials of x with y fixed, and
    HOI treats the last axis of a 3D input as independent variables, so the
    permutations are stacked along time and fitted in one call per chunk.
    """
    n_t, res = x.sizes["times"], []
    for c0 in range(0, NP_HOI, chunk):
        idx = [rng.permutation(x.sizes["trials"]) for _ in range(min(chunk, NP_HOI - c0))]
        xp = np.concatenate([x.values[i] for i in idx], axis=-1)
        v = np.asarray(cls(xp, y=y, verbose=False).fit(minsize=2, maxsize=len(roi), method="gc"))
        res.append(v.reshape(v.shape[0], len(idx), n_t).transpose(1, 0, 2))
    return np.concatenate(res)                       # (n_perm, n_mult, n_times)


t = time.time()
out = {}
for cls in (RedundancyMMI, SynergyMMI):
    eff, prm = [], []
    for x, y in zip(xs, ys):
        v, mult = hoi_fit(cls, x, y)
        eff.append(v)
        prm.append(hoi_perms(cls, x, y))
    names = ["-".join(roi[i] for i in m if i >= 0) for m in np.asarray(mult)]
    eff, prm = np.stack(eff, 1), np.stack(prm, 2)
    pv, tv = WfStats(verbose=False).fit([e for e in eff], [prm[:, k] for k in range(len(names))],
                                        inference="rfx", mcp="cluster", tail=1)
    c = {"times": times, "multiplets": names}
    xr.DataArray(eff.mean(1).T, coords=c, dims=("times", "multiplets")).to_netcdf(a.out / f"{cls.__name__}_mean.nc")
    xr.DataArray(np.asarray(pv), coords=c, dims=("times", "multiplets")).to_netcdf(a.out / f"{cls.__name__}_pvalues.nc")
    out[cls.__name__] = (names, eff, np.asarray(pv))
    print(f"{cls.__name__}: {len(names)} multiplets, orders {sorted({n.count('-') + 1 for n in names})}, {time.time() - t:.0f} s")

names, red, pr = out["RedundancyMMI"]
_, syn, ps = out["SynergyMMI"]
check(len(names) == 26, "26 multiplets for 5 clusters at orders 2 to 5")
r_best = names[int(red[:, :, win].mean((1, 2))[:10].argmax())]
s_best = names[int(syn[:, :, win].mean((1, 2))[:10].argmax())]
print("top pair by redundancy:", r_best, "| top pair by synergy:", s_best)
check(set(r_best.split("-")) == {"L_Vis", "R_Vis"}, "most redundant pair is L_Vis-R_Vis")
check(set(s_best.split("-")) == {"R_dlPFC", "L_vmPFCOFC"}, "most synergistic pair is R_dlPFC-L_vmPFCOFC")
check((ps[win, names.index(s_best)] < .05).any(), "synergistic pair is significant")
sig_orders = sorted({n.count("-") + 1 for k, n in enumerate(names) if (ps[:, k] < .05).any()})
print("orders with a significant synergistic multiplet:", sig_orders)

# ---- P3b: FIT between pairs, delays up to 200 ms averaged --------------------
eff, prm = [], []
n_delays = int(round(.2 * xs[0].attrs.get("sfreq", 200.)))   # 40 delays at 200 Hz
for x, y in zip(xs, ys):
    f = conn_fit(x, y, roi="roi", times="times", mi_type="cc", max_delay=.2, verbose=False)
    eff.append(f.values)
    prm.append(np.stack([conn_fit(x, rng.permutation(y), roi="roi", times="times", mi_type="cc",
                                  max_delay=.2, verbose=False).values for _ in range(NP_FIT)]))
pairs = [str(p) for p in f.roi.values]
eff, prm = np.stack(eff, 1) / n_delays, np.stack(prm, 2) / n_delays   # sum -> mean
pv, _ = WfStats(verbose=False).fit([e for e in eff], [prm[:, k] for k in range(len(pairs))],
                                   inference="rfx", mcp="cluster", tail=1)
pv = np.asarray(pv)
c = {"times": f.times.values, "roi": pairs}
xr.DataArray(eff.mean(1).T, coords=c, dims=("times", "roi"), name="fit").to_netcdf(a.out / "fit_mean.nc")
xr.DataArray(pv, coords=c, dims=("times", "roi"), name="pvalues").to_netcdf(a.out / "fit_pvalues.nc")
sig = [p for k, p in enumerate(pairs) if (pv[:, k] < .05).any()]
print("FIT pairs:", pairs[:4], "... significant:", sig, f"({time.time() - t:.0f} s)")
best = pairs[int(eff.mean((1, 2)).argmax())]
check(best.startswith("L_Vis") and best.endswith("R_MotPM"), f"largest FIT is L_Vis -> R_MotPM ({best})")
