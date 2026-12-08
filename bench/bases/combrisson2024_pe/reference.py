# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the combrisson2024 cases.

Methods (Combrisson et al. 2024, eLife, Materials and methods):
- local encoding: GCMI between single-trial gamma power and RPE, across
  trials, at each time point (continuous-continuous, mi_type='cc');
- interaction information II(g1, g2; RPE) between pairs of regions, with
  GCMI; negative = redundancy, positive = synergy (frites.conn.conn_ii);
- transfer entropy between pairs, GCMI-based, averaged over a delay range
  (frites.conn.conn_te); the paper does not state the range, 10-100 ms here
  (delays 1-10 samples; frites builds arange(-max_delay, -min_delay), so
  min_delay=0 is needed to include delay 1);
- statistics: random-effect group level, 1000 permutations, cluster-based
  correction with the 95th percentile of permutation t-values as
  cluster-forming threshold. Null: shuffle RPE across trials (MI, II);
  shuffle the source gamma across trials (TE).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check, n_perm
import numpy as np
import xarray as xr
from frites.dataset import DatasetEphy
from frites.workflow import WfMi, WfStats
from frites.conn import conn_ii, conn_te

a = parse_args(need_data=True)
NP = n_perm(1000)
subs = sorted(p.name.split("_")[0] for p in a.data.glob("sub-*_gamma.nc"))
xs = [xr.load_dataarray(a.data / f"{s}_gamma.nc") for s in subs]
ys = [np.load(a.data / f"{s}_rpe.npy") for s in subs]
times = xs[0].times.values
win = (times >= .2) & (times <= .8)
print(f"{len(subs)} subjects, n_perm={NP}")

# ---- P2a: local MI with WfMi ------------------------------------------------
ds = DatasetEphy([x.values for x in xs], y=ys, roi=[x.roi.values for x in xs],
                 times=times, verbose=False)
mi, pv = WfMi(mi_type="cc", inference="rfx", verbose=False).fit(
    ds, mcp="cluster", n_perm=NP, random_state=0, n_jobs=1)
mi.to_netcdf(a.out / "local_mi.nc"); pv.to_netcdf(a.out / "local_pvalues.nc")
sig = (pv < .05).any("times")
print("local MI significant:", dict(zip(pv.roi.values, sig.values)))
check(bool(sig.sel(roi="vmPFC")) and bool(sig.sel(roi="lOFC")), "vmPFC and lOFC encode RPE")
check(not bool(sig.sel(roi="aINS")) and not bool(sig.sel(roi="dlPFC")), "aINS and dlPFC do not")

# ---- P2b: interaction information + permutation stats ----------------------
rng = np.random.RandomState(0)
eff, prm = [], []
for x, y in zip(xs, ys):
    ii = conn_ii(x, y, roi="roi", times="times", mi_type="cc", verbose=False)
    eff.append(ii.values)
    prm.append(np.stack([conn_ii(x, rng.permutation(y), roi="roi", times="times",
                                 mi_type="cc", verbose=False).values for _ in range(NP)]))
pairs = [str(r) for r in ii.roi.values]
eff, prm = np.stack(eff, 1), np.stack(prm, 2)       # (pairs, subj, times), (perm, pairs, subj, times)
pv_ii, tv_ii = WfStats(verbose=False).fit([e for e in eff], [prm[:, p] for p in range(len(pairs))],
                                          inference="rfx", mcp="cluster", tail=0)
c = {"times": ii.times.values, "roi": pairs}
xr.DataArray(eff.mean(1).T, coords=c, dims=("times", "roi"), name="ii").to_netcdf(a.out / "ii_mean.nc")
xr.DataArray(np.asarray(pv_ii), coords=c, dims=("times", "roi"), name="pvalues").to_netcdf(a.out / "ii_pvalues.nc")
target = [p for p in pairs if set(p.split("-")) == {"vmPFC", "lOFC"}][0]
k = pairs.index(target)
print("pairs:", pairs, "| II mean in window for", target, f"{eff[k][:, win].mean():.4f}")
check(eff[k][:, win].mean() < 0, f"{target} II is negative (redundancy)")
check((np.asarray(pv_ii)[win, k] < .05).any(), f"{target} II significant with a two-sided test")

# ---- P2c: transfer entropy + source-shuffle stats --------------------------
eff, prm = [], []
for x in xs:
    te = conn_te(x, times="times", roi="roi", min_delay=0, max_delay=10, step_delay=1,
                 n_jobs=1, verbose=False)
    eff.append(te.values)
    sh = []
    for _ in range(NP):
        xp = x.copy()
        for r in range(x.sizes["roi"]):      # break cross-region trial alignment
            xp.values[:, r] = x.values[rng.permutation(x.sizes["trials"]), r]
        sh.append(conn_te(xp, times="times", roi="roi", min_delay=0, max_delay=10,
                          step_delay=1, n_jobs=1, verbose=False).values)
    prm.append(np.stack(sh))
dpairs = [str(r) for r in te.roi.values]
eff, prm = np.stack(eff, 1), np.stack(prm, 2)
pv_te, _ = WfStats(verbose=False).fit([e for e in eff], [prm[:, p] for p in range(len(dpairs))],
                                      inference="rfx", mcp="cluster", tail=1)
c = {"times": te.times.values, "roi": dpairs}
xr.DataArray(eff.mean(1).T, coords=c, dims=("times", "roi"), name="te").to_netcdf(a.out / "te_mean.nc")
xr.DataArray(np.asarray(pv_te), coords=c, dims=("times", "roi"), name="pvalues").to_netcdf(a.out / "te_pvalues.nc")
sig_te = {p: bool((np.asarray(pv_te)[:, i] < .05).any()) for i, p in enumerate(dpairs)}
print("TE directed pairs significant:", sig_te)
fw = [p for p in dpairs if p.startswith("vmPFC") and p.endswith("lOFC")][0]
bw = [p for p in dpairs if p.startswith("lOFC") and p.endswith("vmPFC")][0]
check(sig_te[fw], f"{fw} transfer is significant")
check(eff[dpairs.index(fw)].mean() > eff[dpairs.index(bw)].mean(), f"{fw} exceeds {bw}")
