# SkillsBench 外部候选复现实验：offer-letter-generator

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench top-10 gain task: DOCX offer letter template filling with conditional sections.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 240.4 | 91052 | 84096 | 2486 | 469 | 0 |
| original | 1 | 0 | 0.000 | 150.3 | 128644 | 113536 | 2516 | 295 | 1604 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| offer-letter-generator__no-skill__r1 | no-skill | False | 0.0 | 240.4 | 81.2 | 16 | 2 | 91052 | 84096 | 2486 | 469 |
| offer-letter-generator__original__r1 | original | False | 0.0 | 150.3 | 21.0 | 24 | 2 | 128644 | 113536 | 2516 | 295 |
