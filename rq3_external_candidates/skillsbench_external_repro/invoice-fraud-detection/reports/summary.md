# SkillsBench 外部候选复现实验：invoice-fraud-detection

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: finance fraud detection across PDF invoices, approved vendors, and purchase orders.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 135.2 | 240533 | 201472 | 4426 | 785 | 0 |
| original | 1 | 0 | 0.000 | 175.3 | 374865 | 302848 | 5699 | 1127 | 19598 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| invoice-fraud-detection__no-skill__r1 | no-skill | False | 0.0 | 135.2 | 11.9 | 26 | 2 | 240533 | 201472 | 4426 | 785 |
| invoice-fraud-detection__original__r1 | original | False | 0.0 | 175.3 | 11.9 | 38 | 2 | 374865 | 302848 | 5699 | 1127 |
