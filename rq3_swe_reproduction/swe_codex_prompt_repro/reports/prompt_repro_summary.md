# Prompt Engineering Patterns Reproduction

- Completed runs: 40/40
- Pytest pass: 20/40
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-python:latest`
- Model: `gpt-5.5`
- Repo commit: `5fd07f7f94645c4298cd917b586b7ba5e2b2ce43`
- Conditions: no-skill, no-skill-karpathy, original, original-karpathy
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 10 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 4 | 0.400 | 496.5 | 1 |
| no-skill-karpathy | 10 | 5 | 0.500 | 355.6 | 541 |
| original | 10 | 6 | 0.600 | 517.3 | 1394 |
| original-karpathy | 10 | 5 | 0.500 | 294.9 | 1935 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | False | 205.2 | 5.2 | 160260 | 135040 | 5896 | 295 |
| batch1 | no-skill-karpathy | True | 225.4 | 2.9 | 190792 | 134016 | 6438 | 847 |
| batch1 | original | True | 255.2 | 5.0 | 312271 | 278784 | 7311 | 818 |
| batch1 | original-karpathy | True | 220.3 | 1.5 | 209867 | 178048 | 7265 | 1012 |
| batch2 | no-skill | True | 470.9 | 16.4 | 445197 | 379904 | 9129 | 996 |
| batch2 | no-skill-karpathy | True | 315.5 | 1.3 | 546187 | 489216 | 9671 | 1737 |
| batch2 | original | True | 736.3 | 10.3 | 851353 | 788864 | 11911 | 1955 |
| batch2 | original-karpathy | True | 285.4 | 1.1 | 510481 | 467584 | 8953 | 1418 |
| batch3 | no-skill | False | 971.4 | 32.1 | 2115119 | 1975552 | 20529 | 4247 |
| batch3 | no-skill-karpathy | False | 340.6 | 3.0 | 507916 | 418944 | 11726 | 1941 |
| batch3 | original | False | 781.2 | 36.3 | 1380526 | 1257984 | 14386 | 2983 |
| batch3 | original-karpathy | False | 395.5 | 1.9 | 1366260 | 1272960 | 14193 | 3079 |
| batch4 | no-skill | False | 562.5 | 22.9 | 541658 | 483328 | 10327 | 2360 |
| batch4 | no-skill-karpathy | False | 350.6 | 1.9 | 556065 | 474240 | 10807 | 3235 |
| batch4 | original | False | 545.6 | 14.2 | 1186064 | 1068672 | 12615 | 1994 |
| batch4 | original-karpathy | False | 255.4 | 1.3 | 543251 | 475648 | 8743 | 839 |
| batch5 | no-skill | True | 570.7 | 18.5 | 1121492 | 1028992 | 11240 | 2309 |
| batch5 | no-skill-karpathy | True | 405.7 | 1.5 | 862938 | 777600 | 12511 | 3704 |
| batch5 | original | True | 736.1 | 11.1 | 2512301 | 2395776 | 13864 | 3790 |
| batch5 | original-karpathy | True | 320.5 | 1.0 | 915277 | 835200 | 11504 | 2379 |
| batch6 | no-skill | False | 490.6 | 15.1 | 558900 | 506752 | 14293 | 1144 |
| batch6 | no-skill-karpathy | False | 350.5 | 2.1 | 346744 | 273792 | 13118 | 983 |
| batch6 | original | True | 470.7 | 18.0 | 646736 | 550144 | 14798 | 1213 |
| batch6 | original-karpathy | False | 305.4 | 1.2 | 334034 | 302592 | 13059 | 906 |
| batch7 | no-skill | False | 580.9 | 16.3 | 1371119 | 1311744 | 15462 | 3427 |
| batch7 | no-skill-karpathy | False | 495.8 | 2.9 | 1231065 | 1168000 | 13396 | 3776 |
| batch7 | original | False | 485.8 | 32.2 | 1278399 | 1216512 | 11793 | 2573 |
| batch7 | original-karpathy | False | 400.5 | 1.7 | 1011959 | 900992 | 15087 | 3420 |
| batch8 | no-skill | True | 345.5 | 15.8 | 556041 | 484352 | 9705 | 2188 |
| batch8 | no-skill-karpathy | True | 270.4 | 1.7 | 367129 | 279424 | 7205 | 618 |
| batch8 | original | True | 470.7 | 9.5 | 981053 | 892288 | 10940 | 1901 |
| batch8 | original-karpathy | True | 230.3 | 0.9 | 373567 | 327552 | 7337 | 611 |
| batch9 | no-skill | True | 426.3 | 33.4 | 520609 | 462592 | 10377 | 1391 |
| batch9 | no-skill-karpathy | True | 395.6 | 9.7 | 604092 | 542336 | 10478 | 1726 |
| batch9 | original | True | 385.6 | 22.7 | 670644 | 633472 | 9132 | 679 |
| batch9 | original-karpathy | True | 235.3 | 4.0 | 401028 | 373632 | 8140 | 923 |
| batch10 | no-skill | False | 340.5 | 17.7 | 543337 | 485632 | 9461 | 1147 |
| batch10 | no-skill-karpathy | False | 405.6 | 4.1 | 1177872 | 1083648 | 11593 | 2737 |
| batch10 | original | False | 305.5 | 6.9 | 458766 | 416256 | 8390 | 1306 |
| batch10 | original-karpathy | False | 300.4 | 1.4 | 699384 | 654848 | 11199 | 1116 |
