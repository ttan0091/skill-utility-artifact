# SkillLearnBench pilot: python-scala-translation-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-python-scala-translation-1-codex-arm64:latest
- 架构：linux/arm64
- verifier：tasks/python-scala-translation/python-scala-translation-1/tests/test_outputs.py

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 1 | 247.28 | 628606 | 563328 | 7653 | 1344 | 353 | 0 |
| human-authored | 1 | 306.55 | 826688 | 729728 | 9623 | 2319 | 392 | 2452 |

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/python-scala-translation-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/python-scala-translation-1/runs/<condition>/artifacts/codex_events.jsonl
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/python-scala-translation-1/runs/<condition>/logs/verifier/output.log
