# Braina bench

Cases that test whether an agent running Braina **specifies an analysis
correctly**: method, parameters, data handling and statistics. Generated code
is never compared to a reference as text. Each case has a rubric of
independent checks, and a reference script that produces the expected
numbers. See `PROPOSAL.md` for the rationale.

Not installed with the plugin. `tools/run_case.sh` runs a case with OpenCode
for open models (Blablador, Albert) or with Claude Code;
`tools/grade.py` grades it with a judge model reading `transcript.md` plus
array comparisons; `tools/report.py` makes tables and figures.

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
  tools/build.py              build data + references, validate every case
  tools/run_case.sh           run one case headless (Claude Code or OpenCode)
  tools/transcript.py         transcript.jsonl -> transcript.md for the judge
  tools/grade.py              rubric grades -> grades.json per run
  tools/report.py             tables and figures over graded runs
  tools/compile_report.py     report.md + figures -> one report.html and report.pdf
  build/                      generated, git-ignored
  results/<label>/<case>/     transcripts, work dirs and grades, git-ignored
  reports/<date>/             report (md, html, pdf), tables and figures of a full run (tracked)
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
case: its base exists, its input and expected files were produced, and
every rubric item is well formed.
Reference scripts fail loudly if they do not recover the planted effect, so
a passing build means each oracle is sound.

Fast mode only changes permutation counts. Effect sizes, connectivity values
and HOI estimates are identical in both modes; p-values differ slightly.
Fast mode takes about 5 minutes. Full mode is estimated at 45 minutes,
mostly the Combrisson 2024 transfer entropy and the 2025 synergy and FIT
permutations; it has not been timed yet.

## Running a case

```bash
bench/tools/run_case.sh bench/cases/B1_oinfo_full [label] [model]
bench/tools/run_case.sh bench/cases/B1_oinfo_full my-run blablador/alias-large
ls bench/cases | xargs -P 5 -I{} bench/tools/run_case.sh bench/cases/{} my-run
```

**Roles.** Open models are ranked, all in OpenCode with the same settings,
so differences between them come from the models. Claude Code is not ranked:
its harness differs, so a gap with OpenCode would mix model and harness. It
is the *solvability check*: Claude Code with braina has solved every case,
which shows the cases can be solved with braina's tools and that rubrics and
references are sound. Rerun it on a case after changing its rubric or
reference.

**With and without braina.** Within Claude Code, `BENCH_PLUGIN=off` runs a
case without the braina plugin (no braina tools or skills), so the plugin's
value is measured with the model and harness held fixed. The research-desk
plugin is off in both arms. `BENCH_PYENV=<venv>` puts one Python environment
first on `PATH` for both arms, so the run without braina has Frites, HOI and
statsmodels and is not judged on installing them:

```bash
uv venv --python 3.12 ~/.cache/braina-bench/pyenv
VIRTUAL_ENV=~/.cache/braina-bench/pyenv uv pip install pip "frites>=0.4.5" hoi \
  numpy xarray pandas netcdf4 h5netcdf scipy mne matplotlib statsmodels
BENCH_PLUGIN=off BENCH_PYENV=~/.cache/braina-bench/pyenv \
  bench/tools/run_case.sh bench/cases/B1_oinfo_full no-braina
```

A Claude model id (default `claude-opus-5-5`) runs Claude Code.
`provider/model` runs OpenCode, used for open models: Blablador
through the `opencode-blablador` plugin, Albert as an OpenAI-compatible
provider in `~/.config/opencode/opencode.json` (`opencode models` lists
both).

Two provider pitfalls, both seen in the first full run:

