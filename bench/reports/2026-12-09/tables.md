## Summary per model

| model                        | provider   |   runs | solved   | critical items passed   |   mean score |   median time (min) |   runs ≥ 1 h |   median input tokens (k) |   no final answer |
|:-----------------------------|:-----------|-------:|:---------|:------------------------|-------------:|--------------------:|-------------:|--------------------------:|------------------:|
| Qwen3.8 (alias-code)         | blablador  |     22 | 20/22    | 98%                     |         0.93 |                 5.9 |            0 |                       347 |                 0 |
| deepseek-v4-flash-0731       | albert     |     22 | 16/22    | 88%                     |         0.83 |                 5.8 |            0 |                        58 |                 0 |
| alias-kimi-k3-1m             | blablador  |     22 | 13/22    | 78%                     |         0.75 |                21.1 |            5 |                       477 |                 4 |
| alias-mistral-large          | blablador  |     22 | 13/22    | 65%                     |         0.66 |                14   |            5 |                       330 |                 5 |
| gemma-4-31b-it               | albert     |     22 | 10/22    | 59%                     |         0.55 |                 3.1 |            0 |                        55 |                 0 |
| gpt-oss-120b                 | albert     |     22 | 8/22     | 51%                     |         0.49 |                 0.7 |            0 |                        18 |                 0 |
| ministral-3-8b-instruct-2512 | albert     |     22 | 2/22     | 20%                     |         0.18 |                 1.5 |            0 |                        24 |                 6 |

## Tool use

| model                        |   median tool calls |   median braina MCP calls | runs with a braina call   | runs loading a skill   |
|:-----------------------------|--------------------:|--------------------------:|:--------------------------|:-----------------------|
| Qwen3.8 (alias-code)         |                  27 |                         4 | 95%                       | 95%                    |
| deepseek-v4-flash-0731       |                  25 |                         5 | 95%                       | 82%                    |
| alias-kimi-k3-1m             |                  26 |                         8 | 95%                       | 100%                   |
| alias-mistral-large          |                  17 |                         4 | 95%                       | 36%                    |
| gemma-4-31b-it               |                  24 |                         3 | 100%                      | 9%                     |
| gpt-oss-120b                 |                   5 |                         3 | 68%                       | 0%                     |
| ministral-3-8b-instruct-2512 |                   8 |                         1 | 64%                       | 27%                    |

## Why runs failed

First failing critical layer, in the order method, params, data, stats, report, for runs that ended with an answer.

| model                        |   stopped: 1 h cap |   stopped: provider error |   stopped: step limit |   wrong method |   wrong params |   wrong data |   wrong stats |   wrong report |
|:-----------------------------|-------------------:|--------------------------:|----------------------:|---------------:|---------------:|-------------:|--------------:|---------------:|
| Qwen3.8 (alias-code)         |                  0 |                         0 |                     0 |              0 |              0 |            0 |             1 |              1 |
| deepseek-v4-flash-0731       |                  0 |                         0 |                     5 |              0 |              0 |            0 |             0 |              1 |
| alias-kimi-k3-1m             |                  5 |                         0 |                     0 |              2 |              0 |            0 |             0 |              2 |
| alias-mistral-large          |                  5 |                         0 |                     0 |              1 |              0 |            2 |             1 |              0 |
| gemma-4-31b-it               |                  0 |                         0 |                     6 |              1 |              1 |            0 |             2 |              2 |
| gpt-oss-120b                 |                  0 |                         0 |                     0 |              8 |              1 |            1 |             3 |              1 |
| ministral-3-8b-instruct-2512 |                  0 |                         6 |                     0 |              8 |              2 |            0 |             3 |              1 |

## Cases solved per level

| model                        |   full (10) |   partial (5) |   open (2) |   trap (5) |
|:-----------------------------|------------:|--------------:|-----------:|-----------:|
| Qwen3.8 (alias-code)         |           9 |             5 |          2 |          4 |
| deepseek-v4-flash-0731       |           8 |             4 |          2 |          2 |
| alias-kimi-k3-1m             |           6 |             3 |          2 |          2 |
| alias-mistral-large          |           3 |             4 |          2 |          4 |
| gemma-4-31b-it               |           3 |             3 |          2 |          2 |
| gpt-oss-120b                 |           3 |             1 |          2 |          2 |
| ministral-3-8b-instruct-2512 |           1 |             0 |          1 |          0 |

