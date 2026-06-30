# Risk Metrics 全量实验中文版摘要

## 实验概况

- Skill：`risk-metrics-calculation`
- 完成 runs：80/80
- Pytest 通过：80/80
- 执行方式：Codex 在 Docker image `swe-skills-bench-python-risk-deps:local` 内运行
- 模型：`gpt-5.5`
- 条件：`no-skill`、`original`、`minimal`、`checklist`、`narrative`、`example-driven`、`code-template`、`hybrid`

## 重要解释

这份结果不能直接作为“保真写法变体实验”的最终证据。原因是后续复盘时我们确认：早期 rewrite variants 存在信息压缩和保真性不足的问题，尤其不适合回答“同等信息量下不同写法是否节省 token”这个问题。

可靠可引用的部分是 reproduction 对照：
- `no-skill`：10/10
- `original`：10/10

这说明在本地 Codex 设置下，`risk-metrics-calculation` 没有复现论文中 original skill 相对 no-skill 的优势，因为 no-skill 已经满分。

## 按条件汇总

| 条件 | runs | 通过 | 平均 Codex 秒数 | skill token 估算 |
| --- | ---: | ---: | ---: | ---: |
| no-skill | 10 | 10 | 303.5 | 1 |
| original | 10 | 10 | 304.0 | 4243 |
| minimal | 10 | 10 | 311.5 | 234 |
| checklist | 10 | 10 | 321.5 | 396 |
| narrative | 10 | 10 | 312.0 | 396 |
| example-driven | 10 | 10 | 266.0 | 398 |
| code-template | 10 | 10 | 311.6 | 356 |
| hybrid | 10 | 10 | 301.4 | 426 |

## 按 batch 汇总

| batch | runs | 通过 |
| --- | ---: | ---: |
| batch1 | 8 | 8 |
| batch2 | 8 | 8 |
| batch3 | 8 | 8 |
| batch4 | 8 | 8 |
| batch5 | 8 | 8 |
| batch6 | 8 | 8 |
| batch7 | 8 | 8 |
| batch8 | 8 | 8 |
| batch9 | 8 | 8 |
| batch10 | 8 | 8 |

## Reproduction 结论

| 条件 | runs | 通过 | 通过率 | 平均 Codex 秒数 | skill token 估算 |
| --- | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 10 | 100.0% | 303.5 | 1 |
| original | 10 | 10 | 100.0% | 304.0 | 4243 |

论文中 `risk-metrics-calculation` 的结果是：
- 带 skill：100.0%
- 无 skill：70.0%
- 论文提升：+30.0%

本地 Codex 结果是：
- original：10/10
- no-skill：10/10
- 本地提升：0.0%

因此，该 skill 不适合作为后续写法变体主实验对象。

## 原始明细

英文原始明细保留在：
- `<LOCAL_RA3_ROOT>/5.25/swe_codex_risk_full_deps/reports/risk_full_summary.md`
- `<LOCAL_RA3_ROOT>/5.25/swe_codex_risk_full_deps/reports/risk_full_summary.json`

其中 `risk_full_summary.md` 包含全部 80 个 run 的逐 batch 明细，包括 `codex_sec`、`eval_sec`、`input`、`cached_input`、`output`、`reasoning`。
