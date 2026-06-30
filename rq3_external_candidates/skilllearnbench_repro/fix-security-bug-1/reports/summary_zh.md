# SkillLearnBench 复现：fix-security-bug-1

## 本地设置

- 模型：gpt-5.5
- Docker image：ra3-skilllearnbench-fix-security-bug-1-codex-arm64:latest
- 架构：linux/arm64
- verifier：tasks/fix-security-bug/fix-security-bug-1/tests/test.sh
- 基础镜像预热：Druid Maven 依赖解析成功，耗时约 15 分 49 秒

## 结果

| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| no-skill | 1 | 992.83 | 7438834 | 6988928 | 17983 | 4562 | 540 | 0 |

## 结论

- 论文报告该 task 的 no skill 为 0.00，human-authored 为 100.00。
- 本地 Codex no-skill 单次已经通过 verifier，reward=1。
- 因此该 task 不满足 no-skill 弱、with-skill 强的主实验筛选条件。
- human-authored 条件暂未运行，原因是 no-skill 已通过，继续运行只能验证原始 skill 是否也通过，不能提供 skill 增益信号，且 no-skill 单次已消耗约 743.9 万 input tokens。

## 文件位置

- 运行目录：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs
- 原始 JSONL：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs/<condition>/artifacts/codex_events.jsonl
- verifier 日志：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs/<condition>/logs/verifier/test_sh_output.log
- Druid diff：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs/<condition>/artifacts/druid_diff.patch
- patch 文件：<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs/<condition>/artifacts/patches
