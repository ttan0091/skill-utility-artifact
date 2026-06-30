# SkillsBench 外部候选复现实验：energy-unit-commitment

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: power-system unit commitment task with operating constraints and MILP-style workflow.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 505.7 | 330479 | 286080 | 9666 | 1250 | 0 |
| original | 1 | 0 | 0.000 | 1812.7 | 678712 | 588672 | 12212 | 1983 | 5045 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| energy-unit-commitment__no-skill__r1 | no-skill | False | 0.0 | 505.7 | 199.1 | 20 | 0 | 330479 | 286080 | 9666 | 1250 |
| energy-unit-commitment__original__r1 | original | False | 0.0 | 1812.7 | 209.1 | 32 | 4 | 678712 | 588672 | 12212 | 1983 |
