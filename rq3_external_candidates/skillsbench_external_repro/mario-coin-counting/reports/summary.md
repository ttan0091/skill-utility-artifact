# SkillsBench 外部候选复现实验：mario-coin-counting

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: Mario video keyframe extraction and object counting.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 881.2 | 1933717 | 1741568 | 12295 | 4179 | 0 |
| original | 1 | 0 | 0.000 | 290.3 | 872578 | 802944 | 6556 | 1702 | 2293 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mario-coin-counting__no-skill__r1 | no-skill | False | 0.0 | 881.2 | 87.3 | 60 | 2 | 1933717 | 1741568 | 12295 | 4179 |
| mario-coin-counting__original__r1 | original | False | 0.0 | 290.3 | 84.2 | 56 | 2 | 872578 | 802944 | 6556 | 1702 |
