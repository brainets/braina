"""Shared helpers for bench data generators and reference scripts.

Every base script is run as ``uv run <script> --out <dir>`` (make_data) or
``uv run <script> --data <dir> --out <dir>`` (reference). ``BENCH_FAST=1``
lowers permutation counts so the whole bench can be validated quickly; the
deterministic outputs (effects, connectivity values) do not depend on it.
"""
import argparse
import os
from pathlib import Path


def parse_args(need_data=False):
    p = argparse.ArgumentParser()
    if need_data:
        p.add_argument("--data", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    return a


def n_perm(full):
    """Permutation count: ``full`` normally, a small number in fast mode."""
    return int(os.environ.get("BENCH_NPERM", 100)) if os.environ.get("BENCH_FAST") else full


def check(cond, msg):
    """Oracle sanity check: the reference must recover the planted effect."""
    if not cond:
        raise AssertionError(f"reference sanity check failed: {msg}")
    print(f"  ok  {msg}")
