# SkillsBench 外部候选复现实验：manufacturing-equipment-maintenance

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: manufacturing maintenance procedure task with domain-specific handbook and verifier.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 245.4 | 743474 | 700416 | 8143 | 1876 | 0 |
| original | 1 | 1 | 1.000 | 240.4 | 794787 | 739456 | 7852 | 1206 | 3906 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| manufacturing-equipment-maintenance__no-skill__r1 | no-skill | False | 0.0 | 245.4 | 52.5 | 40 | 2 | 743474 | 700416 | 8143 | 1876 |
| manufacturing-equipment-maintenance__original__r1 | original | True | 1.0 | 240.4 | 66.8 | 70 | 2 | 794787 | 739456 | 7852 | 1206 |
