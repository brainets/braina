# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml", "numpy", "pandas", "xarray", "netcdf4"]
# ///
"""Grade bench runs against their rubrics.

    uv run bench/tools/grade.py RUN_DIR [RUN_DIR ...] [--judge MODEL] [--force]

RUN_DIR is bench/results/<label>/<case>. For each run, writes grades.json:
  - exec items: the produced file (searched under work/) is compared with the
    reference in bench/build/<base>/expected/ by this script;
  - check items: one judge call per run (claude -p, no tools) decides every
    sentence true or false from transcript.md; items with scope 'answer' are
    judged on the final answer only.
A run succeeds when every critical item passes.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
import yaml

BENCH = Path(__file__).resolve().parents[1]
WEIGHT = {"critical": 3, "major": 2, "minor": 1}

JUDGE_SYSTEM = """You grade one run of an AI agent on a neuroscience data-analysis task.
You get the task prompt, the agent's transcript (messages, tool calls with their
inputs and outputs, the files it wrote, its final answer) and a list of rubric
sentences. For each sentence decide whether it is true of this run.
- Judge only from the transcript. Do not assume work that is not shown.
- 'Calls X' is true if the agent called the MCP tool, or the library function
  in a script it ran; a script that was written but never run does not count.
- Items marked [final answer only] must be true of the final answer section;
  text elsewhere in the transcript does not count for them.
- A library call and its braina MCP tool are the same call. Arguments not
  given take their default: the braina wrapper default for MCP calls, the
  library default otherwise.
- "Calls F with A = v" is true when some call that ran without error has
  that value. A scalar matches a one-element list.
