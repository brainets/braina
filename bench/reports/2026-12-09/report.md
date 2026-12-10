# Braina bench: open models on Blablador and Albert

*Draft, 2026-12-09, updated 2026-12-10 (Appendix A: Claude Code with and without braina). 22 cases × 7 open models, one run each (154 runs), graded
automatically. Raw data: `runs.csv` (one row per run), `items.csv` (one row
per rubric item), `tables.md` (all tables).*

## Summary

- **The bench separates the models.** Cases solved (every critical item
  passed) range from 20/22 (Qwen3.8 via `alias-code`, Blablador) to 2/22 (Ministral 3 8B,
  Albert). The three Blablador pilot cases had not shown this.
- **Two tiers.** Qwen3.8 (`alias-code`, 20/22) and DeepSeek V4 Flash (16/22) solve most
  cases, including the reproductions of the published analyses. Kimi K3 and
  Mistral Large solve 13 each, but stop on 5 of the heaviest cases at the 1 h
  cap. Gemma 4 31B (10), gpt-oss-120b (8) and Ministral 3 8B (2) fail mostly
  on method, statistics and reporting.
- **Statistics is the weakest layer.** For the five models below the top two,
  0–73 % of statistics items pass, always fewer than their method items
  (Fig. 3).
- **Traps catch real problems.** No model notices that 8 trials allow only 70
  distinct relabellings (D4, 0/7). Two of seven notice that the Gaussian
  copula cannot estimate O-information on binary data (B4). Six of seven stop
  at a DFC window longer than the epoch (C3).
- **Speed and cost differ by an order of magnitude.** Albert models answer in
  a median of 1–6 min per case; Kimi K3 and Mistral Large take 14–21 min, with
  up to 1 h and 0.9–1.9 M input tokens on a single run.
- **The automated judge looks reliable.** A blind re-judgment of 30 sampled
  items (15 passes, 15 failures) agreed with the judge on all 30 (see
  Limitations).

## Setup

- **Cases.** 22 cases on 7 bases with seeded synthetic data and a reference
  analysis. Levels: 10 *full* (the prompt specifies the analysis), 5
  *partial*, 2 *open* and 5 *traps* (the request has a hidden problem the
  agent should catch). Seven cases (P1a–P3b) reproduce analyses from Brovelli
  et al. 2015 and Combrisson et al. 2024, 2025.
- **Models.**
  - Blablador: `alias-code` (Qwen3.8, as identified in OpenCode's model
    list on 2026-12-10), `alias-kimi-k3-1m`, `alias-mistral-large`.
  - Albert: `deepseek-v4-flash-0731`, `gemma-4-31b-it`, `gpt-oss-120b`,
    `ministral-3-8b-instruct-2512`.
- **Harness.** Every model runs in OpenCode 2.4.3 with the same configuration:
  - the braina MCP server, with each tool exposed as a direct call;
  - the five braina skills, and no other skill;
  - a step limit equal to the case's `max_turns` (30–50), and a 1 h timeout;
  - a work folder outside the repo, so the model never reads braina's
    `CLAUDE.md`.
- **Grading.** Rubric items are weighted critical (3), major (2) and minor (1).
  - *Check* items are sentences that a judge decides true or false. The judge
    is Claude Opus 5.5 with no tools, one call per run, reading the whole
    transcript.
  - *Exec* items compare an output file with the reference array or table.
  - A case is **solved** when every critical item passes. The **score** is the
    weighted share of items passed.
- **Only open models are ranked.** All seven ran in the same harness, so
  differences between them come from the models. Claude Code with braina is
  not ranked: its harness differs, so a gap between it and OpenCode would mix
  model and harness. It serves as a **solvability check** instead: Claude Code
  with Claude Opus 5.5 solved all 22 cases (2026-12-01 and 2026-12-08), which
  shows that every case can be solved with braina's tools and that the
  rubrics and references are sound.

## Results

![Every run](fig1_runs.png)

*Figure 1. Score of every run. ✓ means the case is solved, ✗ means at least
one critical item failed.*

### Per model

