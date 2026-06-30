# SkillsBench 外部候选复现实验：radar-vital-signs

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: radar signal processing workflow for heart-rate and breathing-rate extraction.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 250.5 | 510840 | 461440 | 6194 | 818 | 0 |
| original | 1 | 1 | 1.000 | 215.3 | 393702 | 333696 | 6787 | 761 | 11097 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| radar-vital-signs__no-skill__r1 | no-skill | False | 0.0 | 250.5 | 9.3 | 27 | 10 | 510840 | 461440 | 6194 | 818 |
| radar-vital-signs__original__r1 | original | True | 1.0 | 215.3 | 8.2 | 40 | 4 | 393702 | 333696 | 6787 | 761 |
