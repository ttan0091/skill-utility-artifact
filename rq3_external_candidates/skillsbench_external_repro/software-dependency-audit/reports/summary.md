# SkillsBench 外部候选复现实验：software-dependency-audit

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: offline dependency vulnerability scanning with Trivy and CSV reporting.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 170.3 | 195393 | 158976 | 3389 | 949 | 0 |
| original | 1 | 1 | 1.000 | 430.7 | 209679 | 174208 | 2619 | 202 | 7032 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| software-dependency-audit__no-skill__r1 | no-skill | False | 0.0 | 170.3 | 25.3 | 20 | 0 | 195393 | 158976 | 3389 | 949 |
| software-dependency-audit__original__r1 | original | True | 1.0 | 430.7 | 25.0 | 32 | 0 | 209679 | 174208 | 2619 | 202 |
