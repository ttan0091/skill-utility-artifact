# SkillsBench 外部候选复现实验：manufacturing-fjsp-optimization

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: flexible job-shop scheduling optimization with downtime and policy constraints.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 335.5 | 488910 | 436096 | 11556 | 1547 | 0 |
| original | 1 | 0 | 0.000 | 545.8 | 1081364 | 1018752 | 19013 | 9083 | 2091 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| manufacturing-fjsp-optimization__no-skill__r1 | no-skill | False | 0.0 | 335.5 | 35.7 | 40 | 6 | 488910 | 436096 | 11556 | 1547 |
| manufacturing-fjsp-optimization__original__r1 | original | False | 0.0 | 545.8 | 34.4 | 43 | 10 | 1081364 | 1018752 | 19013 | 9083 |
