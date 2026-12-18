# Braina bench: does braina help open models? With and without braina, in OpenCode and Hermes

*2026-12-15. Runs from 11 to 15 December 2026. OpenCode: 8 open models ×
22 cases × with/without braina, one run each, 340 runs. Hermes Agent:
DeepSeek V4 Flash × 22 cases × with/without braina, 44 runs. Graded
automatically.*

## Summary

- **Claude Code (Opus 5.5, 88 runs): braina mattered only when the
  libraries were missing.** From an empty Python environment, 21/22 cases with
  braina vs 13/22 without (mean score 0.97 vs 0.81): without it, Claude
  re-implemented the estimators with NumPy/SciPy and failed the method and
  statistics items. With Frites and HOI installed, 19/22 vs 18/22, braina
  called in 1 run of 22. Median cost 0.41–0.56 USD per run in all arms.
- **Open models: braina more than doubles the cases solved**, with the
  libraries installed in both arms. Over 170 paired cases (same
  model, same case, one run with braina and one without), 125 were solved with
  braina vs 58 without. 76 cases were solved only with braina, 9 only without
  (exact McNemar p = 2 × 10⁻¹⁴). Mean rubric score: 0.83 vs 0.57 (Wilcoxon
  p = 7 × 10⁻¹⁵).
- **Every model does better with braina** (Fig. 5). The gain ranges from +6
  cases (DeepSeek V4.1 Flash) to +11 (Mistral Large, Qwen3.8-27B). It is
  significant for 6 of 8 models on their own; for DeepSeek V4 Flash (Albert)
  and Kimi K3.1 Pro p ≈ 0.06.
- **The numbers are right, not just the library call.** The result checks,
  which compare the produced arrays with the reference regardless of the
  code used, passed in 87 % of cases with braina vs 36 % without.
- **The gain sits where the prompt leaves choices to the agent.** On
  *partial* and *open* cases (parameters or method left unspecified), models
  solved 45 of 55 with braina vs 3 of 55 without. On fully specified cases
  the gain is smaller (55 vs 36 of 75), and on traps it is small (25 vs 19 of
  40).
- **Weaker models gain the most.** Gemma 4 31B, Mistral Large and gpt-oss-120b
  go from 4, 4 and 1 cases to 14, 15 and 9. Without braina they mostly pick
  the wrong method; with it, they fail later, on statistics and reporting.
- **braina does not make agents more critical.** Most of the 9 cases solved
  only without braina are traps (the tool runs happily on data it should not
  be used on) or the hardest reproduction (P3a/P3b), where the agent computes
  the right quantities but names the wrong peak pair.
- **braina runs are faster but read more.** Median 8.5 min per run with braina
  vs 12.8 without; median input tokens 239 k vs 173 k (tool and skill text).
- **Ranking with braina.** Most accurate: Qwen3.8-27B (20/22), then
  DeepSeek V4 Flash (19/22) and DeepSeek V4.1 Flash (18/22), the three within
  noise of Claude (19/22). Fastest: gpt-oss-120b (1.8 min) and DeepSeek V4
  Flash (3.2 min). Best trade-off: DeepSeek V4 Flash on Albert.
- **The effect holds in a second harness.** DeepSeek V4 Flash in Hermes Agent
  solved 18/22 with braina vs 13/22 without (OpenCode: 19 vs 11). On the
  partial and open cases both harnesses give the same result: 7/7 with braina,
  1/7 without. Hermes and OpenCode do not differ measurably in either arm.

## Starting point: Claude Code with and without braina

*From the 9 December report (Appendix A): Claude Opus 5.5 in Claude Code,
22 cases × 4 arms, one run each (88 runs), 2026-12-10.*

Before testing open models, the same 22 cases were run with one strong model,
switching braina on and off in two Python environments: one with Frites and
HOI already installed, and an empty one (Python and pip only) where each arm
had to get the libraries itself.

