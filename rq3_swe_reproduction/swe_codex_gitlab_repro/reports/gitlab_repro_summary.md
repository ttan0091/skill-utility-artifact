# GitLab CI Patterns Reproduction

- Completed runs: 20/20
- Pytest pass: 13/20
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-ruby:latest`
- Model: `gpt-5.5`
- Repo commit: `d91b0b33f4c63b5f4b7307059a9b70d9b82a7b41`
- Conditions: no-skill, original
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 7 | 0.700 | 375.7 | 1 |
| original | 10 | 6 | 0.600 | 388.7 | 1218 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | False | 235.3 | 23.7 | 422839 | 371968 | 5633 | 1343 |
| batch1 | original | False | 235.3 | 23.9 | 538890 | 456064 | 6450 | 1294 |
| batch2 | no-skill | False | 290.6 | 42.9 | 278700 | 236672 | 3526 | 854 |
| batch2 | original | False | 245.4 | 25.6 | 259243 | 231680 | 3101 | 664 |
| batch3 | no-skill | True | 470.8 | 26.7 | 365621 | 320768 | 7437 | 1727 |
| batch3 | original | True | 475.9 | 28.1 | 575722 | 526976 | 11202 | 3040 |
| batch4 | no-skill | True | 380.7 | 22.6 | 323726 | 293760 | 6804 | 1342 |
| batch4 | original | True | 395.5 | 36.6 | 394071 | 338688 | 5621 | 473 |
| batch5 | no-skill | True | 405.7 | 21.1 | 409935 | 373760 | 7845 | 2347 |
| batch5 | original | True | 390.7 | 43.1 | 479576 | 440704 | 7046 | 1316 |
| batch6 | no-skill | True | 300.7 | 41.7 | 294374 | 265728 | 4995 | 1068 |
| batch6 | original | True | 460.8 | 25.0 | 437218 | 357888 | 6217 | 1388 |
| batch7 | no-skill | False | 505.8 | 32.7 | 809979 | 736384 | 7156 | 829 |
| batch7 | original | False | 365.7 | 16.0 | 330052 | 281856 | 9048 | 1491 |
| batch8 | no-skill | True | 380.7 | 9.8 | 485566 | 438016 | 8472 | 955 |
| batch8 | original | True | 495.8 | 26.6 | 363598 | 332032 | 7468 | 405 |
| batch9 | no-skill | True | 446.2 | 28.4 | 842348 | 748800 | 8061 | 1000 |
| batch9 | original | True | 526.0 | 25.4 | 638815 | 564864 | 6751 | 1370 |
| batch10 | no-skill | True | 340.5 | 24.7 | 290180 | 254336 | 6817 | 1768 |
| batch10 | original | False | 295.5 | 24.0 | 230325 | 197632 | 5329 | 696 |
