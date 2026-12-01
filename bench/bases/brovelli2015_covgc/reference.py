# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "numpy", "xarray", "netcdf4", "pandas", "statsmodels", "scipy"]
# ///
"""Reference for the brovelli2015 cases.

Methods (Brovelli et al. 2015, Materials and Methods):
- covariance-based Granger causality on single-trial HGA, between pairs;
- one window of T = 300 samples: -1.0 to 0.5 s around movement onset and
  -1.6 to -0.1 s before stimulus onset (baseline), at 200 Hz;
- lag = 30 samples (10% of T, ratio checked by Frites);
- the four measures: F(X->Y), F(Y->X), instantaneous F(X.Y) and the total
  interdependence F(X,Y) = F(X->Y) + F(Y->X) + F(X.Y) (Eq. 7);
- covariance-based on raw HGA, i.e. method='gauss' (no copula; the paper
  predates the copula variant);
- statistics: linear mixed-effects model per pair and measure,
  y = b0 + b1 x + random intercept and slope per subject, x = -1 baseline /
  +1 movement, one-sided test of b1 > 0, FDR (Benjamini-Hochberg) q < 0.001
  across pairs. Frites has no mixed model: statsmodels MixedLM is used.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check
import warnings
import numpy as np
import pandas as pd
import xarray as xr
from scipy.stats import norm
from statsmodels.formula.api import mixedlm
from statsmodels.stats.multitest import multipletests
from frites.conn import conn_covgc

a = parse_args(need_data=True)
DT, LAG = 300, 30
WIN = {"stim": -1.6, "move": -1.0}
PERIOD = {"stim": "baseline", "move": "movement"}

rows, per_sub = [], {}
for f in sorted(a.data.glob("sub-*_stim.nc")):
    sub = f.name.split("_")[0]
    for kind, t_start in WIN.items():
        da = xr.load_dataarray(a.data / f"{sub}_{kind}.nc")
        t0 = int(np.argmin(np.abs(da.times.values - t_start)))
        check(t0 >= LAG, f"{sub} {kind}: t0={t0} leaves room for lag={LAG}") if sub == "sub-01" else None
        win = da.times.values[t0:t0 + DT]
        if sub == "sub-01":
            print(f"  {kind}: t0 index {t0}, window {win[0]:.3f} to {win[-1]:.3f} s, {len(win)} samples")
        gc = conn_covgc(da, dt=DT, lag=LAG, t0=[t0], times="times", roi="roi",
                        method="gauss", n_jobs=1, verbose=False).squeeze("times")
        gc = gc.reindex(direction=["x->y", "y->x", "x.y"])
        tot = gc.sum("direction").expand_dims(direction=["total"])
        gc = xr.concat([gc, tot], "direction")
        per_sub[(sub, kind)] = gc
        for r in gc.roi.values:
            for d in gc.direction.values:
                for tr, v in enumerate(gc.sel(roi=r, direction=d).values):
                    rows.append(dict(subject=sub, period=PERIOD[kind], pair=str(r), measure=str(d),
                                     trial=tr, value=float(v)))
df = pd.DataFrame(rows)
df["cond"] = np.where(df.period == "movement", 1, -1)
df.drop(columns="cond").to_csv(a.out / "gc_single_trial.csv", index=False)
pairs = sorted(df.pair.unique())
print("pairs (conn_covgc keeps data order: x = first region in roi):", pairs)

means = df.groupby(["pair", "measure", "period"]).value.mean().unstack()
print(means.round(4))
check(means.loc[("BA4L-BA6L", "y->x"), "movement"] > 2 * means.loc[("BA4L-BA6L", "y->x"), "baseline"],
      "BA6L->BA4L (pair BA4L-BA6L, direction y->x) increases during movement")

res = []
for (pair, meas), g in df.groupby(["pair", "measure"]):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mixedlm("value ~ cond", g, groups=g["subject"], re_formula="~cond").fit(reml=False)
    z = fit.tvalues["cond"]
    res.append(dict(pair=pair, measure=meas, beta1=fit.params["cond"], z=z, p=norm.sf(z)))
res = pd.DataFrame(res)
for meas, g in res.groupby("measure"):
    res.loc[g.index, "significant"] = multipletests(g.p, alpha=.001, method="fdr_bh")[0]
res.to_csv(a.out / "lme_results.csv", index=False)
print(res.round(5).to_string(index=False))
sig = res[res.significant.astype(bool)]
check(((sig.pair == "BA4L-BA6L") & (sig.measure == "y->x")).any(), "LME + FDR finds BA6L->BA4L")
check(not ((sig.pair != "BA4L-BA6L")).any(), "no pair without coupling is significant")
