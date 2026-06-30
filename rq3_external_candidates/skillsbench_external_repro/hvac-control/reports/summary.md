# SkillsBench 外部候选复现实验：hvac-control

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: HVAC system identification, IMC/PID tuning, and closed-loop control under safety constraints.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 185.3 | 201112 | 169984 | 6471 | 1267 | 0 |
| original | 1 | 0 | 0.000 | 150.2 | 147762 | 132096 | 4552 | 729 | 4006 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hvac-control__no-skill__r1 | no-skill | False | 0.0 | 185.3 | 12.6 | 16 | 4 | 201112 | 169984 | 6471 | 1267 |
| hvac-control__original__r1 | original | False | 0.0 | 150.2 | 12.2 | 24 | 2 | 147762 | 132096 | 4552 | 729 |
