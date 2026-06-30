# SkillLearnBench 复现：stock-data-visualization-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-stock-data-visualization-1-codex-arm64:latest
- 架构：linux/arm64
- verifier：tasks/stock-data-visualization/stock-data-visualization-1/tests/test.sh

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 0 | 226.08 | 263358 | 202240 | 8876 | 1386 | 619 | 0 |
| human-authored | 1 | 316.6 | 674874 | 594432 | 9828 | 1872 | 651 | 1638 |

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs/<condition>/artifacts/codex_events.jsonl
- Codex final：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs/<condition>/artifacts/codex_final.txt
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs/<condition>/logs/verifier/test_sh_output.log
- verifier 截图：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs/<condition>/logs/verifier/visualization.png
- 输出目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs/<condition>/artifacts/output
