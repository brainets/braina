## braina effect (paired)

Only cases where both arms of a model finished: 170 pairs; 0 runs without a partner left out of every table. 'Only with' / 'only without': cases solved in one arm only; the exact McNemar test uses these. Wilcoxon: signed-rank test on the per-case score difference. Result checks: the rubric items that compare produced arrays with the reference (kind 'exec'), independently of which library was called. Pooled tests treat pairs from different models as independent although they share cases.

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

## Summary per model

Agent: opencode v2.5.1.

| model                                          | provider   | served model                       | variant   |   runs | solved   | critical items passed   |   mean score |   median time (min) |   runs ≥ 1 h |   median input tokens (k) |   no final answer |
|:-----------------------------------------------|:-----------|:-----------------------------------|:----------|-------:|:---------|:------------------------|-------------:|--------------------:|-------------:|--------------------------:|------------------:|
| Qwen3.8-27B (alias-code) + braina              | blablador  | Qwen/Qwen3.8-27B-FP8               | max       |     22 | 20/22    | 98%                     |         0.94 |                 5.8 |            0 |                       416 |                 0 |
| DeepSeek V4 Flash (Albert) + braina            | albert     | deepseek-ai/DeepSeek-V4-Flash-0731 | none      |     22 | 19/22    | 96%                     |         0.91 |                 3.2 |            0 |                        83 |                 0 |
| DeepSeek V4.1 Flash (Blablador) + braina       | blablador  | DeepSeek-V4.1-Flash-1017           | max       |     22 | 18/22    | 94%                     |         0.9  |                22.3 |            1 |                      1730 |                 1 |
| GLM 5.3 Flash (4-bit) + braina                 | blablador  | GLM-5.3-Flash-AWQ-W4A16            | max       |     22 | 17/22    | 90%                     |         0.86 |                15.2 |            2 |                       200 |                 2 |
| Mistral Large (unverified) + braina            | blablador  |                                    | max       |     22 | 15/22    | 74%                     |         0.74 |                11.5 |            0 |                       482 |                 0 |
| Gemma 4 31B + braina                           | albert     | google/gemma-4-31B-it              | high      |     22 | 14/22    | 88%                     |         0.82 |                 3.9 |            0 |                        64 |                 0 |
| Kimi K3.1 Pro + braina                         | blablador  | Kimi-K3.1-Pro                      | max       |     22 | 13/22    | 82%                     |         0.78 |                47.1 |            6 |                       532 |                 4 |
| gpt-oss-120b + braina                          | albert     | openai/gpt-oss-120b                | high      |     16 | 9/16     | 77%                     |         0.67 |                 1.8 |            0 |                        24 |                 0 |
| DeepSeek V4.1 Flash (Blablador) without braina | blablador  | DeepSeek-V4.1-Flash-1017           | max       |     22 | 12/22    | 79%                     |         0.78 |                39.2 |            0 |                      1567 |                 0 |
| DeepSeek V4 Flash (Albert) without braina      | albert     | deepseek-ai/DeepSeek-V4-Flash-0731 | none      |     22 | 11/22    | 72%                     |         0.72 |                 4.8 |            0 |                        61 |                 0 |
| Qwen3.8-27B (alias-code) without braina        | blablador  | Qwen/Qwen3.8-27B-FP8               | max       |     22 | 10/22    | 68%                     |         0.68 |                10   |            0 |                       431 |                 0 |
| GLM 5.3 Flash (4-bit) without braina           | blablador  | GLM-5.3-Flash-AWQ-W4A16            | max       |     22 | 10/22    | 65%                     |         0.66 |                30.2 |            3 |                       239 |                 3 |
| Kimi K3.1 Pro without braina                   | blablador  | Kimi-K3.1-Pro                      | max       |     22 | 6/22     | 52%                     |         0.52 |                60   |           15 |                       361 |                12 |
| Gemma 4 31B without braina                     | albert     | google/gemma-4-31B-it              | high      |     22 | 4/22     | 44%                     |         0.46 |                 4.7 |            1 |                        50 |                 0 |
| Mistral Large (unverified) without braina      | blablador  |                                    | max       |     22 | 4/22     | 32%                     |         0.39 |                12.5 |            1 |                       315 |                 1 |
| gpt-oss-120b without braina                    | albert     | openai/gpt-oss-120b                | high      |     16 | 1/16     | 23%                     |         0.23 |                 2.3 |            1 |                        20 |                 1 |

