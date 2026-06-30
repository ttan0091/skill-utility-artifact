# istio-traffic-management 写法变体实验：gpt-5.4-mini

目的：检验更弱的 Codex 模型是否更能体现 skill 的价值。实验对象仍然是本地有效 skill `istio-traffic-management`。

实验设置：
- Agent：Codex CLI
- 模型：`gpt-5.4-mini`
- 执行方式：Codex 在 benchmark Docker image 内执行
- 评测方式：同一 Docker image 内运行 benchmark pytest verifier
- 任务数：本地 checkout 中该 skill 有 10 个 batch
- 条件：`no-skill`、`original`、`reference-card`、`task-workflow`、`schema-first`、`debug-playbook`
- 所有条件均重新运行；没有复用 `gpt-5.5` 的 no-skill/original baseline
- 实验目录：`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_mini`

## 总结果

| condition | runs | pass | pass rate | skill token estimate | 平均 Codex 秒数 | 平均 input | 平均 cached input | 平均 output | 平均 reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 8 | 80.0% | 1 | 308.0 | 829405 | 779520 | 14554 | 7046 |
| original | 10 | 7 | 70.0% | 1439 | 307.5 | 659414 | 613504 | 14017 | 6668 |
| reference-card | 10 | 8 | 80.0% | 1375 | 308.5 | 539523 | 491533 | 13254 | 5952 |
| task-workflow | 10 | 7 | 70.0% | 1312 | 340.6 | 802275 | 764774 | 13856 | 6355 |
| schema-first | 10 | 7 | 70.0% | 1359 | 341.1 | 861476 | 807194 | 15115 | 7696 |
| debug-playbook | 10 | 7 | 70.0% | 1322 | 337.6 | 891520 | 836749 | 15419 | 7451 |

## 初步结论

这轮结果没有支持“更弱模型更能体现原始 skill 价值”。`gpt-5.4-mini` 下：

- `no-skill` 是 8/10。
- `original` 是 7/10，低于 no-skill。
- 4 个改写版里只有 `reference-card` 达到 8/10，和 no-skill 打平。
- `task-workflow`、`schema-first`、`debug-playbook` 都是 7/10。

从 token 看，`reference-card` 同时保持 8/10，并且平均 input、output、reasoning 都低于 no-skill 和 original，是这轮 mini 实验里最好的条件。但这不是“skill 相比 no-skill 提升成功率”，而是“某种 skill 写法在不牺牲成功率的情况下节省 token”。

## 与 gpt-5.5 对比

`gpt-5.5` 结果中，`original`、`task-workflow`、`schema-first` 都是 8/10，no-skill 是 7/10。  
`gpt-5.4-mini` 结果中，no-skill 和 `reference-card` 是 8/10，original 和其他变体是 7/10。

因此，目前不能说更弱模型更依赖 skill。相反，在本地这 10 个 `istio` batch 上，mini 的 no-skill 表现更强，原始 skill 没有体现优势。

## 数据位置

完整逐 run 明细：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_mini/reports/istio_style_summary.md`

JSON 汇总：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_mini/reports/istio_style_summary.json`

coverage matrix：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_mini/reports/coverage_matrix.md`

每个 run 的独立 workspace 和日志：
`<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_style_mini/runs/`
