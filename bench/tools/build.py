# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Build bench data and references, then validate every case.

    uv run bench/tools/build.py [--fast] [--base NAME] [--validate-only]
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import yaml

BENCH = Path(__file__).resolve().parents[1]
BUILD = BENCH / "build"
LEVELS = {"full", "partial", "open", "trap"}
LAYERS = {"method", "params", "data", "stats", "report"}
WEIGHTS = {"critical", "major", "minor"}
QUANTITIES = {"window_samples", "window_step_samples", "lag_ratio", "n_subjects"}
SCOPES = {"answer", "transcript", "files"}
COMPARES = {"allclose", "sign", "argmax", "corr"}
CONDS = {"equals", "in", "range", "tol"}
CASE_KEYS = {"id", "title", "base", "level", "source", "max_turns", "inputs", "expected"}
# Python-only calls (no MCP equivalent) that rubrics may name
EXTRA_CALLS = {
    "frites.conn.define_windows", "frites.estimator.GCMIEstimator",
    "frites.core.gcmi_model_nd_cd", "frites.core.gcmi_model_1d_cd",
    "statsmodels.formula.api.mixedlm",
    "statsmodels.regression.mixed_linear_model.MixedLM",
    "statsmodels.stats.multitest.multipletests",
    "statsmodels.stats.multitest.fdrcorrection",
    "scipy.stats.false_discovery_control",
}


def run(script, *args, env=None):
    t = time.time()
    r = subprocess.run(["uv", "run", "-q", str(script), *map(str, args)], env=env,
                       capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines()
             if l.strip().startswith(("ok", "wrote")) or "rror" in l]
    status = "OK " if r.returncode == 0 else "FAIL"
    print(f"  [{status}] {script.relative_to(BENCH)} ({time.time() - t:.0f} s)")
    if r.returncode:
        print("\n".join("        " + l for l in (r.stdout + r.stderr).splitlines()[-15:]))
    else:
        print("\n".join("        " + l.strip() for l in lines))
    return r.returncode == 0


def build(bases, fast):
    env = dict(os.environ, **({"BENCH_FAST": "1"} if fast else {}))
    ok = True
    for b in bases:
        print(f"base {b.name}")
        data, exp = BUILD / b.name / "data", BUILD / b.name / "expected"
        ok &= run(b / "make_data.py", "--out", data, env=env) and \
            run(b / "reference.py", "--data", data, "--out", exp, env=env)
    return ok


def walk_checks(chk, path, errs, calls):
    """Validate one check (recursively) and collect {call: {args}}."""
    if not isinstance(chk, dict) or len(chk) not in (1, 2):
        errs.append(f"{path}: a check is a mapping with one key"); return
    if "llm" in chk:
        if not isinstance(chk["llm"], str) or not set(chk) <= {"llm", "scope"} \
                or chk.get("scope", "answer") not in SCOPES:
            errs.append(f"{path}: bad llm check")
        return
    if len(chk) != 1:
        errs.append(f"{path}: only llm checks take a second key"); return
    (kind, val), = chk.items()
    if kind in ("any_of", "all_of"):
        if not isinstance(val, list) or len(val) < 2:
            errs.append(f"{path}: {kind} needs a list of at least two checks")
        for i, c in enumerate(val or []):
            walk_checks(c, f"{path}.{kind}[{i}]", errs, calls)
    elif kind in ("called", "not_called"):
        calls.setdefault(val, set())
    elif kind in ("arg", "derived"):
        need = {"call", "name"} if kind == "arg" else {"call", "quantity"}
        if not isinstance(val, dict) or not need <= set(val):
            errs.append(f"{path}: {kind} needs {sorted(need)}"); return
        cond = set(val) - need - {"where"}
        if not cond or not cond <= CONDS or ("tol" in cond and "equals" not in cond):
            errs.append(f"{path}: {kind} needs a condition from {sorted(CONDS)} (tol only with equals)")
        if kind == "derived" and val["quantity"] not in QUANTITIES:
            errs.append(f"{path}: unknown quantity {val['quantity']}")
        args = calls.setdefault(val["call"], set())
        if kind == "arg":
            args.add(val["name"])
        args.update(val.get("where", {}))
    elif kind == "count":
        if not isinstance(val, dict) or "call" not in val or not ({"min", "max"} & set(val)):
            errs.append(f"{path}: count needs call and min and/or max")
        else:
            calls.setdefault(val["call"], set())
    elif kind == "order":
        if not isinstance(val, list) or len(val) != 2:
            errs.append(f"{path}: order needs two calls")
        for c in val or []:
            calls.setdefault(c, set())
    elif kind == "file":
        if not isinstance(val, str):
            errs.append(f"{path}: file needs a glob")
    elif kind == "answer_regex":
        if not isinstance(val, str):
            errs.append(f"{path}: answer_regex needs a string")
    elif kind == "numbers":
        if not isinstance(val, dict) or "values" not in val or val.get("scope", "answer") not in SCOPES:
            errs.append(f"{path}: numbers needs values (and an optional valid scope)")
    elif kind == "exec":
        if not isinstance(val, dict) or not {"expected", "produced", "compare"} <= set(val) \
                or val["compare"] not in COMPARES:
            errs.append(f"{path}: exec needs expected, produced and a compare in {sorted(COMPARES)}")
    else:
        errs.append(f"{path}: unknown check type {kind}")