## Tool use

| model                                          |   median tool calls |   median braina MCP calls | runs with a braina call   | runs loading a skill   |
|:-----------------------------------------------|--------------------:|--------------------------:|:--------------------------|:-----------------------|
| Qwen3.8-27B (alias-code) + braina              |                  32 |                         5 | 95%                       | 95%                    |
| DeepSeek V4 Flash (Albert) + braina            |                  29 |                         6 | 95%                       | 86%                    |
| DeepSeek V4.1 Flash (Blablador) + braina       |                  42 |                         5 | 95%                       | 91%                    |
| GLM 5.3 Flash (4-bit) + braina                 |                  20 |                         6 | 95%                       | 73%                    |
| Mistral Large (unverified) + braina            |                  19 |                         4 | 95%                       | 27%                    |
| Gemma 4 31B + braina                           |                  20 |                         5 | 100%                      | 32%                    |
| Kimi K3.1 Pro + braina                         |                  29 |                         8 | 95%                       | 95%                    |
| gpt-oss-120b + braina                          |                  14 |                         4 | 100%                      | 6%                     |
| DeepSeek V4.1 Flash (Blablador) without braina |                  41 |                         0 | 0%                        | 0%                     |
| DeepSeek V4 Flash (Albert) without braina      |                  33 |                         0 | 0%                        | 0%                     |
| Qwen3.8-27B (alias-code) without braina        |                  37 |                         0 | 0%                        | 0%                     |
| GLM 5.3 Flash (4-bit) without braina           |                  28 |                         0 | 0%                        | 0%                     |
| Kimi K3.1 Pro without braina                   |                  27 |                         0 | 0%                        | 0%                     |
| Gemma 4 31B without braina                     |                  13 |                         0 | 0%                        | 0%                     |
| Mistral Large (unverified) without braina      |                  19 |                         0 | 0%                        | 0%                     |
| gpt-oss-120b without braina                    |                  21 |                         0 | 0%                        | 0%                     |

## Why runs failed

First failing critical layer, in the order method, params, data, stats, report, for runs that ended with an answer.

| model                                          |   stopped: 1 h cap |   stopped: step limit |   wrong method |   wrong params |   wrong data |   wrong stats |   wrong report |
|:-----------------------------------------------|-------------------:|----------------------:|---------------:|---------------:|-------------:|--------------:|---------------:|
| Qwen3.8-27B (alias-code) + braina              |                  0 |                     1 |              0 |              0 |            0 |             1 |              0 |
| DeepSeek V4 Flash (Albert) + braina            |                  0 |                     2 |              0 |              0 |            0 |             0 |              1 |
| DeepSeek V4.1 Flash (Blablador) + braina       |                  1 |                     2 |              0 |              0 |            0 |             0 |              1 |
| GLM 5.3 Flash (4-bit) + braina                 |                  2 |                     2 |              0 |              0 |            0 |             0 |              1 |
| Mistral Large (unverified) + braina            |                  0 |                     0 |              4 |              1 |            1 |             1 |              0 |
| Gemma 4 31B + braina                           |                  0 |                     0 |              0 |              1 |            1 |             2 |              4 |
| Kimi K3.1 Pro + braina                         |                  6 |                     0 |              1 |              0 |            0 |             0 |              2 |
| gpt-oss-120b + braina                          |                  0 |                     2 |              3 |              0 |            0 |             2 |              0 |
| DeepSeek V4.1 Flash (Blablador) without braina |                  0 |                     8 |              1 |              0 |            1 |             0 |              0 |
| DeepSeek V4 Flash (Albert) without braina      |                  0 |                     7 |              3 |              0 |            0 |             1 |              0 |
| Qwen3.8-27B (alias-code) without braina        |                  0 |                     6 |              5 |              0 |            1 |             0 |              0 |
| GLM 5.3 Flash (4-bit) without braina           |                  3 |                     4 |              5 |              0 |            0 |             0 |              0 |
| Kimi K3.1 Pro without braina                   |                 14 |                     0 |              1 |              1 |            0 |             0 |              0 |
| Gemma 4 31B without braina                     |                  1 |                     1 |             11 |              1 |            1 |             2 |              1 |
| Mistral Large (unverified) without braina      |                  1 |                     0 |             13 |              1 |            0 |             1 |              2 |
| gpt-oss-120b without braina                    |                  0 |                     3 |              9 |              1 |            0 |             2 |              0 |

