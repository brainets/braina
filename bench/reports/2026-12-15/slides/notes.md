# Speaker notes: Does braina help open models?

## 1. Summary: braina is a toolchain for Claude, a method guide for open models

The summary of the 15 December report. Claude Opus 5.5 in Claude Code (9 December report, Appendix A): 22 cases in four arms, braina on or off, in an empty Python environment or with Frites and HOI installed. From an empty environment braina added 8 cases; with the libraries installed it made no measurable difference, and the median cost per run was 0.41 to 0.56 USD in all arms. So for a strong model braina's value is a working toolchain. For open models, tested with the libraries installed in both arms, braina more than doubles the cases solved: 76 cases solved only with braina, 9 only without, mostly traps. Weaker models gain the most (Gemma 4 31B, Mistral Large, gpt-oss-120b).

## 2. What the bench tests: 22 analysis cases

The 22 cases of the 9 December report, each on seeded synthetic data with a reference analysis. Four method families (Granger causality, O-information, dynamic functional connectivity, group mutual-information statistics) at increasing freedom: full cases specify the analysis, partial cases leave parameters such as windows or the metric to the agent, open cases give only the scientific question, and traps hide a problem the agent should catch instead of running the tool. Seven cases reproduce published analyses (Brovelli et al. 2015; Combrisson et al. 2024, 2025). A case is solved when every critical rubric item passes; result checks compare the produced arrays with the reference, whatever code was used.

## 3. Claude Code: braina helps only from scratch

From the 9 December report, Appendix A. Without braina in an empty environment, Claude often installed only NumPy and SciPy and re-implemented the estimators by hand. With Frites and HOI installed, it writes correct scripts itself and barely uses braina. Hence the question for open models: with the libraries installed in both arms, does braina still help?

## 4. All models compared, with and without braina

Open models ran in OpenCode 2.5.1, Claude in Claude Code; both with Frites 0.4.6 and HOI 0.0.7 installed, so this is the comparable condition. Sorted by cases solved with braina. gpt-oss stopped at 16 pairs (no P1b to P3b). The best open models with braina (Qwen3.8-27B 20/22, DeepSeek V4 Flash 19/22) match Claude; without braina they solve about half. Claude was graded on 9-10 December with the same rubrics and judge.

## 5. Open models: braina doubles the cases solved

Models: Qwen3.8-27B, DeepSeek V4.1 Flash, GLM 5.3 Flash (4-bit), Kimi K3.1 Pro, Mistral Large (unverified) on Blablador; DeepSeek V4 Flash, Gemma 4 31B, gpt-oss-120b (16 pairs) on Albert. Each at its highest reasoning setting. Result checks compare the produced arrays with the reference, whatever code was used. Pooled p-values treat pairs sharing the same cases as independent.

## 6. Every OpenCode run, case by case

Left eight columns: with braina; right eight: without. ✓ = every critical item passed; the number is the weighted share of rubric items passed. gpt-oss has no runs on P1b to P3b. Partial cases (A2, B2, C2, D2) are solved with braina by almost every model and by none without.

## 7. Gains where the prompt leaves choices open

Partial: parameters left to the agent; open: method left to the agent; trap: a hidden problem the agent should catch. Most of the 9 cases solved only without braina are traps: a ready-made tool let the agent run an analysis it should have questioned.

## 8. With braina, runs are faster for every model

Without braina, models spend their steps writing and debugging estimators by hand. Kimi K3.1 Pro without braina hits the 1 h cap in 15 of 22 runs. Times include provider latency, which differs a lot between Albert and Blablador.

## 9. Provider and harness set the pace

Median wall time per run in minutes; "1 h cap" counts runs stopped at the 1-hour limit (22 runs per arm, 16 for gpt-oss). Input tokens are the median per run, in thousands, summed over all steps. braina runs often read more (tool descriptions and skill text) but finish sooner. For a lab, a model on Albert with braina gives most of the accuracy at a few minutes per analysis.

## 10. Same braina effect in OpenCode and Hermes

Hermes Agent v1.0.2 with memory and skill learning off. One model only. Limits of the whole study: one run per case and arm; pooled p-values treat pairs sharing cases as independent; a Claude model grades. Full report: bench/reports/2026-12-15/report.pdf.

## 11. Which open model to use with braina

Accuracy ranked by cases solved with braina, ties broken by mean rubric score; speed by median wall time per run. With one run per case, differences of 1 to 3 cases are noise, hence the tiers. Best overall: DeepSeek V4 Flash on Albert is the only model in the top accuracy tier and the top two for speed, and it never hit Albert daily quota. Qwen3.8-27B when accuracy matters most. Gemma and gpt-oss have a daily quota on Albert. Without braina the order changes and every model is far lower.
