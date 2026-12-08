# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Build bench data and references, then validate every case.

    uv run bench/tools/build.py [--fast] [--base NAME] [--validate-only]
"""
import argparse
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
COMPARES = {"allclose", "sign", "argmax", "corr"}
CASE_KEYS = {"id", "title", "base", "level", "source", "max_turns", "inputs", "expected"}
ITEM_KEYS = {"id", "layer", "weight", "check", "exec", "scope"}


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


def validate(case_dirs, built):
    errs, ids = [], {}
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
        used = {it["exec"].get("expected") for it in items if isinstance(it.get("exec"), dict)}
        for f in set(case["expected"]) - used:
            errs.append(f"{name}: expected {f} is not used by any exec item")
        seen = set()
        for i, it in enumerate(items):
            p = f"{name}:{it.get('id', i)}"
            if it.get("id") in seen:
                errs.append(f"{p}: duplicate item id")
            seen.add(it.get("id"))
            if it.get("layer") not in LAYERS or it.get("weight") not in WEIGHTS:
                errs.append(f"{p}: needs a valid layer and weight")
            if set(it) - ITEM_KEYS:
                errs.append(f"{p}: unknown keys {sorted(set(it) - ITEM_KEYS)}")
            if ("check" in it) == ("exec" in it):
                errs.append(f"{p}: needs exactly one of check (text) or exec")
            elif "check" in it and not (isinstance(it["check"], str) and it["check"].strip()):
                errs.append(f"{p}: check must be a sentence")
            elif "exec" in it:
                ex = it["exec"]
                if not isinstance(ex, dict) or not {"expected", "produced", "compare"} <= set(ex) \
                        or ex["compare"] not in COMPARES:
                    errs.append(f"{p}: exec needs expected, produced and a compare in {sorted(COMPARES)}")
                elif ex["expected"] not in case["expected"]:
                    errs.append(f"{p}: exec expected file {ex['expected']} not listed in case.yaml")
            if it.get("scope", "answer") != "answer":
                errs.append(f"{p}: scope can only be 'answer'")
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
