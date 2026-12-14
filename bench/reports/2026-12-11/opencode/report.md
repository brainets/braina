# Braina bench: does braina help open models? (OpenCode, with and without braina)

*2026-12-14. 8 open models × 22 cases × with/without braina, one run each,
340 runs, graded automatically. Raw data: `runs.csv` (one row per run),
`items.csv` (one row per rubric item), `tables.md` (all tables).*

## Summary

- **braina more than doubles the cases solved.** Over 170 paired cases (same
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

## Setup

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

![Cases solved with and without braina](fig5_braina.png)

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

![Every run](fig1_runs.png)

### Where runs fail

![Items passed per layer](fig3_layers.png)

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

![Time per run](fig4_time.png)

braina runs are shorter (median 8.5 vs 12.8 min) because the agent does not
write and debug estimators, but read more input (median 239 k vs 173 k
tokens), mainly tool descriptions and skill text.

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

- Same comparison in a second harness (Hermes Agent) on Albert's models, to
  check that the braina effect does not depend on OpenCode. Profiles and a
  smoke test are ready.
- Improve the skills where braina-assisted runs still fail: statistics and
  reporting steps, and explicit checks for trap conditions (two regions for
  conditional GC, binary data for the Gaussian copula).
- Optionally repeat a subset of cases 3× per arm to estimate run-to-run
  variance per model.
