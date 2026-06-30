# istio-traffic-management Reproduction

- Completed runs: 40/40
- Pytest pass: 29/40
- Execution: Codex inside Docker image `zhangyiiiiii/swe-skills-bench-python:latest`; pytest verifier only
- Model: `gpt-5.5`
- Repo commit: `f9e2236290e696a1ffae4c6c4e41ec3253fafb1e`
- Conditions: no-skill, no-skill-karpathy, original, original-karpathy
- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.

## By Condition

| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 7 | 0.700 | 282.3 | 1 |
| no-skill-karpathy | 10 | 7 | 0.700 | 268.4 | 541 |
| original | 10 | 8 | 0.800 | 236.3 | 1439 |
| original-karpathy | 10 | 7 | 0.700 | 282.3 | 1980 |

## Runs

| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| batch1 | no-skill | True | 215.3 | 3.6 | 221157 | 171520 | 5445 | 1209 |
| batch1 | no-skill-karpathy | True | 265.2 | 1.4 | 266852 | 221184 | 6541 | 2307 |
| batch1 | original | True | 190.3 | 3.8 | 260390 | 208000 | 5151 | 1186 |
| batch1 | original-karpathy | True | 245.3 | 1.1 | 362959 | 304896 | 6716 | 1849 |
| batch2 | no-skill | False | 265.3 | 3.6 | 230412 | 171264 | 4498 | 520 |
| batch2 | no-skill-karpathy | False | 160.7 | 1.7 | 149628 | 131584 | 3484 | 384 |
| batch2 | original | True | 185.2 | 3.6 | 271852 | 209408 | 4671 | 793 |
| batch2 | original-karpathy | False | 225.2 | 1.2 | 313114 | 268544 | 4854 | 855 |
| batch3 | no-skill | False | 390.4 | 4.5 | 488494 | 397184 | 13549 | 2312 |
| batch3 | no-skill-karpathy | False | 360.3 | 1.1 | 449007 | 366720 | 12677 | 1892 |
| batch3 | original | False | 330.3 | 4.7 | 534250 | 415232 | 12569 | 2414 |
| batch3 | original-karpathy | False | 405.6 | 1.2 | 890604 | 813056 | 14250 | 2270 |
| batch4 | no-skill | True | 200.2 | 4.6 | 225443 | 183424 | 6023 | 424 |
| batch4 | no-skill-karpathy | True | 185.1 | 1.3 | 163152 | 114688 | 5211 | 62 |
| batch4 | original | True | 185.2 | 4.4 | 235590 | 192640 | 5499 | 218 |
| batch4 | original-karpathy | True | 200.4 | 1.1 | 204683 | 140288 | 5497 | 319 |
| batch5 | no-skill | True | 215.2 | 3.7 | 268409 | 200064 | 4931 | 292 |
| batch5 | no-skill-karpathy | True | 195.3 | 1.6 | 145709 | 121600 | 4458 | 343 |
| batch5 | original | True | 150.2 | 4.0 | 157008 | 98944 | 4285 | 186 |
| batch5 | original-karpathy | True | 180.3 | 1.0 | 181531 | 138752 | 4631 | 369 |
| batch6 | no-skill | True | 470.5 | 4.0 | 180610 | 137984 | 5529 | 781 |
| batch6 | no-skill-karpathy | True | 215.4 | 1.4 | 232113 | 171264 | 6501 | 1296 |
| batch6 | original | True | 195.2 | 5.0 | 211089 | 171264 | 5778 | 1459 |
| batch6 | original-karpathy | True | 250.3 | 1.1 | 270476 | 195200 | 6368 | 1289 |
| batch7 | no-skill | False | 420.4 | 4.6 | 1317014 | 1169152 | 15145 | 2376 |
| batch7 | no-skill-karpathy | False | 460.8 | 3.1 | 1724432 | 1596544 | 15797 | 2585 |
| batch7 | original | False | 430.5 | 4.5 | 943967 | 814848 | 15641 | 2595 |
| batch7 | original-karpathy | False | 465.6 | 1.2 | 1445402 | 1372672 | 16845 | 2754 |
| batch8 | no-skill | True | 255.3 | 4.1 | 262237 | 208000 | 8765 | 739 |
| batch8 | no-skill-karpathy | True | 445.7 | 1.4 | 281166 | 222720 | 9385 | 1206 |
| batch8 | original | True | 210.3 | 4.1 | 156744 | 110208 | 8155 | 597 |
| batch8 | original-karpathy | True | 215.2 | 1.2 | 173494 | 133120 | 8251 | 452 |
| batch9 | no-skill | True | 240.3 | 14.5 | 281633 | 203776 | 8625 | 1311 |
| batch9 | no-skill-karpathy | True | 230.3 | 7.7 | 209977 | 166272 | 7129 | 1029 |
| batch9 | original | True | 345.5 | 8.7 | 262812 | 222848 | 8956 | 1203 |
| batch9 | original-karpathy | True | 355.4 | 2.9 | 224813 | 163712 | 7745 | 732 |
| batch10 | no-skill | True | 150.2 | 4.6 | 164128 | 121856 | 3921 | 170 |
| batch10 | no-skill-karpathy | True | 165.3 | 1.9 | 117943 | 72960 | 3925 | 118 |
| batch10 | original | True | 140.1 | 4.9 | 155903 | 127616 | 4101 | 139 |
| batch10 | original-karpathy | True | 280.3 | 1.1 | 155112 | 116352 | 4248 | 280 |