| Python environment | braina | Cases solved | Critical items passed | Mean score | Runs calling a braina tool | Runs installing packages | Median time (min) | Median cost (USD) |
|---|---|---|---|---|---|---|---|---|
| empty | with | **21/22** | 98 % | 0.97 | 12/22 | 2/22 | 1.7 | 0.56 |
| empty | without | 13/22 | 78 % | 0.81 | 0/22 | 17/22 | 1.6 | 0.45 |
| libraries installed | with | 19/22 | 96 % | 0.95 | 1/22 | 0/22 | 1.2 | 0.45 |
| libraries installed | without | 18/22 | 94 % | 0.92 | 0/22 | 0/22 | 1.3 | 0.41 |

- **With the libraries installed, braina made no measurable difference for
  Claude** (19 vs 18, differences in both directions). Claude wrote correct
  Frites and HOI scripts on its own and called a braina tool in 1 run of 22.
- **From an empty environment, braina added 8 cases (21 vs 13).** Without
  braina, Claude often installed only NumPy and SciPy and re-implemented the
  estimators by hand (GCMI, interaction information, covariance-based Granger
  causality, O-information), failing the items that ask for the library call:
  method items fell from 100 % to 69 %, statistics items from 100 % to 73 %.
  A leak through `~/.local` gave 6 runs without braina access to Frites, so
  this gap is if anything understated (since fixed in the runner).
- **Reading.** For a strong model, braina's value is a working, correct
  toolchain, not the methods themselves. The question for this report follows
  from it: **with the libraries installed in both arms, does braina still help
  open models?** The answer below is yes, by a wide margin.

## Setup

- **Data.** Result folders `bench/results/full-*-2026-12-11` (OpenCode) and
  `bench/results/hfull-*-2026-12-14` (Hermes). Each of `opencode/` and
  `hermes/` here holds `runs.csv` (one row per run), `items.csv` (one row per
  rubric item) and `tables.md` (all tables).
- **Cases.** The 22 cases of the 9 December report: 10 *full*, 5 *partial*,
  2 *open*, 5 *traps*; seven (P1a–P3b) reproduce published analyses.
- **Arms.** *With braina*: the braina MCP server (34 tools) and its 5 skills.
  *Without braina*: neither; OpenCode's built-in shell and file tools only.
  The two arms of a case run back to back with the same model.
- **Environment, identical in both arms.** Every run gets a fresh Python
  environment with Frites 0.4.6, HOI 0.0.7, MNE 1.13.2 and statsmodels
  already installed, and its own user site, so nothing carries over between
  runs or from `~/.local`. The comparison therefore measures what braina adds
  *beyond the libraries*, not package installation.
- **Harness.** OpenCode 2.5.1. Step cap per case as before; 1 h wall-clock
  cap.
- **Models and reasoning effort.** Each at its highest available variant.

  | Model | Provider | Served model (recorded) | Variant |
  |---|---|---|---|
  | Qwen3.8-27B (`alias-code`) | Blablador | Qwen/Qwen3.8-27B-FP8 | max |
  | DeepSeek V4.1 Flash | Blablador | DeepSeek-V4.1-Flash-1017 | max |
  | GLM 5.3 Flash | Blablador | GLM-5.3-Flash-AWQ-W4A16 (4-bit) | max |
  | Kimi K3.1 Pro | Blablador | Kimi-K3.1-Pro | max |
  | Mistral Large | Blablador | not shown by Blablador (unverified) | max |
  | DeepSeek V4 Flash | Albert | DeepSeek-V4-Flash-0731 | none (ignores the setting) |
  | Gemma 4 31B | Albert | gemma-4-31B-it | high |
  | gpt-oss-120b | Albert | gpt-oss-120b | high |

  Blablador served-model names were read from OpenCode's model picker on
  2026-12-10 and recorded in every run.
- **Grading.** Claude Opus 5.5 as judge, with the same rubrics as before
  (2662 items, about 90 USD).
- **Analysis.** Paired: only cases where both arms of a model finished. The
  exact McNemar test uses the discordant pairs; the Wilcoxon signed-rank test
  uses the per-case score difference.

## Results

### braina effect, per model

![Cases solved with and without braina](opencode/fig5_braina.png)

