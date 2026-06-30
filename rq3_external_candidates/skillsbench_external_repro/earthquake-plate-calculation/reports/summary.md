# SkillsBench 外部候选复现实验：earthquake-plate-calculation

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: geospatial plate boundary distance calculation.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 140.2 | 155607 | 127744 | 4328 | 1326 | 0 |
| original | 1 | 1 | 1.000 | 110.1 | 235709 | 199168 | 3399 | 661 | 1791 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| earthquake-plate-calculation__no-skill__r1 | no-skill | False | 0.0 | 140.2 | 32.5 | 18 | 0 | 155607 | 127744 | 4328 | 1326 |
| earthquake-plate-calculation__original__r1 | original | True | 1.0 | 110.1 | 121.9 | 20 | 0 | 235709 | 199168 | 3399 | 661 |
