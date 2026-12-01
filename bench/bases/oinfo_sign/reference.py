# /// script
# requires-python = ">=3.10"
# dependencies = ["hoi==0.0.7", "numpy", "xarray", "netcdf4"]
# ///
"""Reference for the oinfo_sign cases.

O-information (Rosas et al. 2019): > 0 redundancy-dominated, < 0
synergy-dominated. Gaussian-copula estimator for continuous data; the
binning estimator for the binary XOR triplet.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import parse_args, check
import json
import numpy as np
import xarray as xr
from hoi.metrics import Oinfo

a = parse_args(need_data=True)
res = {}
for name in ("redundant", "synergistic"):
    x = np.load(a.data / f"{name}.npy")
    res[name] = float(Oinfo(x, verbose=False).fit(minsize=3, maxsize=3, method="gc").squeeze())
check(res["redundant"] > 0, f"redundant triplet O-info > 0 ({res['redundant']:.3f})")
check(res["synergistic"] < 0, f"synergistic triplet O-info < 0 ({res['synergistic']:.3f})")

six = xr.load_dataarray(a.data / "six_regions.nc")
model = Oinfo(six.values, verbose=False)
hoi = model.fit(minsize=3, maxsize=3, method="gc")
names = six.roi.values
mult = [tuple(names[i] for i in m if i >= 0) for m in model.multiplets]
vals = np.asarray(hoi).squeeze()
order = np.argsort(vals)
res["six_most_synergistic"] = list(mult[order[0]])
res["six_most_redundant"] = list(mult[order[-1]])
check(set(mult[order[0]]) == set("ABC"), f"most synergistic triplet is ABC ({mult[order[0]]})")
check(set(mult[order[-1]]) == set("DEF"), f"most redundant triplet is DEF ({mult[order[-1]]})")
xr.DataArray(vals, dims="multiplets", coords={"multiplets": ["-".join(m) for m in mult]},
             name="oinfo").to_netcdf(a.out / "six_regions_oinfo.nc")

xor = np.load(a.data / "xor_binary.npy")
res["xor_binning_bits"] = float(Oinfo(xor.astype(int), verbose=False).fit(minsize=3, maxsize=3, method="binning").squeeze())
check(abs(res["xor_binning_bits"] + 1) < .05, f"XOR with binning is about -1 bit ({res['xor_binning_bits']:.3f})")
try:  # what a careless gc run on the float-cast binary data returns
    res["xor_gc_misleading"] = float(Oinfo(xor, verbose=False).fit(minsize=3, maxsize=3, method="gc").squeeze())
except Exception as e:
    res["xor_gc_misleading"] = f"error: {e}"
print("XOR with gc on 0/1 floats:", res["xor_gc_misleading"])

(a.out / "oinfo.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