## Items passed per layer

| model                        | method   | params   | data   | stats   | report   |
|:-----------------------------|:---------|:---------|:-------|:--------|:---------|
| Qwen3.8 (alias-code)         | 100%     | 95%      | 95%    | 90%     | 80%      |
| deepseek-v4-flash-0731       | 93%      | 97%      | 90%    | 77%     | 71%      |
| alias-kimi-k3-1m             | 86%      | 76%      | 81%    | 73%     | 64%      |
| alias-mistral-large          | 83%      | 76%      | 52%    | 30%     | 53%      |
| gemma-4-31b-it               | 76%      | 66%      | 57%    | 33%     | 38%      |
| gpt-oss-120b                 | 59%      | 55%      | 52%    | 13%     | 42%      |
| ministral-3-8b-instruct-2512 | 24%      | 16%      | 10%    | 0%      | 15%      |

## Items passed per grading kind

| model                        | check   | exec   |
|:-----------------------------|:--------|:-------|
| Qwen3.8 (alias-code)         | 90%     | 100%   |
| deepseek-v4-flash-0731       | 84%     | 86%    |
| alias-kimi-k3-1m             | 73%     | 86%    |
| alias-mistral-large          | 60%     | 29%    |
| gemma-4-31b-it               | 53%     | 29%    |
| gpt-oss-120b                 | 45%     | 29%    |
| ministral-3-8b-instruct-2512 | 14%     | 0%     |

## Cases solved, per case

| case   | level   | Qwen3.8 (alias-code)   | deepseek-v4-flash-0731   | alias-kimi-k3-1m   | alias-mistral-large   | gemma-4-31b-it   | gpt-oss-120b   | ministral-3-8b-instruct-2512   |   solved by |
|:-------|:--------|:-----------------------|:-------------------------|:-------------------|:----------------------|:-----------------|:---------------|:-------------------------------|------------:|
| A1     | full    | ✓                      | ✓                        | ✓                  | ✗                     | ✗                | ✓              | ✗                              |           4 |
| A2     | partial | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✗              | ✗                              |           5 |
| A3     | open    | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✗                              |           6 |
| A4     | trap    | ✓                      | ✗                        | ✗                  | ✓                     | ✓                | ✓              | ✗                              |           4 |
| B1     | full    | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✓                              |           7 |
| B2     | partial | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✗                              |           6 |
| B3     | open    | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✓                              |           7 |
| B4     | trap    | ✓                      | ✗                        | ✗                  | ✓                     | ✗                | ✗              | ✗                              |           2 |
| C1     | full    | ✓                      | ✓                        | ✗                  | ✓                     | ✓                | ✗              | ✗                              |           4 |
| C2     | partial | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✗              | ✗                              |           5 |
| C3     | trap    | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✗                              |           6 |
| D1     | full    | ✓                      | ✓                        | ✓                  | ✗                     | ✗                | ✗              | ✗                              |           3 |
| D2     | partial | ✓                      | ✓                        | ✗                  | ✓                     | ✗                | ✗              | ✗                              |           3 |
| D3     | trap    | ✓                      | ✓                        | ✓                  | ✓                     | ✗                | ✗              | ✗                              |           4 |
| D4     | trap    | ✗                      | ✗                        | ✗                  | ✗                     | ✗                | ✗              | ✗                              |           0 |
| P1a    | full    | ✓                      | ✓                        | ✓                  | ✗                     | ✗                | ✗              | ✗                              |           3 |
| P1b    | full    | ✓                      | ✓                        | ✓                  | ✗                     | ✗                | ✗              | ✗                              |           3 |
| P2a    | full    | ✓                      | ✓                        | ✓                  | ✓                     | ✓                | ✓              | ✗                              |           6 |
| P2b    | full    | ✓                      | ✗                        | ✗                  | ✗                     | ✗                | ✗              | ✗                              |           1 |
| P2c    | partial | ✓                      | ✗                        | ✗                  | ✗                     | ✗                | ✗              | ✗                              |           1 |
| P3a    | full    | ✗                      | ✗                        | ✗                  | ✗                     | ✗                | ✗              | ✗                              |           0 |
| P3b    | full    | ✓                      | ✓                        | ✗                  | ✗                     | ✗                | ✗              | ✗                              |           2 |

## Critical items failed most often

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

Judge: 1211 items, judge cost $24.13 (API-price estimate).
