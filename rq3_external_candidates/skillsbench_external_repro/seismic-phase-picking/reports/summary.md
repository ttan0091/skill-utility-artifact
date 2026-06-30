# SkillsBench 外部候选复现实验：seismic-phase-picking

- 模型：`gpt-5.5`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 论文或任务注释：SkillsBench candidate: seismic phase picking using waveform preprocessing and SeisBench/ObsPy APIs.

## 条件汇总

| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 1 | 0 | 0.000 | 571.2 | 1177074 | 994304 | 11084 | 4555 | 0 |
| original | 1 | 0 | 0.000 | 350.6 | 921806 | 867072 | 8277 | 1603 | 15510 |

## 单次运行

| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seismic-phase-picking__no-skill__r1 | no-skill | False | 0.0 | 571.2 | 52.5 | 32 | 0 | 1177074 | 994304 | 11084 | 4555 |
| seismic-phase-picking__original__r1 | original | False | 0.0 | 350.6 | 51.7 | 42 | 2 | 921806 | 867072 | 8277 | 1603 |
