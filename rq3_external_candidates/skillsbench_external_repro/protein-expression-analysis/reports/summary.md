# SkillsBench 外部候选复现实验：protein-expression-analysis

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: spreadsheet-based protein expression analysis.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 1 | 1.000 | 350.3 | 862513 | 803328 | 12029 | 3144 | 0 |
| original | 1 | 1 | 1.000 | 165.2 | 321726 | 292096 | 4230 | 1349 | 4329 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| protein-expression-analysis__no-skill__r1 | no-skill | True | 1.0 | 350.3 | 30.1 | 40 | 0 | 862513 | 803328 | 12029 | 3144 |
| protein-expression-analysis__original__r1 | original | True | 1.0 | 165.2 | 67.0 | 22 | 0 | 321726 | 292096 | 4230 | 1349 |
