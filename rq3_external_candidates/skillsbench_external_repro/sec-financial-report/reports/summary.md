# SkillsBench 外部候选复现实验：sec-financial-report

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: SEC 13F financial report analysis with fuzzy fund and stock lookup.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 190.2 | 262500 | 239232 | 4881 | 901 | 0 |
| original | 1 | 0 | 0.000 | 310.3 | 704639 | 674688 | 7453 | 1097 | 3590 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sec-financial-report__no-skill__r1 | no-skill | False | 0.0 | 190.2 | 39.1 | 52 | 0 | 262500 | 239232 | 4881 | 901 |
| sec-financial-report__original__r1 | original | False | 0.0 | 310.3 | 200.8 | 58 | 2 | 704639 | 674688 | 7453 | 1097 |
