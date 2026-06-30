# SkillLearnBench 复现：weighted-gdp-calculation-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-weighted-gdp-calculation-1-codex-arm64:latest
- 架构：linux/arm64
- verifier：tasks/weighted-gdp-calculation/weighted-gdp-calculation-1/tests/test.sh

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 1 | 135.92 | 233449 | 203264 | 3869 | 932 | 394 | 0 |

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs/<condition>/artifacts/codex_events.jsonl
- Codex final：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs/<condition>/artifacts/codex_final.txt
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs/<condition>/logs/verifier/test_sh_output.log
- 输出 workbook：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs/<condition>/artifacts/gdp.xlsx
