# similarity-search-patterns Reproduction

- Completed runs: 20/20
- Pytest pass: 12/20
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-golang:latest`; pytest verifier only
- Model: `gpt-5.5`
- Repo commit: `4bec0269ee2a32c8df31d4c7d97cde4971e5ba14`
- Conditions: no-skill, original
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 10 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 6 | 0.600 | 778.8 | 1 |
| original | 10 | 6 | 0.600 | 719.2 | 3787 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | False | 265.4 | 189.0 | 265007 | 203904 | 9076 | 1223 |
| batch1 | original | False | 190.3 | 107.3 | 188755 | 159744 | 6322 | 1064 |
| batch2 | no-skill | True | 250.4 | 3.6 | 203484 | 169728 | 4603 | 1010 |
| batch2 | original | True | 210.4 | 3.3 | 240582 | 209152 | 5506 | 1033 |
| batch3 | no-skill | True | 275.5 | 76.8 | 396891 | 366592 | 9659 | 1498 |
| batch3 | original | True | 330.5 | 88.6 | 677199 | 638592 | 9978 | 1687 |
| batch4 | no-skill | True | 265.4 | 3.8 | 356758 | 303232 | 8931 | 1126 |
| batch4 | original | True | 300.5 | 3.8 | 826370 | 792064 | 9807 | 1308 |
| batch5 | no-skill | False | 1247.1 | 134.2 | 6300576 | 6190720 | 20818 | 2891 |
| batch5 | original | False | 1307.2 | 128.6 | 5175250 | 5065088 | 19236 | 1739 |
| batch6 | no-skill | True | 360.6 | 3.4 | 461844 | 395776 | 14506 | 2079 |
| batch6 | original | True | 295.5 | 3.4 | 402942 | 331392 | 11990 | 1434 |
| batch7 | no-skill | False | 1657.7 | 373.5 | 6435160 | 6336384 | 22721 | 4030 |
| batch7 | original | False | 986.6 | 383.9 | 2606614 | 2553472 | 16088 | 1898 |
| batch8 | no-skill | True | 300.5 | 8.5 | 137953 | 85760 | 8975 | 1061 |
| batch8 | original | True | 340.5 | 3.6 | 401392 | 359296 | 10521 | 293 |
| batch9 | no-skill | True | 1522.5 | 424.0 | 6454785 | 6240640 | 22610 | 5623 |
| batch9 | original | True | 1527.5 | 292.2 | 1946711 | 1793792 | 16894 | 3903 |
| batch10 | no-skill | False | 1642.7 | 41.9 | 1932986 | 1797504 | 18404 | 2906 |
| batch10 | original | False | 1703.1 | 40.9 | 4406773 | 4219136 | 20929 | 3167 |