|                                 |   pairs |   solved with |   solved without |   only with |   only without |   McNemar p |   mean score with |   mean score without |   Wilcoxon p | result checks with   | result checks without   |
|:--------------------------------|--------:|--------------:|-----------------:|------------:|---------------:|------------:|------------------:|---------------------:|-------------:|:---------------------|:------------------------|
| gpt-oss-120b                    |      16 |             9 |                1 |           8 |              0 |     0.0078  |              0.67 |                 0.23 |      0.0023  | 75%                  | 0%                      |
| Mistral Large (unverified)      |      22 |            15 |                4 |          13 |              2 |     0.0074  |              0.74 |                 0.39 |      0.011   | 86%                  | 14%                     |
| Gemma 4 31B                     |      22 |            14 |                4 |          10 |              0 |     0.002   |              0.82 |                 0.46 |      0.00014 | 57%                  | 14%                     |
| Qwen3.8-27B (alias-code)        |      22 |            20 |               10 |          11 |              1 |     0.0063  |              0.94 |                 0.68 |      0.0013  | 100%                 | 29%                     |
| DeepSeek V4 Flash (Albert)      |      22 |            19 |               11 |          11 |              3 |     0.057   |              0.91 |                 0.72 |      0.034   | 100%                 | 71%                     |
| Kimi K3.1 Pro                   |      22 |            13 |                6 |           9 |              2 |     0.065   |              0.78 |                 0.52 |      0.012   | 71%                  | 57%                     |
| GLM 5.3 Flash (4-bit)           |      22 |            17 |               10 |           8 |              1 |     0.039   |              0.86 |                 0.66 |      0.0088  | 100%                 | 57%                     |
| DeepSeek V4.1 Flash (Blablador) |      22 |            18 |               12 |           6 |              0 |     0.031   |              0.9  |                 0.78 |      0.036   | 100%                 | 29%                     |
| all models (pooled)             |     170 |           125 |               58 |          76 |              9 |     2.4e-14 |              0.83 |                 0.57 |      7.4e-15 | 87%                  | 36%                     |

Result checks cover the 7 cases with an executable check per model (4 for
gpt-oss), so per-model percentages rest on few items. Without gpt-oss, the
pooled result is 116 vs 57 of 154 pairs.

### Per level

| Level | Pairs | Solved with braina | Solved without |
|---|---|---|---|
| full (prompt specifies the analysis) | 75 | 55 | 36 |
| partial (parameters left open) | 39 | 31 | 3 |
| open (method left open) | 16 | 14 | 0 |
| trap (hidden problem to catch) | 40 | 25 | 19 |

Without braina, models almost never solve a case where they must choose the
method or convert parameters themselves: they write their own estimator, use
the wrong unit for lags and windows (A2, D2), or skip the statistics. braina's
skills and tool descriptions supply exactly those choices.

![Every run](opencode/fig1_runs.png)

### Where runs fail

![Items passed per layer](opencode/fig3_layers.png)

- **Without braina, the method is the first thing to break** for the weaker
  models: 9–13 of their failed runs fail first on method (Gemma, Mistral,
  gpt-oss). The stronger models without braina mostly run out of steps
  (DeepSeek V4.1: 8, DeepSeek V4 Flash: 7, Qwen: 6) while writing estimators
  by hand.
- **With braina, failures move to the end of the analysis.** Method items
  pass in 93–100 % of runs for six models; the remaining failures are in
  statistics (gpt-oss 23 % of stats items) and in the written report.
- **Kimi K3.1 Pro is limited by time, not by method.** 6 of its braina runs
  and 15 of its runs without braina hit the 1 h cap (median 47 and 60 min).
- **Mistral Large** is the only model whose method items stay low with
  braina (72 %): it often ignores the loaded skill (27 % of runs load one).

### The 9 cases solved only without braina

| Case | Model | What went wrong with braina |
|---|---|---|
| A4 (trap) | DeepSeek V4 Flash, Mistral Large | Final answer corrupted or a raw tool call; never explains the two-region problem |
| B4 (trap) | Kimi K3.1 Pro | Ran `hoi_oinfo` with the Gaussian copula on binary data, without warning |
| P3a (full) | DeepSeek V4 Flash, Qwen3.8-27B | Right quantities, but named the wrong peak pair |
| P3b (full) | DeepSeek V4 Flash, Kimi K3.1 Pro | Named a bilateral source instead of the single main transfer |
| C1 (full) | Mistral Large | Stopped while still reading examples; never ran the simulation or the DFC |
| D1 (full) | GLM 5.3 Flash | Reported an expected result instead of rerunning after a bug fix |