| model                        | provider   |   runs | solved   | critical items passed   |   mean score |   median time (min) |   runs ≥ 1 h |   median input tokens (k) |   no final answer |
|:-----------------------------|:-----------|-------:|:---------|:------------------------|-------------:|--------------------:|-------------:|--------------------------:|------------------:|
| Qwen3.8 (alias-code) | blablador  |     22 | 20/22    | 98%                     |         0.93 |                 5.9 |            0 |                       347 |                 0 |
| deepseek-v4-flash-0731       | albert     |     22 | 16/22    | 88%                     |         0.83 |                 5.8 |            0 |                        58 |                 0 |
| alias-kimi-k3-1m             | blablador  |     22 | 13/22    | 78%                     |         0.75 |                21.1 |            5 |                       477 |                 4 |
| alias-mistral-large          | blablador  |     22 | 13/22    | 65%                     |         0.66 |                14   |            5 |                       330 |                 5 |
| gemma-4-31b-it               | albert     |     22 | 10/22    | 59%                     |         0.55 |                 3.1 |            0 |                        55 |                 0 |
| gpt-oss-120b                 | albert     |     22 | 8/22     | 51%                     |         0.49 |                 0.7 |            0 |                        18 |                 0 |
| ministral-3-8b-instruct-2512 | albert     |     22 | 2/22     | 20%                     |         0.18 |                 1.5 |            0 |                        24 |                 6 |

*Critical items passed* is pooled over all runs. *No final answer* counts runs
that ended on the timeout, the step limit or a provider error.

![Levels](fig2_levels.png)

*Figure 2. Cases solved by level. Open cases (A3, B3) are easy for everyone;
the full and trap cases separate the models.*

![Layers](fig3_layers.png)

*Figure 3. Share of rubric items passed in each layer.*

### Why runs failed

For runs that ended with an answer, a failure is counted under the layer of its
first failing critical item, in the order method, params, data, stats,
report.

| model                        |   stopped: 1 h cap |   stopped: provider error |   stopped: step limit |   wrong method |   wrong params |   wrong data |   wrong stats |   wrong report |
|:-----------------------------|-------------------:|--------------------------:|----------------------:|---------------:|---------------:|-------------:|--------------:|---------------:|
| Qwen3.8 (alias-code) |                  0 |                         0 |                     0 |              0 |              0 |            0 |             1 |              1 |
| deepseek-v4-flash-0731       |                  0 |                         0 |                     5 |              0 |              0 |            0 |             0 |              1 |
| alias-kimi-k3-1m             |                  5 |                         0 |                     0 |              2 |              0 |            0 |             0 |              2 |
| alias-mistral-large          |                  5 |                         0 |                     0 |              1 |              0 |            2 |             1 |              0 |
| gemma-4-31b-it               |                  0 |                         0 |                     6 |              1 |              1 |            0 |             2 |              2 |
| gpt-oss-120b                 |                  0 |                         0 |                     0 |              8 |              1 |            1 |             3 |              1 |
| ministral-3-8b-instruct-2512 |                  0 |                         6 |                     0 |              8 |              2 |            0 |             3 |              1 |

- **Kimi K3 and Mistral Large** lose 5 runs each to the 1 h cap, mostly on the
  multi-subject reproductions (P2c, P3a and P3b for both, plus D2 and D4 for
  Kimi, P1b and P2b for Mistral). Both models loop
  over per-pair tool calls or read library source, where a vectorised script
  would do. When they finish, their answers are mostly right.
- **DeepSeek and Gemma** hit the step limit on 5 and 6 runs, mostly the
  group-statistics cases (D1–D4) and the Combrisson reproductions.
- **gpt-oss-120b** often writes a complete script and stops without running
  it: a median of 5 tool calls per run, and 6 runs with fewer than 3 (3 with
  none). The
  answer then describes what the script "will" compute, which the rubric
  counts as not calling the method (8 *wrong method*).
