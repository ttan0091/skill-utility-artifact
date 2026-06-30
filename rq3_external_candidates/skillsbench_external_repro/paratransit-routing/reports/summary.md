# SkillsBench 外部候选复现实验：paratransit-routing

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: paratransit dial-a-ride routing with pickup/dropoff, capacity, time-window, and route consistency constraints.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 771.2 | 1047077 | 971648 | 13484 | 2420 | 0 |
| original | 1 | 0 | 0.000 | 926.5 | 1231465 | 1140992 | 14376 | 3443 | 3709 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| paratransit-routing__no-skill__r1 | no-skill | False | 0.0 | 771.2 | 307.0 | 52 | 14 | 1047077 | 971648 | 13484 | 2420 |
| paratransit-routing__original__r1 | original | False | 0.0 | 926.5 | 307.0 | 46 | 10 | 1231465 | 1140992 | 14376 | 3443 |