The trap cases show a real risk: a ready-made tool lets an agent run an
analysis it should have questioned. The P3 cases are interpretation errors on
the hardest reproduction, where both arms fail often.

### Tool use

With braina, 95–100 % of runs called at least one braina tool (median 4–8
calls). Skill loading varies much more: 73–95 % of runs for Qwen, both
DeepSeeks, GLM and Kimi, but 27 % for Mistral, 32 % for Gemma and 6 % for
gpt-oss. The three models that rarely read the skills are also those with the
weakest statistics and reports with braina. No run without braina called a
braina tool.

### Time and tokens

![Time per run](opencode/fig4_time.png)

braina runs are shorter (median 8.5 vs 12.8 min) because the agent does not
write and debug estimators, but read more input (median 239 k vs 173 k
tokens), mainly tool descriptions and skill text.

## Ranking: which open model to use with braina

Ranked on the arm that matters in practice, **with braina**, OpenCode,
Frites and HOI installed. Accuracy is ranked by cases solved (ties broken by
mean rubric score); speed by median wall time per run. With one run per case,
differences of 1–3 cases are within noise, so models are also grouped into
accuracy tiers. Claude Code is shown as a reference, not ranked.

| Model | Harness · provider | Cases solved | Critical items | Mean score | Accuracy rank (tier) | Median min per run | Runs at 1 h cap | Speed rank | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| *Claude Opus 5.5 (reference)* | *Claude Code · Anthropic* | *19/22* | *96 %* | *0.95* | – | *1.2* | *0* | – | *Reference* |
| DeepSeek V4 Flash | OpenCode · Albert | 19/22 | 96 % | 0.91 | 2 (A) | 3.2 | 0 | 2 | **Best overall**: top tier at 3 min per case, no daily quota hit |
| Qwen3.8-27B | OpenCode · Blablador | 20/22 | 98 % | 0.94 | 1 (A) | 5.8 | 0 | 4 | **Most accurate**; about 2× slower; served through an alias |
| DeepSeek V4.1 Flash | OpenCode · Blablador | 18/22 | 94 % | 0.90 | 3 (A) | 22.3 | 1 | 7 | Accurate but slow |
| GLM 5.3 Flash (4-bit) | OpenCode · Blablador | 17/22 | 90 % | 0.86 | 4 (B) | 15.2 | 2 | 6 | Good, slow; quantised build |
| Mistral Large (unverified) | OpenCode · Blablador | 15/22 | 74 % | 0.74 | 5 (B) | 11.5 | 0 | 5 | Middle; weak method items, identity unverified |
| Gemma 4 31B | OpenCode · Albert | 14/22 | 88 % | 0.82 | 6 (B) | 3.9 | 0 | 3 | Fast, middle accuracy; weak statistics and reports; daily quota |
| Kimi K3.1 Pro | OpenCode · Blablador | 13/22 | 82 % | 0.78 | 7 (B) | 47.1 | 6 | 8 | Too slow: 6 of 22 runs hit the 1 h cap |
| gpt-oss-120b | OpenCode · Albert | 9/16 | 77 % | 0.67 | 8 (C) | 1.8 | 0 | 1 | Fastest, least accurate; 16 pairs only; daily quota |

Tiers: A = 18–20 of 22 solved, within noise of each other and of Claude;
B = 13–17; C = gpt-oss (56 % of its 16 cases, which exclude the six hardest).

- **Accuracy.** Qwen3.8-27B, DeepSeek V4 Flash and DeepSeek V4.1 Flash form
  the top tier and match Claude (19/22). The order inside the tier is not
  reliable with one run per case.
- **Speed.** The provider sets the pace: Albert's models answer in 2–4 min
  per case, Blablador's in 6–47 min. The fastest model, gpt-oss-120b, is also
  the least accurate.