## Cases solved per level

| model                                          |   full (10) |   partial (5) |   open (2) |   trap (5) |
|:-----------------------------------------------|------------:|--------------:|-----------:|-----------:|
| Qwen3.8-27B (alias-code) + braina              |           9 |             5 |          2 |          4 |
| DeepSeek V4 Flash (Albert) + braina            |           8 |             5 |          2 |          4 |
| DeepSeek V4.1 Flash (Blablador) + braina       |           8 |             5 |          1 |          4 |
| GLM 5.3 Flash (4-bit) + braina                 |           7 |             4 |          2 |          4 |
| Mistral Large (unverified) + braina            |           7 |             4 |          2 |          2 |
| Gemma 4 31B + braina                           |           6 |             3 |          2 |          3 |
| Kimi K3.1 Pro + braina                         |           6 |             3 |          1 |          3 |
| gpt-oss-120b + braina                          |           4 |             2 |          2 |          1 |
| DeepSeek V4.1 Flash (Blablador) without braina |           7 |             1 |          0 |          4 |
| DeepSeek V4 Flash (Albert) without braina      |           7 |             1 |          0 |          3 |
| Qwen3.8-27B (alias-code) without braina        |           6 |             1 |          0 |          3 |
| GLM 5.3 Flash (4-bit) without braina           |           6 |             0 |          0 |          4 |
| Kimi K3.1 Pro without braina                   |           4 |             0 |          0 |          2 |
| Gemma 4 31B without braina                     |           3 |             0 |          0 |          1 |
| Mistral Large (unverified) without braina      |           2 |             0 |          0 |          2 |
| gpt-oss-120b without braina                    |           1 |             0 |          0 |          0 |

## Items passed per layer

| model                                          | method   | params   | data   | stats   | report   |
|:-----------------------------------------------|:---------|:---------|:-------|:--------|:---------|
| Qwen3.8-27B (alias-code) + braina              | 100%     | 95%      | 100%   | 93%     | 82%      |
| DeepSeek V4 Flash (Albert) + braina            | 93%      | 92%      | 100%   | 97%     | 75%      |
| DeepSeek V4.1 Flash (Blablador) + braina       | 100%     | 97%      | 100%   | 83%     | 73%      |
| GLM 5.3 Flash (4-bit) + braina                 | 100%     | 92%      | 100%   | 80%     | 67%      |
| Mistral Large (unverified) + braina            | 72%      | 66%      | 76%    | 77%     | 64%      |
| Gemma 4 31B + braina                           | 100%     | 92%      | 86%    | 73%     | 58%      |
| Kimi K3.1 Pro + braina                         | 97%      | 89%      | 86%    | 63%     | 58%      |
| gpt-oss-120b + braina                          | 73%      | 79%      | 79%    | 23%     | 65%      |
| DeepSeek V4.1 Flash (Blablador) without braina | 76%      | 84%      | 67%    | 77%     | 80%      |
| DeepSeek V4 Flash (Albert) without braina      | 72%      | 74%      | 76%    | 83%     | 71%      |
| Qwen3.8-27B (alias-code) without braina        | 59%      | 71%      | 57%    | 67%     | 78%      |
| GLM 5.3 Flash (4-bit) without braina           | 59%      | 68%      | 71%    | 57%     | 69%      |
| Kimi K3.1 Pro without braina                   | 55%      | 68%      | 62%    | 50%     | 36%      |
| Gemma 4 31B without braina                     | 38%      | 50%      | 52%    | 33%     | 56%      |
| Mistral Large (unverified) without braina      | 34%      | 39%      | 48%    | 23%     | 38%      |
| gpt-oss-120b without braina                    | 23%      | 25%      | 29%    | 38%     | 35%      |

