# SkillsBench 外部候选复现实验：suricata-custom-exfil

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: cybersecurity workflow task requiring Suricata rule authoring and pcap validation.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 1 | 1.000 | 130.2 | 169158 | 119680 | 3283 | 1229 | 0 |
| original | 1 | 1 | 1.000 | 190.3 | 446018 | 389760 | 5858 | 1911 | 2348 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| suricata-custom-exfil__no-skill__r1 | no-skill | True | 1.0 | 130.2 | 16.8 | 36 | 2 | 169158 | 119680 | 3283 | 1229 |
| suricata-custom-exfil__original__r1 | original | True | 1.0 | 190.3 | 16.7 | 32 | 10 | 446018 | 389760 | 5858 | 1911 |
