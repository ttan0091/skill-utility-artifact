# distributed-tracing Reproduction

- Completed runs: 20/20
- Pytest pass: 10/20
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-golang:latest`; pytest verifier only
- Model: `gpt-5.5`
- Repo commit: `01ca8295bb51a66326354322b829b1e2cd2cf7aa`
- Conditions: no-skill, original
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 13 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 5 | 0.500 | 618.5 | 1 |
| original | 10 | 5 | 0.500 | 616.5 | 2314 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | True | 620.9 | 11.7 | 1186164 | 1096960 | 9824 | 2705 |
| batch1 | original | True | 801.2 | 3.9 | 2344617 | 2275200 | 10336 | 3319 |
| batch2 | no-skill | False | 490.8 | 65.4 | 1458199 | 1351808 | 12202 | 2805 |
| batch2 | original | False | 385.7 | 67.8 | 1246643 | 1189376 | 8368 | 1534 |
| batch3 | no-skill | True | 470.8 | 45.4 | 1572612 | 1454848 | 12720 | 1316 |
| batch3 | original | False | 696.2 | 28.4 | 2482213 | 2374656 | 16274 | 2001 |
| batch4 | no-skill | True | 300.5 | 4.7 | 296095 | 277888 | 7224 | 870 |
| batch4 | original | True | 295.5 | 5.4 | 341295 | 293888 | 7498 | 1049 |
| batch5 | no-skill | False | 510.8 | 65.2 | 1402289 | 1299328 | 13249 | 3349 |
| batch5 | original | False | 535.8 | 65.0 | 2086457 | 1978112 | 13439 | 3340 |
| batch6 | no-skill | True | 245.4 | 3.5 | 290852 | 238976 | 8935 | 2210 |
| batch6 | original | True | 265.4 | 3.6 | 424692 | 370304 | 8845 | 2149 |
| batch7 | no-skill | False | 656.1 | 29.0 | 2489139 | 2345344 | 17382 | 2736 |
| batch7 | original | False | 515.8 | 30.3 | 1779163 | 1665664 | 14144 | 1802 |
| batch8 | no-skill | False | 1026.2 | 17.1 | 3610452 | 3452288 | 17947 | 2606 |
| batch8 | original | True | 1136.6 | 4.8 | 4808259 | 4618496 | 18585 | 3457 |
| batch9 | no-skill | True | 937.0 | 221.5 | 2678363 | 2565248 | 17668 | 2094 |
| batch9 | original | True | 967.0 | 202.8 | 1872870 | 1817856 | 14652 | 2599 |
| batch10 | no-skill | False | 926.4 | 198.5 | 1554535 | 1459072 | 11048 | 2790 |
| batch10 | original | False | 565.9 | 212.4 | 1522363 | 1451008 | 11044 | 2685 |
