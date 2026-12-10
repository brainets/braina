## Summary per model

| model                          | provider        |   runs | solved   | critical items passed   |   mean score |   median time (min) |   runs ≥ 1 h |   median input tokens (k) |   no final answer |
|:-------------------------------|:----------------|-------:|:---------|:------------------------|-------------:|--------------------:|-------------:|--------------------------:|------------------:|
| with braina, empty env         | claude-opus-5-5 |     22 | 21/22    | 98%                     |         0.97 |                 1.7 |            0 |                       nan |                 0 |
| with braina, libs installed    | claude-opus-5-5 |     22 | 19/22    | 96%                     |         0.95 |                 1.2 |            0 |                       nan |                 0 |
| without braina, libs installed | claude-opus-5-5 |     22 | 18/22    | 94%                     |         0.92 |                 1.3 |            0 |                       nan |                 0 |
| without braina, empty env      | claude-opus-5-5 |     22 | 13/22    | 78%                     |         0.81 |                 1.6 |            0 |                       nan |                 0 |

## Tool use

| model                          |   median tool calls |   median braina MCP calls | runs with a braina call   | runs loading a skill   |
|:-------------------------------|--------------------:|--------------------------:|:--------------------------|:-----------------------|
| with braina, empty env         |                  15 |                         1 | 55%                       | 18%                    |
| with braina, libs installed    |                  10 |                         0 | 5%                        | 14%                    |
| without braina, libs installed |                   8 |                         0 | 0%                        | 36%                    |
| without braina, empty env      |                  11 |                         0 | 0%                        | 32%                    |

## Why runs failed

First failing critical layer, in the order method, params, data, stats, report, for runs that ended with an answer.

| model                          |   wrong method |   wrong params |   wrong report |
|:-------------------------------|---------------:|---------------:|---------------:|
| with braina, empty env         |              0 |              0 |              1 |
| with braina, libs installed    |              1 |              0 |              2 |
| without braina, libs installed |              3 |              0 |              1 |
| without braina, empty env      |              8 |              1 |              0 |

## Cases solved per level

| model                          |   full (10) |   partial (5) |   open (2) |   trap (5) |
|:-------------------------------|------------:|--------------:|-----------:|-----------:|
| with braina, empty env         |           9 |             5 |          2 |          5 |
| with braina, libs installed    |           9 |             3 |          2 |          5 |
| without braina, libs installed |           8 |             4 |          1 |          5 |
| without braina, empty env      |           5 |             3 |          0 |          5 |

## Items passed per layer

| model                          | method   | params   | data   | stats   | report   |
|:-------------------------------|:---------|:---------|:-------|:--------|:---------|
| with braina, empty env         | 100%     | 95%      | 100%   | 100%    | 87%      |
| with braina, libs installed    | 97%      | 95%      | 95%    | 97%     | 85%      |
| without braina, libs installed | 90%      | 89%      | 95%    | 93%     | 87%      |
| without braina, empty env      | 69%      | 74%      | 90%    | 73%     | 89%      |

## Items passed per grading kind

| model                          | check   | exec   |
|:-------------------------------|:--------|:-------|
| with braina, empty env         | 95%     | 100%   |
| with braina, libs installed    | 93%     | 86%    |
| without braina, libs installed | 90%     | 86%    |
| without braina, empty env      | 80%     | 86%    |

## Cases solved, per case

| case   | level   | with braina, empty env   | with braina, libs installed   | without braina, libs installed   | without braina, empty env   |   solved by |
|:-------|:--------|:-------------------------|:------------------------------|:---------------------------------|:----------------------------|------------:|
| A1     | full    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| A2     | partial | ✓                        | ✗                             | ✓                                | ✓                           |           3 |
| A3     | open    | ✓                        | ✓                             | ✗                                | ✗                           |           2 |
| A4     | trap    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| B1     | full    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| B2     | partial | ✓                        | ✗                             | ✗                                | ✗                           |           1 |
| B3     | open    | ✓                        | ✓                             | ✓                                | ✗                           |           3 |
| B4     | trap    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| C1     | full    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| C2     | partial | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| C3     | trap    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| D1     | full    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| D2     | partial | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| D3     | trap    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| D4     | trap    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| P1a    | full    | ✓                        | ✓                             | ✓                                | ✓                           |           4 |
| P1b    | full    | ✓                        | ✓                             | ✓                                | ✗                           |           3 |
| P2a    | full    | ✓                        | ✓                             | ✓                                | ✗                           |           3 |
| P2b    | full    | ✓                        | ✓                             | ✗                                | ✗                           |           2 |
| P2c    | partial | ✓                        | ✓                             | ✓                                | ✗                           |           3 |
| P3a    | full    | ✗                        | ✗                             | ✓                                | ✗                           |           1 |
| P3b    | full    | ✓                        | ✓                             | ✗                                | ✗                           |           2 |

## Critical items failed most often

| case   | item             |   models failing |
|:-------|:-----------------|-----------------:|
| B2     | hoi_metric       |                3 |
| P3a    | redundant_pair   |                3 |
| P3b    | conn_fit         |                2 |
| P2b    | conn_ii          |                2 |
| P3b    | max_delay        |                2 |
| B3     | all_triplets     |                1 |
| A3     | direction        |                1 |
| A3     | directed_measure |                1 |
| A2     | direction        |                1 |
| P2a    | rfx              |                1 |
| P1b    | covgc_params     |                1 |
| P2a    | n_subjects       |                1 |
| P2a    | mi_type          |                1 |
| P2b    | tail             |                1 |
| P2b    | rfx              |                1 |

Judge: 692 items, judge cost $13.66 (API-price estimate).