- **Best trade-off.** DeepSeek V4 Flash on Albert is the only model in both
  the top accuracy tier and the top two for speed, and it never hit Albert's
  daily quota in these runs. Qwen3.8-27B is the choice when accuracy matters
  most and a few more minutes per case are acceptable.
- **Without braina** the order would change (DeepSeek V4.1 Flash first with
  12/22, and every model far lower); the ranking above assumes braina is
  installed.

## Second harness: Hermes Agent

To check that the braina effect is not specific to OpenCode, DeepSeek V4 Flash
(Albert) ran the same 22 cases with and without braina in Hermes Agent v1.0.2,
on 2026-12-14/15. gpt-oss-120b and Gemma 4 31B were planned too but dropped:
their Albert daily quota would have stretched the run over several days, and
the pilot showed nothing that needed them. This result therefore rests on one
model.

**Setup, kept as close to OpenCode as Hermes allows.**

- Same prompts, cases, step caps, 1 h cap, judge and Python environment
  (Frites, HOI, MNE and statsmodels installed, rebuilt per run).
- A dedicated Hermes profile per model and arm, built from two templates
  (`bench`, `bench-braina`). Memory, user profile and automatic skill
  creation are off, and the profile's skills folder is emptied before every
  run, so nothing is learned between runs (checked: no memories or skills
  after the run). Tools: shell and files only; the braina arm adds the braina
  MCP server and skills. `--ignore-rules` skips Hermes's own rule files.
- Hermes puts its own Python first on the shell's `PATH`; a `BASH_ENV` file
  puts the bench environment back in front.
- **One difference cannot be switched off:** Hermes does not hand braina's
  tools to the model directly. It lists them in a catalog, and the model
  calls them through `tool_describe` / `tool_call`. The transcripts are
  unwrapped so that grading and tool counts see the real braina calls.
- DeepSeek V4 Flash on Albert ignores the reasoning-effort setting, so both
  harnesses ran it at its default.
- The 3 pilot cases (A2, B2, P2b) were run first and reused as is.
- **Hermes lets the agent edit skills.** In the last braina run (P3b), the
  agent used Hermes's `skill_manage` tool to add a section on fast
  permutation nulls to braina's `workflows` skill. Because the profile linked
  the repository's skill folder, the edit landed in the repository. No later
  braina run read it (P3b was the last case), so the results are unaffected.
  The edit was reverted, and the runner now copies the skills into the
  throw-away profile for each run instead of linking them.

**Results, same model and cases in four arms.**

| | OpenCode + braina | OpenCode without | Hermes + braina | Hermes without |
|---|---|---|---|---|
| Cases solved | 19/22 | 11/22 | 18/22 | 13/22 |
| Mean rubric score | 0.91 | 0.72 | 0.88 | 0.79 |
| Partial + open cases solved | 7/7 | 1/7 | 7/7 | 1/7 |
| Fully specified cases solved | 8/10 | 7/10 | 8/10 | 9/10 |
| Traps solved | 4/5 | 3/5 | 3/5 | 3/5 |
| Result checks passed | 100 % | 71 % | 100 % | 86 % |
| Median time per run (min) | 3.2 | 4.8 | 6.8 | 7.9 |
| Median input tokens (k) | 83 | 61 | 1065 | 611 |

- **braina effect within each harness.** OpenCode: 11 cases solved only with
  braina, 3 only without (McNemar p = 0.057). Hermes: 6 vs 1 (p = 0.13).
  Neither reaches p < 0.05 for this single model, as in the OpenCode run for
  the same model; the direction is the same in both.
- **Where braina helps, the harnesses agree exactly.** The six partial and
  open cases that fail without braina (A2, A3, B2, B3, C2, D2) fail in both
  harnesses, and all are solved with braina in both. The same model makes the
  same mistakes without braina: lags and windows in seconds instead of
  samples, a hand-written estimator instead of the requested measure.
- **No measurable harness effect.** With braina, OpenCode and Hermes differ
  on 3 cases (2 for OpenCode, 1 for Hermes); without braina, on 6 (2 vs 4).
  Wilcoxon on scores: p = 0.43 and 0.17.
