# SkillLearnBench 复现：court-form-filling-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-court-form-filling-1-codex-arm64:latest
- 架构：linux/arm64
- verifier：tasks/court-form-filling/court-form-filling-1/tests/test.sh

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 0 | 206.2 | 402622 | 310656 | 6264 | 1441 | 316 | 0 |
| human-authored | 1 | 168.3 | 439010 | 343424 | 5282 | 1268 | 359 | 1888 |

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs/<condition>/artifacts/codex_events.jsonl
- Codex final：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs/<condition>/artifacts/codex_final.txt
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs/<condition>/logs/verifier/test_sh_output.log
- 输出 PDF：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs/<condition>/artifacts/sc100-filled.pdf