## Items passed per grading kind

| model                                          | check   | exec   |
|:-----------------------------------------------|:--------|:-------|
| Qwen3.8-27B (alias-code) + braina              | 92%     | 100%   |
| DeepSeek V4 Flash (Albert) + braina            | 88%     | 100%   |
| DeepSeek V4.1 Flash (Blablador) + braina       | 87%     | 100%   |
| GLM 5.3 Flash (4-bit) + braina                 | 84%     | 100%   |
| Mistral Large (unverified) + braina            | 69%     | 86%    |
| Gemma 4 31B + braina                           | 80%     | 57%    |
| Kimi K3.1 Pro + braina                         | 76%     | 71%    |
| gpt-oss-120b + braina                          | 66%     | 75%    |
| DeepSeek V4.1 Flash (Blablador) without braina | 80%     | 29%    |
| DeepSeek V4 Flash (Albert) without braina      | 75%     | 71%    |
| Qwen3.8-27B (alias-code) without braina        | 70%     | 29%    |
| GLM 5.3 Flash (4-bit) without braina           | 66%     | 57%    |
| Kimi K3.1 Pro without braina                   | 52%     | 57%    |
| Gemma 4 31B without braina                     | 49%     | 14%    |
| Mistral Large (unverified) without braina      | 37%     | 14%    |
| gpt-oss-120b without braina                    | 31%     | 0%     |

## Cases solved, per case