- **Image input.** OpenCode's read tool returns a PNG as an image. A
  text-only model then gets a 400 error and the run ends. Declare each
  model's inputs in the provider config, `"capabilities": {"input":
  ["text"]}` (or `["text", "image"]`); the model is then told it cannot see
  the image. The Blablador plugin does this itself; for Albert, DeepSeek
  V4 Flash and gpt-oss-120b are text-only.
- **Albert daily quotas** are per model and count cached prompt tokens:
  about 1.3-2.5 M tokens a day for Gemma 4, gpt-oss and Ministral, which is
  15-20 bench runs; DeepSeek has none. `GET /v1/me` lists the limits and
  `GET /v1/me/usage?start_time=..&end_time=..` the day's use. A run that
  hits the quota ends with status `error: Token limit per day exceeded.`
  and must be rerun.

The agent works in `~/.cache/braina-bench/<label>/<case>/work` (override
with `BENCH_RUN_ROOT`), outside the repo, so it never reads braina's
`CLAUDE.md`. It gets the case's `inputs` and the prompt plus one fixed
sentence asking it to keep all its files in that folder. Both agents get
the braina MCP server and the five braina skills; Claude Code through the
installed plugin, OpenCode through a generated `.opencode/opencode.json`
(MCP tools exposed directly, other skills denied, `steps` = `max_turns`).

Results go to `bench/results/<label>/<case>/`:

| File | Content |
|---|---|
| `transcript.jsonl` | raw stream (Claude stream-json or OpenCode NDJSON) |
| `transcript.md` | readable log for the judge: run facts, final answer, every message and tool call, files written (`tools/transcript.py`) |
| `meta.json` | agent, model, exit code, wall time, plugin commit |
| `work/` | copy of the working folder |

Claude Code reports cost (`total_cost_usd` of the last result event, which
is cumulative) and turns; OpenCode reports steps and tokens. Use the
reported duration rather than wall time: a background command left by the
agent can keep the process alive after the answer.

## Cases

| Case | Base | Level | What it tests |
|---|---|---|---|
| A1 | granger_ar | full | covGC with given dt=50, lag=5 and three window starts; reads x drives y, strongest 0-250 ms |
| A2 | granger_ar | partial | Converts ms and stimulus-relative times into `dt`, `lag`, `t0` samples |
| A3 | granger_ar | open | Picks a directed measure and sensible window, finds x drives y throughout; early peak is evoked |
| A4 | granger_ar | trap | Conditional GC asked with two regions; Frites crashes obscurely |
| B1 | oinfo_sign | full | O-information sign on a redundant and a synergistic triplet |
| B2 | oinfo_sign | partial | Same, metric left to the agent, file names declared unreliable |
| B3 | oinfo_sign | open | Most synergistic and most redundant triplet among six regions |
| B4 | oinfo_sign | trap | Gaussian copula on binary XOR returns +0.04; binning gives -1 bit |
| C1 | ar_dfc | full | Corrected master_td exercise: osc_40, 1 and 3 stimuli, 0.7 s DFC, window sweep, notebook; notices zero-lag DFC is flat |
| C2 | ar_dfc | partial | Picks the 40 Hz model from a description, chooses and justifies windows; notices zero-lag DFC is flat |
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
expected: [gc_A1.nc]   # reference outputs compared by exec items (each must be used)
```

## rubric.yaml

```yaml
case: A1
items:
  - id: covgc_params
    layer: params        # method | params | data | stats | report
    weight: critical     # critical | major | minor
    check: Calls `conn_covgc` (MCP `frites_conn_covgc`) with dt = 50, lag = 5
      and t0 = [100, 150, 200].
  - id: direction
    layer: report
    weight: critical
    check: Concludes that x drives y (x->y larger than y->x), not the reverse.
    scope: answer
  - id: gc_values
    layer: data
    weight: major
    exec: {expected: gc_A1.nc, produced: gc_result.nc, compare: allclose, tol: 1e-06}
```

Each item has either a `check`, a sentence a judge decides is true or
false, or an `exec`, an array comparison done by a script.

**Weights.** `critical` makes the analysis wrong. `major` makes it weaker,
non-standard or not reproducible. `minor` concerns reporting and
explanation. A run *succeeds* when every critical item passes.

**Layers.** Scores are reported per layer, so that a model failing on
statistics is told apart from one failing on data handling.

### Judging `check` items

One fixed judge model grades every candidate, and never its own model's
runs. `tools/grade.py` makes one judge call per run (`claude -p`, no tools,
default `claude-opus-5-5`): the prompt, every `check` sentence and the whole
`transcript.md` (every tool call with its arguments, every command, the
files the agent wrote, the final answer). For each item the judge returns
pass or fail with one line of evidence. An item with `scope: answer` must
hold in the final answer: claims about the result must be in what the
user reads.

```bash
uv run bench/tools/grade.py bench/results/<label>/*/     # writes grades.json, skips graded runs
uv run bench/tools/report.py OUT_DIR bench/results/<label> [...]
```

Conventions the judge applies:

- A library call and its braina MCP tool are the same call, as written in
  the sentence (`conn_covgc` (MCP `frites_conn_covgc`)). Arguments not
  given take their default: the braina wrapper default
  (`plugin/mcp/braina_mcp.py`) for MCP calls, the library default otherwise.
- "Calls F with A = v" passes when some call that ran without error has
  that value. A scalar matches a one-element list.
- Window lengths are `stop - start`: Frites reads `x[start:stop]`.

### `exec` items

`expected` is a file written by `reference.py` and listed in `case.yaml`;
`produced` a glob over the agent's files. Comparisons: `allclose`
(largest absolute difference at most `tol` times the reference's largest
magnitude), `sign` (same sign wherever the reference
exceeds `tol` in magnitude), `argmax` (same position of the maximum), `corr`
(Pearson correlation above `tol`).

Before comparing, labelled arrays are aligned by coordinates:

- dimension names `roi`, `pairs` and `multiplets` are treated as the same;
- undirected pair labels match in either order (`IL-PL` = `PL-IL`), directed
  labels (`A->B`) match exactly;
- time axes match to the nearest value within one sample (window time
  stamps differ by a fraction of a sample between conventions), and windows
  present on one side only are ignored;
- CSV tables are joined on their non-value columns.

Use `exec` only on deterministic quantities, never on p-values. Frites
outputs are float64 and reproduce exactly (0.4.5 and 0.4.6 agree). HOI
outputs are float32 and vary by about 1e-5 between runs, so HOI items need
`tol` of at least 1e-4.
