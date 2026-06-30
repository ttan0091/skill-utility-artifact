# SkillsBench 外部候选复现实验：dapt-intrusion-detection

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: DAPT2020 network traffic statistics and intrusion flag detection from pcap.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 480.7 | 443622 | 397440 | 12766 | 1730 | 0 |
| original | 1 | 0 | 0.000 | 385.6 | 615053 | 542080 | 10688 | 1663 | 6652 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dapt-intrusion-detection__no-skill__r1 | no-skill | False | 0.0 | 480.7 | 38.7 | 28 | 6 | 443622 | 397440 | 12766 | 1730 |
| dapt-intrusion-detection__original__r1 | original | False | 0.0 | 385.6 | 39.7 | 42 | 0 | 615053 | 542080 | 10688 | 1663 |