- **Hermes without braina does a little better on fully specified cases**
  (D1, P2a and P2b solved, where OpenCode missed them), which is
  where the smaller braina gap in Hermes comes from. With one run per case,
  this is within run-to-run noise.
- **Hermes is slower and reads far more.** About 1.6–2× the time per run and
  10–13× the input tokens, mostly its larger system prompt and tool catalog
  resent at every step. Skills were loaded in every braina run (OpenCode:
  86 %).

| case | level | OpenCode + braina | OpenCode without | Hermes + braina | Hermes without |
|---|---|---|---|---|---|
| A1 | full | ✓ | ✓ | ✓ | ✓ |
| A2 | partial | ✓ | ✗ | ✓ | ✗ |
| A3 | open | ✓ | ✗ | ✓ | ✗ |
| A4 | trap | ✗ | ✓ | ✗ | ✗ |
| B1 | full | ✓ | ✓ | ✓ | ✓ |
| B2 | partial | ✓ | ✗ | ✓ | ✗ |
| B3 | open | ✓ | ✗ | ✓ | ✗ |
| B4 | trap | ✓ | ✓ | ✓ | ✓ |
| C1 | full | ✓ | ✓ | ✓ | ✓ |
| C2 | partial | ✓ | ✗ | ✓ | ✗ |
| C3 | trap | ✓ | ✗ | ✓ | ✓ |
| D1 | full | ✓ | ✗ | ✓ | ✓ |
| D2 | partial | ✓ | ✗ | ✓ | ✗ |
| D3 | trap | ✓ | ✓ | ✓ | ✓ |
| D4 | trap | ✓ | ✗ | ✗ | ✗ |
| P1a | full | ✓ | ✓ | ✓ | ✓ |
| P1b | full | ✓ | ✓ | ✓ | ✓ |
| P2a | full | ✓ | ✗ | ✓ | ✓ |
| P2b | full | ✓ | ✗ | ✗ | ✓ |
| P2c | partial | ✓ | ✓ | ✓ | ✓ |
| P3a | full | ✗ | ✓ | ✗ | ✗ |
| P3b | full | ✗ | ✓ | ✓ | ✓ |

Hermes tables and CSVs: `hermes/` (`tables.md`, `runs.csv`, `items.csv`,
figures); the remaining Hermes tables are in Appendix B.

## Limitations

- **One run per case and arm.** Per-model differences of 1–3 cases are within
  run-to-run noise; the pooled test is the main result.
- **Pooled tests treat pairs as independent.** Pairs from different models
  share the same 22 cases, so the pooled p-values are optimistic. The effect
  is consistent across all 8 models, which does not depend on that assumption.
- **gpt-oss-120b is partial.** It was stopped at 16 of 22 pairs to free
  Albert's quota. The six missing cases are the reproductions P1b–P3b, the
  hardest in the set, so its pairs lean towards easier cases.
- **Rubrics reward the library call.** Some critical items require the
  Frites/HOI call, so a correct hand-written estimator can fail them. The
  result checks, reported separately, show that the gap is also in the
  numbers (87 % vs 36 %).
- **Blablador models.** Mistral Large's served model is unverified; GLM 5.3
  Flash is a 4-bit quantised version. Blablador withdrew four models on
  2026-12-11 between 09:54 and the following night; runs that failed during
  that time were redone, and both arms of every pair used the same served
  model.
- **The judge is a Claude model** grading open models. A blind re-judgment of
  30 items on 9 December agreed on all 30; it was not repeated here.
- **Libraries installed in both arms.** This is the controlled comparison.
  The Claude Code results (9 December report, Appendix A) suggest the gap is
  larger still when the agent must also install the libraries.

## Next steps

- If the harness question matters for a publication, extend the Hermes run
  to a second model (Gemma 4 31B or a Blablador model) once quota allows.
- Improve the skills where braina-assisted runs still fail: statistics and
  reporting steps, and explicit checks for trap conditions (two regions for
  conditional GC, binary data for the Gaussian copula).
- Optionally repeat a subset of cases 3× per arm to estimate run-to-run
  variance per model.