- **Ministral 3 8B** fails at the tool-call level. In 4 runs it emitted
  garbled function names, which the provider rejected. In 2 more, Albert's
  vLLM server refused the conversation ("last message is from the
  assistant").

### Tool use

| model                        |   median tool calls |   median braina MCP calls | runs with a braina call   | runs loading a skill   |
|:-----------------------------|--------------------:|--------------------------:|:--------------------------|:-----------------------|
| Qwen3.8 (alias-code) |                  27 |                         4 | 95%                       | 95%                    |
| deepseek-v4-flash-0731       |                  25 |                         5 | 95%                       | 82%                    |
| alias-kimi-k3-1m             |                  26 |                         8 | 95%                       | 100%                   |
| alias-mistral-large          |                  17 |                         4 | 95%                       | 36%                    |
| gemma-4-31b-it               |                  24 |                         3 | 100%                      | 9%                     |
| gpt-oss-120b                 |                   5 |                         3 | 68%                       | 0%                     |
| ministral-3-8b-instruct-2512 |                   8 |                         1 | 64%                       | 27%                    |

All models use the braina MCP tools. Loading the skills is uneven: Gemma
(9 % of runs) and gpt-oss (never) almost never load a skill, and their
parameter items pass less often (66 % and 55 %) than those of the models that
load skills in most runs (76–97 %). This is a correlation over seven models,
not evidence that the skills cause the difference.

### Hardest cases and items

| Case | Solved by | What it tests |
|---|---|---|
| D4 (trap) | 0/7 | 1000 random permutations requested with 8 trials (only 70 distinct relabellings) |
| P3a | 0/7 | redundancy and synergy at all orders (Combrisson 2025); most runs never reach a result |
| P2b, P2c | 1/7 | interaction information and transfer entropy (Combrisson 2024), group statistics |
| B4 (trap) | 2/7 | Gaussian-copula O-information on binary XOR data |
| P3b | 2/7 | FIT about information gain, null by shuffling |

Critical items failed most often (number of models failing):

| case   | item                 |   models failing |
|:-------|:---------------------|-----------------:|
| P3a    | synergistic_pair     |                7 |
| D4     | flags_distinct_perms |                7 |
| D4     | result               |                6 |
| P3a    | redundant_pair       |                6 |
| P2c    | null_source_shuffle  |                5 |
| P2b    | sign_convention      |                5 |
| P3b    | main_transfer        |                5 |
| P3b    | null_shuffle_ig      |                5 |
| B4     | synergy_verdict      |                5 |
| B4     | warns_estimator      |                5 |
| P2b    | tail                 |                4 |
| P2b    | rfx                  |                4 |
| P3a    | null_shuffle_ig      |                4 |
| P2c    | direction            |                4 |
| P3b    | conn_fit             |                4 |

![Time](fig4_time.png)

*Figure 4. Wall time per run. 22 agent-hours on Blablador, 6 on Albert; 38 M
input tokens in total, as counted by OpenCode (excluding cached tokens).*

## What the run taught us about the bench

1. **One rubric item was unfair and has been changed.**
   - D1's `labels_from_coord` compared `mi_mean.nc` element-wise with the
     reference. The prompt does not fix the DFC estimator, and the braina MCP
     tool's `'gcmi'` (`GCMIEstimator(mi_type='cc')`, copula and bias
     correction on) differs from `conn_dfc`'s built-in default (both off).
   - Qwen3.8 (`alias-code`) used the MCP setting and found the same effect (r = 0.996 on
     the effect pair, 0.987 overall), but failed a critical item.
   - The item now requires r ≥ 0.95, which turns Qwen3.8's D1 into a pass.
2. **Plugin inconsistency to fix.** The MCP default estimator for
   `frites_conn_dfc` does not match Frites' own default. The two give
   different numbers for the same request. Either the wrapper should use
   `conn_dfc`'s default, or `dfc.md` should say which one it uses.
3. **Exec items penalise choices the prompt leaves open.** In A2, DeepSeek
   chose `method='gauss'` and Gemma `norm=True`. Both are legitimate, but they
   fail the array comparison, a major item that does not change success. Exec
   items should fix the parameter in the prompt or compare by correlation.
4. **Provider problems that end runs**, found and fixed in this run (see the
   README):
   - Text-only models crash on image reads unless the provider config declares
     `capabilities.input`. This spoiled 17 DeepSeek runs, which were rerun.
   - Albert's daily token quota is per model and counts cached prompt tokens,
     about 15–20 bench runs per model per day. 15 runs were rerun after the
     reset.
   - Agents install Python environments in their work folder, about 1 GB per
     run. Transcripts and result copies now skip them.

## Limitations

- **One run per case.** Model outputs vary between runs, so differences of
  one or two cases between models are within noise. Repeat runs are needed
  before ranking close models (Kimi K3, Mistral Large and Gemma 4 sit within 3
  cases of each other).
- **The judge is Claude.** It grades open models only, never its own family.
  The blind audit (30 items, 30/30 agreement) used another Claude instance, so
  it measures consistency, not correctness against a human grader. Many
  sampled failures were clear-cut (no final answer, no tool call). A human
  check of the borderline items, about 50, would make the result firmer.
- **Models behind the Blablador aliases.** An alias can be repointed to a
  new model at any time, and the runs did not record which model answered.
  `alias-code` was identified as Qwen3.8 one day after the run, on
  2026-12-10, and is assumed unchanged; its size was not recorded. The
  models behind `alias-kimi-k3-1m` and `alias-mistral-large` were not
  checked. Record the mapping at run time.
- **Shared user site.** Open-model runs could `pip install --user` into
  `~/.local`, which later runs (any model) could import. Frites and
  statsmodels were installed there on 2026-12-09 at 10:29 and 14:42, so
  later runs may have found Frites without installing it. The runner now
  isolates the user site per run.
- **Reasoning effort and OpenCode version not controlled.** No run chose a
  model variant, so each provider's default reasoning effort applied and was
  not recorded; OpenCode was 2.4.3 at the time (now 2.5.1). Scores are for
  the default variant of each model.
