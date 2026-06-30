# SkillsBench 外部候选复现实验：flood-risk-analysis

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: hydrology flood detection from USGS station records.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 530.6 | 2007476 | 1923328 | 10174 | 1656 | 0 |
| original | 1 | 0 | 0.000 | 1031.0 | 1405405 | 1306496 | 11738 | 2375 | 2888 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| flood-risk-analysis__no-skill__r1 | no-skill | False | 0.0 | 530.6 | 86.7 | 92 | 4 | 2007476 | 1923328 | 10174 | 1656 |
| flood-risk-analysis__original__r1 | original | False | 0.0 | 1031.0 | 12.5 | 64 | 8 | 1405405 | 1306496 | 11738 | 2375 |