def validate(case_dirs, built):
    equiv = yaml.safe_load((BENCH / "equivalences.yaml").read_text())
    known = {v["call"] for v in equiv.values()} | EXTRA_CALLS
    errs, all_calls, ids = [], {}, {}
    for d in case_dirs:
        name = d.name
        for f in ("case.yaml", "prompt.md", "rubric.yaml"):
            if not (d / f).exists():
                errs.append(f"{name}: missing {f}")
        if errs and errs[-1].startswith(name):
            continue
        case = yaml.safe_load((d / "case.yaml").read_text())
        rub = yaml.safe_load((d / "rubric.yaml").read_text())
        miss = CASE_KEYS - set(case)
        if miss:
            errs.append(f"{name}: case.yaml lacks {sorted(miss)}")
            continue
        if case["id"] in ids:
            errs.append(f"{name}: duplicate id {case['id']} (also {ids[case['id']]})")
        ids[case["id"]] = name
        if rub.get("case") != case["id"]:
            errs.append(f"{name}: rubric case {rub.get('case')} != {case['id']}")
        if case["level"] not in LEVELS:
            errs.append(f"{name}: bad level {case['level']}")
        base = BENCH / "bases" / case["base"]
        if not (base / "make_data.py").exists() or not (base / "reference.py").exists():
            errs.append(f"{name}: base {case['base']} incomplete")
        if built:
            for f in case["inputs"]:
                if not (BUILD / case["base"] / "data" / f).exists():
                    errs.append(f"{name}: input {f} not produced by make_data")
            for f in case["expected"]:
                if not (BUILD / case["base"] / "expected" / f).exists():
                    errs.append(f"{name}: expected {f} not produced by reference")
        if not (d / "prompt.md").read_text().strip():
            errs.append(f"{name}: empty prompt")
        items = rub.get("items") or []
        if not any(i.get("weight") == "critical" for i in items):
            errs.append(f"{name}: no critical item")
        seen = set()
        for i, it in enumerate(items):
            p = f"{name}:{it.get('id', i)}"
            if it.get("id") in seen:
                errs.append(f"{p}: duplicate item id")
            seen.add(it.get("id"))
            if it.get("layer") not in LAYERS or it.get("weight") not in WEIGHTS or not it.get("desc"):
                errs.append(f"{p}: needs a valid layer, weight and desc")
            calls = {}
            walk_checks(it.get("check"), p, errs, calls)
            for c, a in calls.items():
                if c not in known:
                    errs.append(f"{p}: unknown call {c} (add it to equivalences.yaml or EXTRA_CALLS)")
                all_calls.setdefault(c, set()).update(a)
            if "exec" in json.dumps(it.get("check")):
                ex = it["check"].get("exec") or {}
                if ex and ex.get("expected") not in case["expected"]:
                    errs.append(f"{p}: exec expected file {ex.get('expected')} not listed in case.yaml")
    # resolve library calls and argument names against the pinned libraries
    lib = {c: sorted(a - {"input", "y", "output", "perms"}) for c, a in all_calls.items()
           if not c.startswith("braina.")}
    r = subprocess.run(["uv", "run", "-q", str(BENCH / "tools" / "check_api.py")],
                       input=json.dumps(lib), capture_output=True, text=True)
    if r.returncode:
        errs.append("check_api failed: " + r.stderr[-500:])
    else:
        for c, e in json.loads(r.stdout.strip().splitlines()[-1]).items():
            if e:
                errs.append(f"api {c}: {e}")
    return errs, len(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="100 permutations instead of 1000")
    ap.add_argument("--base", action="append", help="only these bases (repeatable)")
    ap.add_argument("--validate-only", action="store_true")
    a = ap.parse_args()
    bases = sorted(p for p in (BENCH / "bases").iterdir() if p.is_dir() and not p.name.startswith("_"))
    if a.base:
        bases = [b for b in bases if b.name in a.base]
    ok = True
    if not a.validate_only:
        ok = build(bases, a.fast)
    cases = sorted(p for p in (BENCH / "cases").iterdir() if p.is_dir())
    if a.base:
        cases = [c for c in cases if yaml.safe_load((c / "case.yaml").read_text())["base"] in a.base]
    built = all((BUILD / b.name / "expected").exists() for b in bases)
    errs, n = validate(cases, built)
    print(f"\nvalidated {n} cases" + ("" if built else " (inputs not checked: run a build first)"))
    for e in errs:
        print("  ERROR", e)
    sys.exit(0 if ok and not errs else 1)


if __name__ == "__main__":
    main()