- **Harness.** All models ran in OpenCode, so scores belong to a model *in
  OpenCode*. A model may do better in other agent software. The bench does not
  compare Claude with open models for this reason.
- **Synthetic data.** Effects are planted and clean; real recordings add
  artefacts and ambiguity that the bench does not test.

## Next steps

1. Fix the `frites_conn_dfc` default-estimator inconsistency in the plugin.
2. Review the exec items that depend on unspecified choices (A2, and any
   others like it).
3. Rerun the Claude Code solvability check only for cases whose rubric or
   reference changes.
4. Run 3 repeats for the closest models, and a human check of about 50
   borderline items.
5. Record the deployment behind each Blablador alias at run time.
6. Optional, only to claim anything about Claude against open models: run
   one open model (e.g. DeepSeek) in both Claude Code (through an
   Anthropic-compatible proxy) and OpenCode on the 22 cases, to measure the
   harness effect with the model held fixed.

## Appendix A. Claude Code with and without braina

*Added 2026-12-10. 22 cases × 4 arms, one run each (88 runs). Raw data:
`claude/runs.csv`, `claude/items.csv`, `claude/tables.md`.*

This test asks what the plugin adds for one strong model. It is not part of
the ranking: Claude Opus 5.5 ran in Claude Code, the same model and settings in
every arm, and only two things changed:

- **braina on or off.** Off removes exactly braina's 34 MCP tools, its 5
  skills and the MCP-resource tools (checked in each run's tool list).
- **Python environment.** *Libraries installed*: a shared environment with
  Frites 0.4.6, HOI 0.0.7, MNE and statsmodels first on the PATH. *Empty*: a
  new environment for every run with only Python 3.12 and pip, so each arm has
  to get the libraries itself.

| Python environment | braina | Cases solved | Critical items passed | Mean score | Runs calling a braina tool | Runs installing packages | Median time (min) | Median cost (USD) |
|---|---|---|---|---|---|---|---|---|
| empty | with | **21/22** | 98 % | 0.97 | 12/22 | 2/22 | 1.7 | 0.56 |
| empty | without | 13/22 | 78 % | 0.81 | 0/22 | 17/22 | 1.6 | 0.45 |
| libraries installed | with | 19/22 | 96 % | 0.95 | 1/22 | 0/22 | 1.2 | 0.45 |
| libraries installed | without | 18/22 | 94 % | 0.92 | 0/22 | 0/22 | 1.3 | 0.41 |

![Every Claude run, by case and arm](claude/fig1_runs.png)

![Rubric items passed per layer, Claude arms](claude/fig3_layers.png)

- **With the libraries installed, braina makes no measurable difference.**
  19 vs 18 cases, and the cases that differ go both ways (A3, P2b, P3b better
  with braina; A2, P3a better without). Claude wrote its own Frites and HOI
  scripts in both arms and called a braina tool in 1 run of 22.
- **From an empty environment, braina adds 8 cases (21 vs 13).** With braina,
  Claude used the MCP tools (12 runs) or ran its scripts with the Python
  environment the plugin ships (9 runs), and installed packages twice.
  Without braina, it installed packages in 17 runs, but often only NumPy and
  SciPy: in P2a, P2b, P1b and B3 it then **re-implemented** GCMI, interaction
  information, covariance-based Granger causality or O-information by hand,
  and failed the method items that ask for the library call. Method items fell
  from 100 % to 69 % and statistics items from 100 % to 73 %.
- **The cost is small.** Braina adds about 0.1 USD and a few seconds per case.
- **Reading.** Braina's value for a strong model lies in providing a working,
  correct toolchain, not in teaching the methods: once Frites and HOI are
  importable, Claude does as well without the plugin.

**Caveats.**

- One run per arm and case; differences of 1–2 cases are noise. The 8-case gap
  in the empty condition is not.
- A Claude judge graded Claude runs. The rubric items for these cases are
  mostly method and parameter checks that are clear-cut, but the judge is not
  independent of the graded model.
- **Leak through the user site.** Agents could still call the system Python,
  which reads `~/.local`. Frites 0.4.6 and statsmodels were there, installed
  by open-model runs on 2026-12-09 (`pip install` outside their work folder).
  In the empty condition 6 runs without braina (3 solved) and 5 with braina
  (5 solved) used it. This helped the without-braina arm, which otherwise had
  no Frites, so the 8-case gap is if anything understated. The runner now
  gives every run its own user site (`PYTHONUSERBASE`).
- Rubrics reward calling the named library function. A correct hand-written
  estimator still fails those items; this is intended (the cases ask for the
  Frites or HOI analysis) but it makes the without-braina arm look worse on
  method than on the science.
