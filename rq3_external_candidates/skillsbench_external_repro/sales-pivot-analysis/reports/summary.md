# SkillsBench 外部候选复现实验：sales-pivot-analysis

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: PDF and spreadsheet pivot-table analysis.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 265.2 | 413733 | 382976 | 5982 | 1046 | 0 |
| original | 1 | 0 | 0.000 | 265.2 | 461792 | 419968 | 7021 | 1508 | 3557 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sales-pivot-analysis__no-skill__r1 | no-skill | False | 0.0 | 265.2 | 12.1 | 18 | 4 | 413733 | 382976 | 5982 | 1046 |
| sales-pivot-analysis__original__r1 | original | False | 0.0 | 265.2 | 94.4 | 22 | 0 | 461792 | 419968 | 7021 | 1508 |
