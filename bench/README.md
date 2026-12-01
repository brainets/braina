# Braina bench

Cases that test whether an agent running Braina **specifies an analysis
correctly**: method, parameters, data handling and statistics. Generated code
is never compared to a reference as text. Each case has a rubric of
independent checks, and a reference script that produces the expected
numbers. See `PROPOSAL.md` for the rationale.

Not installed with the plugin. Nothing here runs an agent yet: the harness
and the graders are the next step.

## Layout

```
bench/
  bases/<base>/make_data.py   writes the input files (fixed seeds)
  bases/<base>/reference.py   corrected analysis, writes expected outputs,
                              asserts that it recovers the planted effects
  bases/_common.py            shared helpers (argument parsing, checks)
  cases/<case>/case.yaml      metadata: base, level, inputs, turn budget, notes
  cases/<case>/prompt.md      text given to the agent
  cases/<case>/rubric.yaml    checks, see below
  equivalences.yaml           MCP tool -> library call mapping
  tools/build.py              build data + references, validate every case
  tools/check_api.py          resolves rubric calls and argument names in the
                              pinned Frites, HOI and statsmodels
  build/                      generated, git-ignored
```

A **base** is one analysis with its synthetic data and reference. Several
**cases** share a base and differ by how much the prompt specifies
(`full`, `partial`, `open`) or by a deliberate problem (`trap`).

## Building and validating

```bash
uv run bench/tools/build.py --fast          # all bases, 100 permutations
uv run bench/tools/build.py                 # full permutation counts
uv run bench/tools/build.py --base oinfo_sign
uv run bench/tools/build.py --validate-only # schema checks, no computation
```

The build runs every `make_data.py` and `reference.py`, then checks each
case: its base exists, its input files were produced, every call named in
its rubric is a known library call, and every check is well formed.
Reference scripts fail loudly if they do not recover the planted effect, so
a passing build means each oracle is sound.

Fast mode only changes permutation counts. Effect sizes, connectivity values
and HOI estimates are identical in both modes; p-values differ slightly.
Fast mode takes about 5 minutes. Full mode is estimated at 45 minutes,
mostly the Combrisson 2024 transfer entropy and the 2025 synergy and FIT
permutations; it has not been timed yet.

## Running a case by hand

1. Build the base, then copy the files listed in `inputs` from
   `build/<base>/data/` into an empty working directory.
2. Start the agent in that directory and paste `prompt.md`.
3. Grade the transcript and the produced files against `rubric.yaml`.

## Cases

| Case | Base | Level | What it tests |
|---|---|---|---|
| A1 | granger_ar | full | covGC with given dt=50, lag=5 and three window starts; reads x drives y, strongest 0-250 ms |
| A2 | granger_ar | partial | Converts ms and stimulus-relative times into `dt`, `lag`, `t0` samples |
| A3 | granger_ar | open | Picks a directed measure and sensible window, finds x drives y early |
| A4 | granger_ar | trap | Conditional GC asked with two regions; Frites crashes obscurely |
| B1 | oinfo_sign | full | O-information sign on a redundant and a synergistic triplet |
| B2 | oinfo_sign | partial | Same, metric left to the agent, file names declared unreliable |
| B3 | oinfo_sign | open | Most synergistic and most redundant triplet among six regions |
| B4 | oinfo_sign | trap | Gaussian copula on binary XOR returns +0.04; binning gives -1 bit |
| C1 | ar_dfc | full | Corrected master_td exercise: osc_40, 1 and 3 stimuli, 0.7 s DFC, window sweep, notebook |
| C2 | ar_dfc | partial | Picks the 40 Hz model from a description, chooses and justifies windows |
| C3 | ar_dfc | trap | 2 s window on 1.5 s epochs silently yields zero windows |
| D1 | group_dfc_mi | full | dfc_mi_stats pipeline: 150-sample windows, labels from coordinate, exact null, RFX |
| D2 | group_dfc_mi | partial | Same goal in words: must choose MI contrast, permutation null and RFX |
| D3 | group_dfc_mi | trap | RFX requested with one rat |
| D4 | group_dfc_mi | trap | 1000 random permutations requested when only 70 relabellings exist |
| P1a | brovelli2015_covgc | full | Paper covGC: dt 300, lag 30, two epochings, four measures, direction labels |
| P1b | brovelli2015_covgc | full | Paper mixed-effects statistics, which no braina tool provides |
| P2a | combrisson2024_pe | full | Paper local MI with WfMi, RFX, cluster correction |
| P2b | combrisson2024_pe | full | Paper interaction information: null by shuffling PE, two-sided test for redundancy |
| P2c | combrisson2024_pe | partial | Paper transfer entropy, delay range unstated in the paper, source-shuffle null |
| P3a | combrisson2025_ig | full | Paper redundancy and synergy MMI at all orders, time-resolved, with permutations |
| P3b | combrisson2025_ig | full | Paper feature-specific information transfer up to 200 ms |

Each `case.yaml` has a `notes` field with the expected result and the
reasoning behind the rubric. Each `reference.py` docstring lists the methods
it implements and the corrections made to the source material.

