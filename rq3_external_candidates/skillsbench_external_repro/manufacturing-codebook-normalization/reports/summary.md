# SkillsBench 外部候选复现实验：manufacturing-codebook-normalization

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: manufacturing defect reason codebook normalization with station and product constraints.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 435.5 | 1424603 | 1334144 | 12862 | 2575 | 0 |
| original | 1 | 0 | 0.000 | 450.6 | 1222513 | 1133440 | 12084 | 2434 | 1248 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| manufacturing-codebook-normalization__no-skill__r1 | no-skill | False | 0.0 | 435.5 | 48.1 | 40 | 6 | 1424603 | 1334144 | 12862 | 2575 |
| manufacturing-codebook-normalization__original__r1 | original | False | 0.0 | 450.6 | 53.2 | 40 | 4 | 1222513 | 1133440 | 12084 | 2434 |
