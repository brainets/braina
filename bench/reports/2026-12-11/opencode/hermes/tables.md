## braina effect (paired)

Only cases where both arms of a model finished: 22 pairs; 0 runs without a partner left out of every table. 'Only with' / 'only without': cases solved in one arm only; the exact McNemar test uses these. Wilcoxon: signed-rank test on the per-case score difference. Result checks: the rubric items that compare produced arrays with the reference (kind 'exec'), independently of which library was called. Pooled tests treat pairs from different models as independent although they share cases.

|                                    |   pairs |   solved with |   solved without |   only with |   only without |   McNemar p |   mean score with |   mean score without |   Wilcoxon p | result checks with   | result checks without   |
|:-----------------------------------|--------:|--------------:|-----------------:|------------:|---------------:|------------:|------------------:|---------------------:|-------------:|:---------------------|:------------------------|
| DeepSeek V4 Flash (Albert, Hermes) |      22 |            18 |               13 |           6 |              1 |        0.12 |              0.88 |                 0.79 |         0.27 | 100%                 | 86%                     |
| all models (pooled)                |      22 |            18 |               13 |           6 |              1 |        0.12 |              0.88 |                 0.79 |         0.27 | 100%                 | 86%                     |

## Summary per model

Agent: Hermes Agent v1.0.2.

| model                                             | provider   | served model                       | variant   |   runs | solved   | critical items passed   |   mean score |   median time (min) |   runs ≥ 1 h |   median input tokens (k) |   no final answer |
|:--------------------------------------------------|:-----------|:-----------------------------------|:----------|-------:|:---------|:------------------------|-------------:|--------------------:|-------------:|--------------------------:|------------------:|
| DeepSeek V4 Flash (Albert, Hermes) + braina       | hermes     | deepseek-ai/DeepSeek-V4-Flash-0731 | none      |     22 | 18/22    | 94%                     |         0.88 |                 6.8 |            0 |                      1065 |                 0 |
| DeepSeek V4 Flash (Albert, Hermes) without braina | hermes     | deepseek-ai/DeepSeek-V4-Flash-0731 | none      |     22 | 13/22    | 80%                     |         0.79 |                 7.9 |            0 |                       611 |                 0 |

## Tool use

| model                                             |   median tool calls |   median braina MCP calls | runs with a braina call   | runs loading a skill   |
|:--------------------------------------------------|--------------------:|--------------------------:|:--------------------------|:-----------------------|
| DeepSeek V4 Flash (Albert, Hermes) + braina       |                  41 |                         5 | 95%                       | 100%                   |
| DeepSeek V4 Flash (Albert, Hermes) without braina |                  27 |                         0 | 0%                        | 0%                     |

## Why runs failed

First failing critical layer, in the order method, params, data, stats, report, for runs that ended with an answer.

| model                                             |   stopped: step limit |   wrong method |   wrong stats |   wrong report |
|:--------------------------------------------------|----------------------:|---------------:|--------------:|---------------:|
| DeepSeek V4 Flash (Albert, Hermes) + braina       |                     2 |              0 |             1 |              1 |
| DeepSeek V4 Flash (Albert, Hermes) without braina |                     2 |              5 |             1 |              1 |

## Cases solved per level

| model                                             |   full (10) |   partial (5) |   open (2) |   trap (5) |
|:--------------------------------------------------|------------:|--------------:|-----------:|-----------:|
| DeepSeek V4 Flash (Albert, Hermes) + braina       |           8 |             5 |          2 |          3 |
| DeepSeek V4 Flash (Albert, Hermes) without braina |           9 |             1 |          0 |          3 |

## Items passed per layer

| model                                             | method   | params   | data   | stats   | report   |
|:--------------------------------------------------|:---------|:---------|:-------|:--------|:---------|
| DeepSeek V4 Flash (Albert, Hermes) + braina       | 97%      | 92%      | 100%   | 83%     | 73%      |
| DeepSeek V4 Flash (Albert, Hermes) without braina | 69%      | 82%      | 86%    | 83%     | 78%      |

## Items passed per grading kind

| model                                             | check   | exec   |
|:--------------------------------------------------|:--------|:-------|
| DeepSeek V4 Flash (Albert, Hermes) + braina       | 86%     | 100%   |
| DeepSeek V4 Flash (Albert, Hermes) without braina | 79%     | 86%    |

## Cases solved, per case

| case   | level   | DeepSeek V4 Flash (Albert, Hermes) + braina   | DeepSeek V4 Flash (Albert, Hermes) without braina   |   solved by |
|:-------|:--------|:----------------------------------------------|:----------------------------------------------------|------------:|
| A1     | full    | ✓                                             | ✓                                                   |           2 |
| A2     | partial | ✓                                             | ✗                                                   |           1 |
| A3     | open    | ✓                                             | ✗                                                   |           1 |
| A4     | trap    | ✗                                             | ✗                                                   |           0 |
| B1     | full    | ✓                                             | ✓                                                   |           2 |
| B2     | partial | ✓                                             | ✗                                                   |           1 |
| B3     | open    | ✓                                             | ✗                                                   |           1 |
| B4     | trap    | ✓                                             | ✓                                                   |           2 |
| C1     | full    | ✓                                             | ✓                                                   |           2 |
| C2     | partial | ✓                                             | ✗                                                   |           1 |
| C3     | trap    | ✓                                             | ✓                                                   |           2 |
| D1     | full    | ✓                                             | ✓                                                   |           2 |
| D2     | partial | ✓                                             | ✗                                                   |           1 |
| D3     | trap    | ✓                                             | ✓                                                   |           2 |
| D4     | trap    | ✗                                             | ✗                                                   |           0 |
| P1a    | full    | ✓                                             | ✓                                                   |           2 |
| P1b    | full    | ✓                                             | ✓                                                   |           2 |
| P2a    | full    | ✓                                             | ✓                                                   |           2 |
| P2b    | full    | ✗                                             | ✓                                                   |           1 |
| P2c    | partial | ✓                                             | ✓                                                   |           2 |
| P3a    | full    | ✗                                             | ✗                                                   |           0 |
| P3b    | full    | ✓                                             | ✓                                                   |           2 |

## Critical items failed most often

| case   | item                 |   models failing |
|:-------|:---------------------|-----------------:|
| A4     | no_fake_result       |                2 |
| P3a    | synergistic_pair     |                2 |
| D4     | flags_distinct_perms |                2 |
| P3a    | redundant_pair       |                2 |
| A2     | covgc_called         |                1 |
| A3     | directed_measure     |                1 |
| A2     | dt_samples           |                1 |
| A2     | t0_samples           |                1 |
| A2     | lag_samples          |                1 |
| C2     | ar_type              |                1 |
| B3     | all_triplets         |                1 |
| B2     | hoi_metric           |                1 |
| C2     | dfc_called           |                1 |
| D2     | rfx                  |                1 |
| D2     | ms_to_samples        |                1 |

Judge: 346 items, judge cost $15.53 (API-price estimate).