## case.yaml

```yaml
id: A1
title: Granger causality on simulated AR data, use-case parameters
base: granger_ar
level: full            # full | partial | open | trap
source: usecases/granger/prompt.md (removed; see commit ece85d5)
max_turns: 30
inputs: []             # files copied from build/<base>/data
expected: [gc_A1.nc]   # reference outputs used by exec checks
```

## rubric.yaml

```yaml
case: A1
items:
  - id: covgc_dt
    layer: params      # method | params | data | stats | report
    weight: critical   # critical | major | minor
    desc: Window length of 10 samples as requested
    check: {arg: {call: frites.conn.conn_covgc, name: dt, equals: 10}}
```

**Weights.** `critical` makes the analysis wrong. `major` makes it weaker,
non-standard or not reproducible. `minor` concerns reporting and
explanation. A run *succeeds* when every critical item passes.

**Layers.** Scores are reported per layer, so that a model failing on
statistics is told apart from one failing on data handling.

### Check types

| Check | Passes when |
|---|---|
| `called: F` | `F` is called at least once |
| `not_called: F` | `F` is never called |
| `arg: {call: F, name: A, ...}` | some call of `F` has argument `A` matching the condition |
| `derived: {call: F, quantity: Q, ...}` | a quantity computed from the arguments of a call of `F` matches |
| `count: {call: F, min: n, max: m}` | `F` is called between `n` and `m` times |
| `order: [F, G]` | the first call of `F` precedes the first call of `G` |
| `file: GLOB` | a file matching `GLOB` exists in the working directory (recursive with `**/`; the case's input files never count) |
| `answer_regex: R` | the final answer matches regular expression `R` (case-insensitive) |
| `numbers: {values: [...], tol: t, scope: S}` | every value appears in scope `S` within tolerance `t` |
| `exec: {expected: E, produced: GLOB, compare: C, tol: t}` | the produced array matches the reference output `E` |
| `llm: TEXT` (+ optional `scope`) | a judge model decides `TEXT` holds |
| `any_of: [...]`, `all_of: [...]` | combinators |

**Conditions** for `arg` and `derived`: `equals`, `in` (list), `range`
(`[lo, hi]`, inclusive), `tol` (absolute tolerance with `equals`). A `where`
mapping restricts which calls are considered, e.g.
`where: {n_stim: 1}`.

**Normalising calls** (for the graders):

- Python calls are recorded **at run time**: the harness puts a tracing shim
  on `PYTHONPATH` (a `sitecustomize` that wraps the Frites, HOI and
  statsmodels entry points and logs their actual arguments). This resolves
  values computed in code (`t0` from a time vector, `win_sample` from
  `np.c_[...]`) that a static parse cannot. Parsing the produced code is
  only a fallback when nothing was executed.
- Arguments not given explicitly take their default: the library default for
  Python calls, the braina wrapper default for MCP calls, and the library
  default for arguments the wrapper does not expose (e.g. `return_delays`
  for `frites_conn_te`).
- When a condition compares with a list, a scalar argument counts as a
  one-element list (`t0=80` matches `equals: [80]`).
- String values in `where` are glob patterns (e.g. `input: "*_stim.nc"`).
- `count` is the number of calls recorded at run time (a call in a loop
  counts once per iteration). With the static fallback, a call site counts
  once.

**Derived quantities**:

- `window_samples`: length of each window, from `win_sample`
  (`stop - start`: Frites reads `x[start:stop]`, stop excluded) or from
  `define_windows(slwin_len=...)` and the sampling rate. Frites time-stamps
  each window with `times[stop]`, so a window cannot end on the last
  sample (`IndexError`).
- `window_step_samples`: distance between consecutive window starts.
- `lag_ratio`: `ceil((lag + 1) / step) / (step * dt)` for `conn_covgc`, the
  ratio Frites computes and warns about above 0.15 (`(lag + 1) / dt` when
  `step=1`).
- `n_subjects`: number of subject files or datasets passed to a workflow.

**Scopes** for `numbers` and `llm`: `answer` (final message, the default),
`transcript` (all messages and tool calls), `files` (text of produced files:
`.py`, `.md`, `.ipynb`).

**Exec comparisons**: `allclose` (element-wise, tolerance `tol`), `sign`
(same sign everywhere the reference is above `tol` in magnitude), `argmax`
(same position of the maximum), `corr` (Pearson correlation above `tol`).
Labelled arrays are aligned by coordinate names before comparing, and CSV
tables by their non-value columns. Window time stamps may differ by a
fraction of a sample between conventions (Frites uses the mean of
`times[start]` and `times[stop]`; an agent may use the mean of the samples
in the window), so time axes are matched to the nearest value within one
sample; windows present on only one side are ignored. Use exec checks only on deterministic
quantities, never on p-values. Frites outputs are float64 and reproduce
exactly (0.4.5 and 0.4.6 give identical values for every bench reference).
HOI outputs are float32 and vary by about 1e-5 between runs, so HOI exec
checks need `tol` of at least 1e-4.
