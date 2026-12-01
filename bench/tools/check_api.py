# /// script
# requires-python = ">=3.10"
# dependencies = ["frites==0.4.6", "hoi==0.0.7", "statsmodels", "scipy", "numpy"]
# ///
"""Resolve library calls and argument names used by the rubrics.

Reads JSON {call: [arg, ...]} on stdin, prints JSON {call: error-or-null}.
For classes, arguments may belong to __init__ or to fit().
"""
import importlib
import inspect
import json
import sys


def resolve(path):
    """Prefer attributes over submodules (frites.conn.conn_covgc is both)."""
    parts = path.split(".")
    obj = importlib.import_module(parts[0])
    for i, p in enumerate(parts[1:], start=2):
        obj = getattr(obj, p) if hasattr(obj, p) else importlib.import_module(".".join(parts[:i]))
    return obj


def params(obj):
    names = set()
    targets = [obj.__init__, getattr(obj, "fit", None)] if inspect.isclass(obj) else [obj]
    for t in targets:
        if t is None:
            continue
        sig = inspect.signature(t)
        names |= {n for n in sig.parameters if n != "self"}
        for p in sig.parameters.values():
            if p.kind != p.VAR_KEYWORD:
                continue
            if p.name == "kw_links":      # Frites forwards these to conn_links
                from frites.conn import conn_links
                names |= set(inspect.signature(conn_links).parameters)
            else:
                names.add("**")
    return names


req = json.load(sys.stdin)
out = {}
for call, args in req.items():
    try:
        obj = resolve(call)
        known = params(obj)
        bad = [a for a in args if a not in known and "**" not in known]
        out[call] = f"unknown argument(s) {bad}; known: {sorted(known)}" if bad else None
    except Exception as e:
        out[call] = f"cannot resolve: {type(e).__name__}: {e}"
print(json.dumps(out))
