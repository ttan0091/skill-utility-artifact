# TDD Workflow Reproduction

- Completed runs: 20/20
- Pytest pass: 5/20
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-python:latest`
- Model: `gpt-5.5`
- Repo commit: `a1a2d04ae69bd50aba9dac2783737dfda8f048c9`
- Conditions: no-skill, original
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 3 | 0.300 | 287.9 | 1 |
| original | 10 | 2 | 0.200 | 363.5 | 2290 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | False | 240.4 | 4.2 | 172904 | 138496 | 5009 | 1044 |
| batch1 | original | False | 265.5 | 4.0 | 325433 | 286848 | 6154 | 1709 |
| batch2 | no-skill | False | 210.2 | 8.0 | 215054 | 191616 | 5400 | 1108 |
| batch2 | original | False | 200.2 | 6.0 | 230636 | 184448 | 4765 | 801 |
| batch3 | no-skill | True | 210.2 | 7.3 | 331851 | 286208 | 4809 | 1213 |
| batch3 | original | False | 215.2 | 9.6 | 443806 | 397696 | 3983 | 545 |
| batch4 | no-skill | False | 170.2 | 78.1 | 163971 | 142976 | 3442 | 636 |
| batch4 | original | False | 295.4 | 42.7 | 279271 | 238720 | 3656 | 937 |
| batch5 | no-skill | True | 230.2 | 44.3 | 177358 | 146944 | 2731 | 575 |
| batch5 | original | True | 255.3 | 47.2 | 334811 | 299264 | 3156 | 608 |
| batch6 | no-skill | True | 525.9 | 17.2 | 471335 | 422912 | 13958 | 1471 |
| batch6 | original | True | 1126.7 | 95.0 | 1819701 | 1738368 | 15931 | 2156 |
| batch7 | no-skill | False | 310.5 | 7.1 | 229201 | 185600 | 4739 | 1421 |
| batch7 | original | False | 291.1 | 10.7 | 225445 | 185856 | 4315 | 1309 |
| batch8 | no-skill | False | 465.4 | 19.3 | 495450 | 467456 | 5708 | 1359 |
| batch8 | original | False | 350.4 | 15.6 | 565383 | 524416 | 5980 | 1217 |
| batch9 | no-skill | False | 270.4 | 23.5 | 297110 | 268160 | 5749 | 1661 |
| batch9 | original | False | 310.3 | 35.7 | 435888 | 386304 | 7517 | 2755 |
| batch10 | no-skill | False | 245.2 | 101.7 | 169721 | 139904 | 3323 | 414 |
| batch10 | original | False | 325.4 | 73.9 | 438960 | 393984 | 4299 | 885 |
