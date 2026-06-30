# SkillsBench 外部候选复现实验：lab-unit-harmonization

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：Verifier note: without skill Claude and GPT-5.2 each pass 22/41 conversion tests; with skill both pass 41/41.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.750 | 230.2 | 267852 | 245376 | 8146 | 2702 | 0 |
| original | 1 | 1 | 1.000 | 230.2 | 516596 | 464128 | 8075 | 1335 | 7019 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| lab-unit-harmonization__no-skill__r1 | no-skill | False | 0.75 | 230.2 | 17.8 | 267852 | 245376 | 8146 | 2702 |
| lab-unit-harmonization__original__r1 | original | True | 1.0 | 230.2 | 17.4 | 516596 | 464128 | 8075 | 1335 |
