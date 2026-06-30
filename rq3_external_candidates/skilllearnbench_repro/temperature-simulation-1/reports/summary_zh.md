# SkillLearnBench 复现：temperature-simulation-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-temperature-simulation-1-codex-amd64:latest
- 架构：linux/amd64
- verifier：tasks/temperature-simulation/temperature-simulation-1/tests/test.sh

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 0 | 900.16 | 0 | 0 | 0 | 0 | 608 | 0 |
| human-authored | 0 | 900.18 | 0 | 0 | 0 | 0 | 640 | 3664 |

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs/<condition>/artifacts/codex_events.jsonl
- Codex final：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs/<condition>/artifacts/codex_final.txt
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs/<condition>/logs/verifier/test-stdout.txt
- metrics：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs/<condition>/artifacts/metrics.json
- GLM 输出：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs/<condition>/artifacts/output
