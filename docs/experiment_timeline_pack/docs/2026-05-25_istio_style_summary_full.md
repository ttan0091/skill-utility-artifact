# istio-traffic-management Style Experiment

- Completed runs: 60/60
- Pytest pass: 45/60
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-python:latest`; pytest verifier only
- Model: `gpt-5.5`
- Repo commit: `f9e2236290e696a1ffae4c6c4e41ec3253fafb1e`
- Conditions: no-skill, original, reference-card, task-workflow, schema-first, debug-playbook
- Baseline no-skill/original runs are imported from the existing same-setup reproduction when available.
- Rewritten variants are independent high-fidelity rewrites; original text is not appended.
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 7 | 0.700 | 282.3 | 1 |
| original | 10 | 8 | 0.800 | 236.3 | 1439 |
| reference-card | 10 | 7 | 0.700 | 308.5 | 1375 |
| task-workflow | 10 | 8 | 0.800 | 307.5 | 1312 |
| schema-first | 10 | 8 | 0.800 | 311.0 | 1359 |
| debug-playbook | 10 | 7 | 0.700 | 303.0 | 1322 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | True | 215.3 | 3.6 | 221157 | 171520 | 5445 | 1209 |
| batch1 | original | True | 190.3 | 3.8 | 260390 | 208000 | 5151 | 1186 |
| batch1 | reference-card | True | 295.3 | 24.7 | 334354 | 291456 | 6255 | 562 |
| batch1 | task-workflow | True | 290.3 | 21.9 | 343566 | 317312 | 6635 | 841 |
| batch1 | schema-first | True | 205.2 | 8.4 | 146986 | 126848 | 3336 | 174 |
| batch1 | debug-playbook | True | 280.3 | 20.3 | 174236 | 124672 | 4887 | 806 |
| batch2 | no-skill | False | 265.3 | 3.6 | 230412 | 171264 | 4498 | 520 |
| batch2 | original | True | 185.2 | 3.6 | 271852 | 209408 | 4671 | 793 |
| batch2 | reference-card | False | 195.4 | 10.1 | 183168 | 160000 | 3413 | 286 |
| batch2 | task-workflow | True | 215.4 | 7.4 | 231170 | 176256 | 4187 | 718 |
| batch2 | schema-first | True | 250.4 | 3.4 | 190232 | 161024 | 4284 | 508 |
| batch2 | debug-playbook | False | 155.2 | 3.9 | 170913 | 117632 | 3580 | 542 |
| batch3 | no-skill | False | 390.4 | 4.5 | 488494 | 397184 | 13549 | 2312 |
| batch3 | original | False | 330.3 | 4.7 | 534250 | 415232 | 12569 | 2414 |
| batch3 | reference-card | False | 355.4 | 26.1 | 563684 | 466048 | 14173 | 2629 |
| batch3 | task-workflow | False | 335.4 | 14.1 | 604686 | 491008 | 11818 | 2139 |
| batch3 | schema-first | False | 470.8 | 20.0 | 502255 | 434048 | 13830 | 2205 |
| batch3 | debug-playbook | False | 410.6 | 12.1 | 529756 | 462720 | 12874 | 1929 |
| batch4 | no-skill | True | 200.2 | 4.6 | 225443 | 183424 | 6023 | 424 |
| batch4 | original | True | 185.2 | 4.4 | 235590 | 192640 | 5499 | 218 |
| batch4 | reference-card | True | 275.5 | 16.8 | 158046 | 126464 | 5300 | 163 |
| batch4 | task-workflow | True | 290.6 | 24.6 | 221438 | 172672 | 5542 | 148 |
| batch4 | schema-first | True | 255.4 | 13.9 | 135716 | 109696 | 5304 | 199 |
| batch4 | debug-playbook | True | 275.4 | 32.8 | 153525 | 126976 | 5313 | 170 |
| batch5 | no-skill | True | 215.2 | 3.7 | 268409 | 200064 | 4931 | 292 |
| batch5 | original | True | 150.2 | 4.0 | 157008 | 98944 | 4285 | 186 |
| batch5 | reference-card | True | 260.4 | 13.2 | 187729 | 151808 | 4416 | 210 |
| batch5 | task-workflow | True | 295.5 | 15.0 | 289470 | 235904 | 5204 | 412 |
| batch5 | schema-first | True | 240.3 | 22.2 | 229327 | 185088 | 4546 | 180 |
| batch5 | debug-playbook | True | 220.4 | 20.0 | 152062 | 114176 | 4269 | 109 |
| batch6 | no-skill | True | 470.5 | 4.0 | 180610 | 137984 | 5529 | 781 |
| batch6 | original | True | 195.2 | 5.0 | 211089 | 171264 | 5778 | 1459 |
| batch6 | reference-card | True | 315.5 | 4.2 | 130763 | 96896 | 5331 | 657 |
| batch6 | task-workflow | True | 280.5 | 19.3 | 228776 | 186496 | 6289 | 919 |
| batch6 | schema-first | True | 280.4 | 5.9 | 214003 | 177280 | 6535 | 916 |
| batch6 | debug-playbook | True | 250.4 | 24.8 | 175336 | 150784 | 4790 | 679 |
| batch7 | no-skill | False | 420.4 | 4.6 | 1317014 | 1169152 | 15145 | 2376 |
| batch7 | original | False | 430.5 | 4.5 | 943967 | 814848 | 15641 | 2595 |
| batch7 | reference-card | False | 505.9 | 4.7 | 1073479 | 968192 | 15344 | 1950 |
| batch7 | task-workflow | False | 430.8 | 6.8 | 517003 | 433280 | 13368 | 2516 |
| batch7 | schema-first | False | 521.0 | 4.7 | 1992788 | 1816576 | 18138 | 3668 |
| batch7 | debug-playbook | False | 551.0 | 28.5 | 1329503 | 1204096 | 16302 | 2991 |
| batch8 | no-skill | True | 255.3 | 4.1 | 262237 | 208000 | 8765 | 739 |
| batch8 | original | True | 210.3 | 4.1 | 156744 | 110208 | 8155 | 597 |
| batch8 | reference-card | True | 365.7 | 16.8 | 423686 | 362368 | 10500 | 1575 |
| batch8 | task-workflow | True | 355.6 | 19.1 | 293567 | 246528 | 7716 | 502 |
| batch8 | schema-first | True | 315.5 | 10.6 | 233831 | 191104 | 8194 | 348 |
| batch8 | debug-playbook | True | 335.5 | 20.9 | 243640 | 200832 | 8018 | 211 |
| batch9 | no-skill | True | 240.3 | 14.5 | 281633 | 203776 | 8625 | 1311 |
| batch9 | original | True | 345.5 | 8.7 | 262812 | 222848 | 8956 | 1203 |
| batch9 | reference-card | True | 295.4 | 17.1 | 248733 | 195712 | 7915 | 581 |
| batch9 | task-workflow | True | 365.6 | 16.6 | 346736 | 300544 | 9316 | 662 |
| batch9 | schema-first | True | 350.6 | 18.5 | 526433 | 417920 | 9626 | 1042 |
| batch9 | debug-playbook | True | 335.5 | 19.9 | 209006 | 170880 | 7740 | 531 |
| batch10 | no-skill | True | 150.2 | 4.6 | 164128 | 121856 | 3921 | 170 |
| batch10 | original | True | 140.1 | 4.9 | 155903 | 127616 | 4101 | 139 |
| batch10 | reference-card | True | 220.3 | 18.2 | 138092 | 96896 | 4298 | 182 |
| batch10 | task-workflow | True | 215.4 | 10.9 | 133313 | 98560 | 3976 | 149 |
| batch10 | schema-first | True | 220.3 | 20.6 | 129483 | 74880 | 4152 | 460 |
| batch10 | debug-playbook | True | 215.4 | 9.7 | 168473 | 136576 | 4603 | 203 |