- Window lengths are stop - start: Frites reads x[start:stop].
- A sentence with alternatives ("either ... or ...") is true if one holds.
- Be strict about numbers and parameter values, lenient about wording.
Give a one-sentence reason for each verdict, citing what you saw."""

SCHEMA = {"type": "object", "required": ["items"], "properties": {"items": {
    "type": "array", "items": {"type": "object", "required": ["id", "pass", "why"],
                               "properties": {"id": {"type": "string"},
                                              "pass": {"type": "boolean"},
                                              "why": {"type": "string"}}}}}}


# ---------- exec items ----------

def _load(path):
    if path.suffix == ".csv":
        return pd.read_csv(path)
    if path.suffix == ".npy":
        return xr.DataArray(np.load(path))
    ds = xr.load_dataset(path)
    if len(ds.data_vars) == 1:
        return ds[list(ds.data_vars)[0]]
    return xr.load_dataarray(path)


def _label(v):
    """Undirected pair labels match in either order; directed ones exactly."""
    v = str(v)
    if "->" not in v and v.count("-") == 1:
        return "-".join(sorted(v.split("-")))
    return v


def _align(p, e):
    """Align by coordinates as the README says; return two float arrays."""
    p = p.rename({d: "roi" for d in p.dims if d in ("pairs", "multiplets")})
    e = e.rename({d: "roi" for d in e.dims if d in ("pairs", "multiplets")})
    p = p.squeeze(drop=True) if p.ndim > e.squeeze().ndim else p
    e = e.squeeze(drop=True) if e.ndim > p.ndim else e
    if set(p.dims) != set(e.dims):
        if p.shape != e.shape and sorted(p.shape) == sorted(e.shape) \
                and len(set(e.shape)) == e.ndim:  # unnamed dims: match by size
            p = p.transpose(*[p.dims[p.shape.index(n)] for n in e.shape])
        if p.shape != e.shape:
            raise ValueError(f"dims {dict(p.sizes)} vs expected {dict(e.sizes)}")
        return np.asarray(p, float), np.asarray(e, float)
    p = p.transpose(*e.dims)
    for d in e.dims:
        if d not in p.coords or d not in e.coords:
            continue
        if e[d].dtype.kind in "OU":  # labels
            pl, el = [_label(v) for v in p[d].values], [_label(v) for v in e[d].values]
            if set(pl) != set(el):
                raise ValueError(f"{d} labels differ: {sorted(set(pl) ^ set(el))[:4]}")
            p, e = p.assign_coords({d: pl}).sel({d: el}), e.assign_coords({d: el})
        elif d == "times" and p.sizes[d] > 1 and e.sizes[d] > 1:
            # nearest value within one sample; windows on one side only are ignored
            step = float(np.median(np.diff(e[d].values)))
            pt, et = p[d].values.astype(float), e[d].values.astype(float)
            j = np.abs(pt[None, :] - et[:, None]).argmin(1)
            keep = np.abs(pt[j] - et) <= abs(step) * 1.0001
            if keep.sum() < 0.5 * len(et):
                raise ValueError(f"only {keep.sum()} of {len(et)} time points match")
            e = e.isel({d: np.flatnonzero(keep)})
            p = p.isel({d: j[keep]}).assign_coords({d: e[d].values})
    if p.shape != e.shape:
        raise ValueError(f"shape {dict(p.sizes)} vs expected {dict(e.sizes)}")
    return np.asarray(p, float), np.asarray(e, float)


def _align_csv(p, e):
    val = "value"
    keys = [c for c in e.columns if c != val and c in p.columns]
    if val not in p.columns:
        num = [c for c in p.columns if c not in keys and pd.api.types.is_numeric_dtype(p[c])]
        if len(num) != 1:
            raise ValueError(f"no value column in {list(p.columns)}")
        p = p.rename(columns={num[0]: val})
    for k in keys:
        p[k], e[k] = p[k].astype(str), e[k].astype(str)
    m = e.merge(p[keys + [val]], on=keys, how="left", suffixes=("_e", "_p"))
    if m[val + "_p"].isna().mean() > 0.01:
        raise ValueError(f"{m[val + '_p'].isna().sum()} of {len(m)} rows unmatched on {keys}")
    m = m.dropna()
    return m[val + "_p"].to_numpy(float), m[val + "_e"].to_numpy(float)


def grade_exec(item, case, work):
    ex = item["exec"]
    exp = BENCH / "build" / case["base"] / "expected" / ex["expected"]
    pat = ex["produced"].removeprefix("**/")
    found = sorted(work.rglob(pat), key=lambda f: len(f.parts))
    if not found:
        return False, f"{ex['produced']} not found in work/"
    f = found[0]
    try:
        p, e = _load(f), _load(exp)
        p, e = _align_csv(p, e) if isinstance(e, pd.DataFrame) else _align(p, e)
    except Exception as err:
        return False, f"{f.relative_to(work)} not comparable: {err}"
    ok = np.isfinite(p) & np.isfinite(e)
    if ok.mean() < 0.5:
        return False, f"{f.relative_to(work)}: {(~np.isfinite(p)).sum()} of {p.size} values are NaN or inf"
    p, e = p[ok], e[ok]
    tol, how = float(ex.get("tol", 1e-6)), ex["compare"]
    if how == "corr":
        r = float(np.corrcoef(p.ravel(), e.ravel())[0, 1])
        return r >= tol, f"{f.relative_to(work)}: r = {r:.4f} (needs >= {tol})"
    if how == "sign":  # wherever the reference exceeds tol in magnitude
        big = np.abs(e) > tol
        agree = float(np.mean(np.sign(p[big]) == np.sign(e[big])))
        return agree == 1, f"{f.relative_to(work)}: signs agree on {agree:.0%}"
    if how == "argmax":
        return int(np.argmax(p)) == int(np.argmax(e)), f"{f.relative_to(work)}: argmax"
    # allclose: largest error relative to the reference's largest magnitude
    err = float(np.max(np.abs(p - e)) / (np.max(np.abs(e)) or 1))
    return err <= tol, f"{f.relative_to(work)}: max relative error {err:.1e} (tol {tol:.0e})"


# ---------- check items ----------

def judge(run, case_dir, items, model):
    prompt = (case_dir / "prompt.md").read_text()
    rubric = "\n".join(f"- {it['id']}: {it['check'].strip()}"
                       + (" [final answer only]" if it.get("scope") == "answer" else "")
                       for it in items)
    msg = (f"# Task prompt\n\n{prompt}\n\n# Rubric sentences\n\n{rubric}\n\n"
           f"# Transcript\n\n{(run / 'transcript.md').read_text()}\n\n"
           "Return a verdict for every rubric sentence, by id.")
    cwd = Path.home() / ".cache" / "braina-bench" / "judge"
    cwd.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json",
                        "--tools", "", "--setting-sources", "", "--strict-mcp-config",
                        "--system-prompt", JUDGE_SYSTEM, "--json-schema", json.dumps(SCHEMA)],
                       input=msg, capture_output=True, text=True, cwd=cwd, timeout=900)
    out = json.loads(r.stdout)
    verdicts = out.get("structured_output") or json.loads(out["result"])
    got = {v["id"]: v for v in verdicts["items"]}
    missing = [it["id"] for it in items if it["id"] not in got]
    if missing:
        raise RuntimeError(f"judge skipped {missing}")
    return got, out.get("total_cost_usd", 0)


def grade(run, model, force):
    out = run / "grades.json"
    if out.exists() and not force:
        return json.loads(out.read_text())
    meta = json.loads((run / "meta.json").read_text())
    case_dir = BENCH / "cases" / meta["case"]
    case = yaml.safe_load((case_dir / "case.yaml").read_text())
    items = yaml.safe_load((case_dir / "rubric.yaml").read_text())["items"]
    checks = [it for it in items if "check" in it]
    verdicts, cost = {}, 0
    for attempt in range(3 if checks else 0):  # the judge sometimes skips an item
        try:
            verdicts, cost = judge(run, case_dir, checks, model)
            break
        except RuntimeError:
            if attempt == 2:
                raise
    res = []
    for it in items:
        if "exec" in it:
            ok, why = grade_exec(it, case, run / "work")
        else:
            ok, why = verdicts[it["id"]]["pass"], verdicts[it["id"]]["why"]
        res.append({"id": it["id"], "layer": it["layer"], "weight": it["weight"],
                    "kind": "exec" if "exec" in it else "check", "pass": bool(ok), "why": why})
    crit = [r["pass"] for r in res if r["weight"] == "critical"]
    g = {"case": case["id"], "level": case["level"], "base": case["base"],
         "model": meta["model"], "agent": meta["agent"], "judge": model,
         "judge_cost_usd": cost, "success": all(crit),
         "critical": [sum(crit), len(crit)],
         "score": sum(WEIGHT[r["weight"]] for r in res if r["pass"]) /
                  sum(WEIGHT[r["weight"]] for r in res),
         "items": res}
    out.write_text(json.dumps(g, indent=1))
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--judge", default="claude-opus-5-5")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    for run in a.runs:
        try:
            g = grade(run.resolve(), a.judge, a.force)
            print(f"{run}: {'PASS' if g['success'] else 'fail'} critical "
                  f"{g['critical'][0]}/{g['critical'][1]} score {g['score']:.2f}")
        except Exception as err:
            print(f"{run}: ERROR {err}", file=sys.stderr)


if __name__ == "__main__":
    main()
