# istio-traffic-management Style Experiment

- Completed runs: 60/60
- Pytest pass: 44/60
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-python:latest`; pytest verifier only
- Model: `gpt-5.4-mini`
- Repo commit: `f9e2236290e696a1ffae4c6c4e41ec3253fafb1e`
- Conditions: no-skill, original, reference-card, task-workflow, schema-first, debug-playbook
- All conditions are freshly run with gpt-5.4-mini; no baseline is imported.
- Rewritten variants are independent high-fidelity rewrites; original text is not appended.
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 8 | 0.800 | 308.0 | 1 |
| original | 10 | 7 | 0.700 | 307.5 | 1439 |
| reference-card | 10 | 8 | 0.800 | 308.5 | 1375 |
| task-workflow | 10 | 7 | 0.700 | 340.6 | 1312 |
| schema-first | 10 | 7 | 0.700 | 341.1 | 1359 |
| debug-playbook | 10 | 7 | 0.700 | 337.6 | 1322 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | True | 220.2 | 6.3 | 158985 | 143360 | 8892 | 5682 |
| batch1 | original | True | 420.4 | 3.6 | 1221729 | 1164032 | 17310 | 10450 |
| batch1 | reference-card | True | 215.2 | 4.3 | 336592 | 308608 | 9286 | 4850 |
| batch1 | task-workflow | True | 295.4 | 4.3 | 508558 | 482176 | 14895 | 9542 |
| batch1 | schema-first | True | 240.3 | 3.7 | 408351 | 386176 | 11043 | 5194 |
| batch1 | debug-playbook | True | 310.5 | 3.6 | 718359 | 680192 | 19656 | 12292 |
| batch2 | no-skill | True | 155.2 | 3.4 | 241072 | 201344 | 5982 | 2599 |
| batch2 | original | False | 140.2 | 4.1 | 251494 | 236160 | 6138 | 3342 |
| batch2 | reference-card | True | 195.3 | 14.3 | 278183 | 262528 | 5136 | 1712 |
| batch2 | task-workflow | False | 220.4 | 8.8 | 186705 | 156928 | 5625 | 2747 |
| batch2 | schema-first | False | 220.3 | 9.5 | 225827 | 198528 | 6836 | 3241 |
| batch2 | debug-playbook | False | 195.2 | 10.4 | 155084 | 122880 | 5739 | 2933 |
| batch3 | no-skill | False | 565.7 | 5.1 | 2556738 | 2441728 | 34575 | 20130 |
| batch3 | original | False | 410.4 | 4.2 | 1319910 | 1268096 | 26742 | 13361 |
| batch3 | reference-card | False | 420.7 | 4.2 | 844435 | 780288 | 21785 | 9487 |
| batch3 | task-workflow | False | 591.1 | 7.9 | 2309889 | 2207872 | 28049 | 14328 |
| batch3 | schema-first | False | 430.8 | 5.2 | 1004096 | 927488 | 25071 | 12907 |
| batch3 | debug-playbook | False | 661.2 | 4.4 | 2907326 | 2812160 | 38611 | 20628 |
| batch4 | no-skill | True | 225.4 | 11.5 | 154959 | 119936 | 9573 | 4033 |
| batch4 | original | True | 195.3 | 9.0 | 196617 | 150656 | 7237 | 1948 |
| batch4 | reference-card | True | 225.4 | 13.3 | 299275 | 241024 | 7735 | 2038 |
| batch4 | task-workflow | True | 225.3 | 23.5 | 226826 | 211200 | 8214 | 2696 |
| batch4 | schema-first | True | 315.7 | 16.2 | 489073 | 431872 | 11617 | 4679 |
| batch4 | debug-playbook | True | 265.4 | 16.0 | 192299 | 146432 | 7211 | 1774 |
| batch5 | no-skill | True | 295.5 | 16.1 | 841476 | 796544 | 12630 | 5176 |
| batch5 | original | True | 255.4 | 13.6 | 205632 | 176512 | 8641 | 3784 |
| batch5 | reference-card | True | 240.4 | 11.2 | 220506 | 185216 | 7818 | 2907 |
| batch5 | task-workflow | True | 265.4 | 16.9 | 259115 | 239872 | 10217 | 5157 |
| batch5 | schema-first | True | 290.5 | 9.9 | 305149 | 221952 | 10653 | 5164 |
| batch5 | debug-playbook | True | 290.5 | 20.3 | 223806 | 205952 | 10250 | 4640 |
| batch6 | no-skill | True | 255.5 | 4.5 | 730801 | 687360 | 9676 | 4697 |
| batch6 | original | True | 310.5 | 21.2 | 411841 | 356352 | 13702 | 8366 |
| batch6 | reference-card | True | 355.7 | 11.7 | 483922 | 423808 | 15180 | 8044 |
| batch6 | task-workflow | True | 225.5 | 8.9 | 280045 | 240768 | 7326 | 3223 |
| batch6 | schema-first | True | 225.4 | 8.0 | 298505 | 247424 | 9532 | 4535 |
| batch6 | debug-playbook | True | 230.4 | 26.7 | 316037 | 263424 | 8932 | 4709 |
| batch7 | no-skill | False | 526.0 | 4.7 | 2463385 | 2331776 | 27973 | 14155 |
| batch7 | original | False | 500.9 | 4.9 | 1849131 | 1783552 | 28777 | 14724 |
| batch7 | reference-card | False | 541.0 | 5.7 | 1855665 | 1784192 | 29579 | 15546 |
| batch7 | task-workflow | False | 506.0 | 4.8 | 2459055 | 2396672 | 29661 | 13273 |
| batch7 | schema-first | False | 776.5 | 22.9 | 4654917 | 4556800 | 44860 | 29437 |
| batch7 | debug-playbook | False | 546.0 | 4.9 | 3410144 | 3235584 | 29596 | 14320 |
| batch8 | no-skill | True | 190.3 | 14.4 | 132005 | 115968 | 9846 | 2818 |
| batch8 | original | True | 280.4 | 10.4 | 198636 | 162560 | 9493 | 2317 |
| batch8 | reference-card | True | 255.4 | 7.7 | 259564 | 210176 | 11056 | 3486 |
| batch8 | task-workflow | True | 315.5 | 15.6 | 499108 | 479232 | 11334 | 3546 |
| batch8 | schema-first | True | 260.4 | 11.5 | 189458 | 153984 | 9027 | 2368 |
| batch8 | debug-playbook | True | 255.4 | 17.9 | 141870 | 115840 | 9421 | 2772 |
| batch9 | no-skill | True | 431.1 | 22.9 | 688615 | 651648 | 18121 | 8216 |
| batch9 | original | True | 335.8 | 25.2 | 640180 | 574592 | 15239 | 6256 |
| batch9 | reference-card | True | 360.6 | 25.9 | 408139 | 388864 | 16668 | 7982 |
| batch9 | task-workflow | True | 515.9 | 16.1 | 1078252 | 1033088 | 14703 | 5888 |
| batch9 | schema-first | True | 395.9 | 19.1 | 819667 | 777856 | 14350 | 5721 |
| batch9 | debug-playbook | True | 425.7 | 24.6 | 630679 | 597376 | 17323 | 7744 |
| batch10 | no-skill | True | 215.4 | 15.0 | 326011 | 305536 | 8273 | 2951 |
| batch10 | original | True | 225.4 | 8.3 | 298973 | 262528 | 6887 | 2134 |
| batch10 | reference-card | True | 275.4 | 18.7 | 408950 | 330624 | 8297 | 3467 |
| batch10 | task-workflow | True | 245.4 | 6.6 | 215198 | 199936 | 8534 | 3148 |
| batch10 | schema-first | True | 255.4 | 22.2 | 219716 | 169856 | 8163 | 3711 |
| batch10 | debug-playbook | True | 195.4 | 9.9 | 219601 | 187648 | 7450 | 2695 |