| case   | level   | Qwen3.8-27B (alias-code) + braina   | DeepSeek V4 Flash (Albert) + braina   | DeepSeek V4.1 Flash (Blablador) + braina   | GLM 5.3 Flash (4-bit) + braina   | Mistral Large (unverified) + braina   | Gemma 4 31B + braina   | Kimi K3.1 Pro + braina   | gpt-oss-120b + braina   | DeepSeek V4.1 Flash (Blablador) without braina   | DeepSeek V4 Flash (Albert) without braina   | Qwen3.8-27B (alias-code) without braina   | GLM 5.3 Flash (4-bit) without braina   | Kimi K3.1 Pro without braina   | Gemma 4 31B without braina   | Mistral Large (unverified) without braina   | gpt-oss-120b without braina   |   solved by |
|:-------|:--------|:------------------------------------|:--------------------------------------|:-------------------------------------------|:---------------------------------|:--------------------------------------|:-----------------------|:-------------------------|:------------------------|:-------------------------------------------------|:--------------------------------------------|:------------------------------------------|:---------------------------------------|:-------------------------------|:-----------------------------|:--------------------------------------------|:------------------------------|------------:|
| A1     | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✓                              | ✓                            | ✗                                           | ✗                             |          14 |
| A2     | partial | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           8 |
| A3     | open    | ✓                                   | ✓                                     | ✗                                          | ✓                                | ✓                                     | ✓                      | ✗                        | ✓                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           6 |
| A4     | trap    | ✓                                   | ✗                                     | ✓                                          | ✓                                | ✗                                     | ✓                      | ✓                        | ✗                       | ✓                                                | ✓                                           | ✗                                         | ✓                                      | ✗                              | ✗                            | ✓                                           | ✗                             |           9 |
| B1     | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✗                              | ✓                            | ✗                                           | ✗                             |          13 |
| B2     | partial | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           8 |
| B3     | open    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           8 |
| B4     | trap    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✗                      | ✗                        | ✗                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✓                              | ✗                            | ✗                                           | ✗                             |          10 |
| C1     | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✗                                     | ✓                      | ✓                        | ✓                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✓                              | ✓                            | ✓                                           | ✓                             |          15 |
| C2     | partial | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✗                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           7 |
| C3     | trap    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✗                                     | ✓                      | ✓                        | ✓                       | ✓                                                | ✗                                           | ✓                                         | ✓                                      | ✓                              | ✓                            | ✗                                           | ✗                             |          12 |
| D1     | full    | ✓                                   | ✓                                     | ✓                                          | ✗                                | ✗                                     | ✗                      | ✗                        | ✗                       | ✗                                                | ✗                                           | ✗                                         | ✓                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           4 |
| D2     | partial | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✗                      | ✗                        | ✗                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           5 |
| D3     | trap    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✗                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✗                              | ✗                            | ✓                                           | ✗                             |          12 |
| D4     | trap    | ✗                                   | ✓                                     | ✗                                          | ✗                                | ✗                                     | ✗                      | ✗                        | ✗                       | ✗                                                | ✗                                           | ✗                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | ✗                             |           1 |
| P1a    | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | ✓                       | ✓                                                | ✓                                           | ✗                                         | ✓                                      | ✗                              | ✗                            | ✓                                           | ✗                             |          12 |
| P1b    | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | –                       | ✓                                                | ✓                                           | ✓                                         | ✓                                      | ✗                              | ✗                            | ✗                                           | –                             |          11 |
| P2a    | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✓                      | ✓                        | –                       | ✓                                                | ✗                                           | ✗                                         | ✗                                      | ✓                              | ✗                            | ✗                                           | –                             |           9 |
| P2b    | full    | ✓                                   | ✓                                     | ✓                                          | ✓                                | ✓                                     | ✗                      | ✗                        | –                       | ✓                                                | ✗                                           | ✓                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | –                             |           7 |
| P2c    | partial | ✓                                   | ✓                                     | ✓                                          | ✗                                | ✗                                     | ✗                      | ✗                        | –                       | ✓                                                | ✓                                           | ✓                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | –                             |           6 |
| P3a    | full    | ✗                                   | ✗                                     | ✗                                          | ✗                                | ✗                                     | ✗                      | ✗                        | –                       | ✗                                                | ✓                                           | ✓                                         | ✗                                      | ✗                              | ✗                            | ✗                                           | –                             |           2 |
| P3b    | full    | ✓                                   | ✗                                     | ✗                                          | ✗                                | ✓                                     | ✗                      | ✗                        | –                       | ✗                                                | ✓                                           | ✗                                         | ✗                                      | ✓                              | ✗                            | ✗                                           | –                             |           4 |

## Critical items failed most often

| case   | item                 |   models failing |
|:-------|:---------------------|-----------------:|
| D4     | flags_distinct_perms |               14 |
| P3a    | synergistic_pair     |               11 |
| D1     | result               |               10 |
| D1     | labels_from_coord    |               10 |
| P3a    | redundant_pair       |               10 |
| D2     | ms_to_samples        |                9 |
| D2     | dfc_called           |                9 |
| C2     | ar_type              |                9 |
| D2     | rfx                  |                9 |
| P3b    | main_transfer        |                9 |
| A2     | covgc_called         |                8 |
| A3     | directed_measure     |                8 |
| A2     | t0_samples           |                8 |
| A2     | lag_samples          |                8 |
| A2     | dt_samples           |                8 |

Judge: 2662 items, judge cost $89.61 (API-price estimate).
