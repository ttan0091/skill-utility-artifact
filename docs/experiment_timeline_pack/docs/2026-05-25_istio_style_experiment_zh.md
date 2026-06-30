# istio-traffic-management 写法变体实验

目的：只在本地 Codex 下确实显示 skill 有优势的 `istio-traffic-management` 上研究 skill 写法与 token/耗时表现。`risk-metrics-calculation` 不再作为主实验，因为本地 no-skill 已经 10/10。

实验设置：
- Agent：Codex CLI
- 模型：`gpt-5.5`
- 执行方式：Codex 在 benchmark Docker image 内执行
- 评测方式：同一 Docker image 内运行 benchmark pytest verifier
- 任务数：本地 checkout 中该 skill 有 10 个 batch
- baseline：`no-skill` 和 `original` 复用此前同设置复现实验结果
- 新增变体：4 个独立高保真改写版，未追加原始 `SKILL.md`
- 实验目录：`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_full`

## 变体信息量控制

本轮避免“几千 token 改成几百 token”的问题。原始 skill 的 token estimate 是 1439，四个改写版控制在 1312-1375，接近原始长度。

| condition | skill token estimate | 说明 |
| --- | ---: | --- |
| no-skill | 1 | 空 baseline |
| original | 1439 | 原始 `SKILL.md` |
| reference-card | 1375 | 参考卡片式组织 |
| task-workflow | 1312 | 任务流程式组织 |
| schema-first | 1359 | schema/字段优先组织 |
| debug-playbook | 1322 | 调试与校验 playbook 组织 |

coverage matrix 在：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_full/reports/coverage_matrix.md`

## 总结果

| condition | runs | pass | pass rate | 平均 Codex 秒数 | 平均 input | 平均 cached input | 平均 output | 平均 reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 7 | 70.0% | 282.3 | 363954 | 296422 | 7643 | 1013 |
| original | 10 | 8 | 80.0% | 236.3 | 318960 | 257101 | 7481 | 1079 |
| reference-card | 10 | 7 | 70.0% | 308.5 | 344173 | 291584 | 7694 | 880 |
| task-workflow | 10 | 8 | 80.0% | 307.5 | 320972 | 265856 | 7405 | 901 |
| schema-first | 10 | 8 | 80.0% | 311.0 | 430105 | 369446 | 7794 | 970 |
| debug-playbook | 10 | 7 | 70.0% | 303.0 | 330645 | 280934 | 7238 | 817 |

## 初步结论

`task-workflow` 和 `schema-first` 在通过率上达到 original 的 8/10；`reference-card` 和 `debug-playbook` 是 7/10，和 no-skill 一样。

从 token 看，`task-workflow` 的平均 input 约 320972，和 original 的 318960 非常接近，但平均 reasoning 更低。`schema-first` 通过率也达到 8/10，但平均 input 明显更高，主要受 batch7 高 token 失败 run 影响。

从稳定性看，`batch3` 和 `batch7` 对所有条件都很难：original/no-skill 在这两个 batch 也失败。`batch2` 是有区分度的 batch，original、task-workflow、schema-first 通过，而 no-skill、reference-card、debug-playbook 失败。

当前最值得继续深入的主变体是 `task-workflow`：它保持 original 的通过率，skill token 比 original 少约 9%，平均 input 几乎不增加。`schema-first` 也保真且有效，但 token 成本波动较大。

## 数据位置

完整逐 run 明细：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_full/reports/istio_style_summary.md`

JSON 汇总：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_full/reports/istio_style_summary.json`

每个 run 的独立 workspace 和日志：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_full/runs/`
