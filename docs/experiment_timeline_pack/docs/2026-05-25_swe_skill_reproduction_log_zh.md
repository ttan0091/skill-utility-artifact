# SWE-Skills 正向案例复现记录

目的：在进入 skill 写法变体实验前，验证论文[SWE-Skills-Bench: Do Agent Skills Actually Help in Real-World Software Engineering?](https://arxiv.org/pdf/2603.15401v1)中 7 个“带 skill 优于无 skill”的 SWE-Skills case，在我们本地 Codex 设置下是否还能复现优势。

本地实验设置：
- Agent：Codex CLI
- 模型：`gpt-5.5`
- 执行方式：Codex 在 benchmark Docker image 内运行
- 对照条件：`no-skill` vs 原始 `SKILL.md`
- 本地任务数：当前 checkout 每个 skill 有 10 个 task；论文中部分 skill 报告的是 13 或 14 个 task
- 评测口径：使用 benchmark pytest verifier

### 总表

| skill | 论文带 skill | 论文无 skill | 论文提升 | 本地带skill | 本地 no-skill | 本地差值 | 结论 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `risk-metrics-calculation` | 100.0% | 70.0% | +30.0% | 10/10 | 10/10 | 0.0% | 未复现优势，no-skill 已满分 |
| `gitlab-ci-patterns` | 78.6% | 64.3% | +14.3% | 6/10 | 7/10 | -10.0% | 未复现优势，original skill 更差 |
| `prompt-engineering-patterns` | 100.0% | 90.0% | +10.0% | 6/10 | 4/10 | +20.0% | 复现优势 |
| `similarity-search-patterns` | 100.0% | 90.0% | +10.0% | 6/10 | 6/10 | 0.0% | 未复现优势，打平 |
| `distributed-tracing` | 100.0% | 92.3% | +7.7% | 5/10 | 5/10 | 0.0% | 未复现优势，打平 |
| `tdd-workflow` | 28.6% | 21.4% | +7.1% | 2/10 | 3/10 | -10.0% | 未复现优势，original skill 更差 |
| `istio-traffic-management` | 100.0% | 92.9% | +7.1% | 8/10 | 7/10 | +10.0% | 复现优势 |

### 耗时与 token 表

| skill | 条件 | 平均 Codex 秒数 | 平均 input | 平均 output | 平均 reasoning | 论文 token 成本 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `risk-metrics-calculation` | no-skill | 303.5 | 576069 | 8850 | 1876 | C- 778K |
| `risk-metrics-calculation` | original skill | 304.0 | 766343 | 9039 | 1979 | C+ 507K |
| `gitlab-ci-patterns` | no-skill | 375.7 | 452327 | 6675 | 1323 | C- 205K |
| `gitlab-ci-patterns` | original skill | 388.7 | 424751 | 6823 | 1214 | C+ 326K |
| `prompt-engineering-patterns` | no-skill | 496.5 | 793373 | 11642 | 1950 | C- 149K |
| `prompt-engineering-patterns` | original skill | 517.3 | 1027811 | 11514 | 1921 | C+ 218K |
| `similarity-search-patterns` | no-skill | 778.8 | 2294544 | 14030 | 2345 | C- 213K |
| `similarity-search-patterns` | original skill | 719.2 | 1687259 | 12727 | 1753 | C+ 144K |
| `distributed-tracing` | no-skill | 618.5 | 1653870 | 12820 | 2348 | C- 165K |
| `distributed-tracing` | original skill | 616.5 | 1890857 | 12319 | 2394 | C+ 115K |
| `tdd-workflow` | no-skill | 287.9 | 272396 | 5487 | 1090 | C- 83K |
| `tdd-workflow` | original skill | 363.5 | 509933 | 5976 | 1292 | C+ 148K |
| `istio-traffic-management` | no-skill | 282.3 | 363954 | 7643 | 1013 | C- 121K |
| `istio-traffic-management` | original skill | 236.3 | 318961 | 7481 | 1079 | C+ 95K |

7 个论文正向 case 中，本地 Codex 下复现 original skill 优势的只有 2 个：

| skill | 本地 original skill | 本地 no-skill | 本地差值 | 建议 |
| --- | ---: | ---: | ---: | --- |
| `istio-traffic-management` | 8/10 | 7/10 | +10.0% | 主实验对象 |
| `prompt-engineering-patterns` | 6/10 | 4/10 | +20.0% | 补充实验或敏感性分析 |

### **全量实验**

对`risk-metrics-calculation`这个 skill进行了全量实验：实验完成了 8 个skill 条件、10 个 task，共 80 个codex run，全部通过 pytest。从 efficiency 角度难以得出清晰结论。

| condition      | avg codex sec | avg input | avg cached | avg output | avg reasoning |
| -------------- | ------------: | --------: | ---------: | ---------: | ------------: |
| no-skill       |         303.5 |    576069 |     501158 |       8851 |          1876 |
| original       |         304.0 |    766343 |     677606 |       9039 |          1979 |
| minimal        |         311.5 |    563418 |     507981 |       8467 |          1698 |
| checklist      |         321.5 |    636183 |     575654 |       8957 |          1728 |
| narrative      |         312.0 |    566480 |     503360 |       8543 |          1581 |
| example-driven |         266.0 |    576199 |     504294 |       7884 |          1303 |
| code-template  |         311.6 |    780241 |     697766 |       9294 |          1731 |
| hybrid         |         301.4 |    592168 |     523546 |       8613 |          1565 |

### **istio-traffic-management 写法变体实验**

后续主实验不再使用 `risk-metrics-calculation`，因为本地 Codex 下 no-skill 已经 10/10，无法研究 skill 是否有用。新的主实验对象是本地复现出 skill 优势的 `istio-traffic-management`。

完成 6 个条件、10 个 batch，共 60 个 run：`no-skill`、`original`、`reference-card`、`task-workflow`、`schema-first`、`debug-playbook`。

| condition | runs | pass | pass rate | 平均 Codex 秒数 | 平均 input | 平均 cached input | 平均 output | 平均 reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 7 | 70.0% | 282.3 | 363954 | 296422 | 7643 | 1013 |
| original | 10 | 8 | 80.0% | 236.3 | 318960 | 257101 | 7481 | 1079 |
| checklist | 10 | 7 | 70.0% | 308.5 | 344173 | 291584 | 7694 | 880 |
| narrative | 10 | 8 | 80.0% | 307.5 | 320972 | 265856 | 7405 | 901 |
| example-driven | 10 | 8 | 80.0% | 311.0 | 430105 | 369446 | 7794 | 970 |
| hybrid | 10 | 7 | 70.0% | 303.0 | 330645 | 280934 | 7238 | 817 |

### **istio-traffic-management：gpt-5.4-mini 复跑**

为了检验更弱模型是否更能体现 skill 价值，又用 `gpt-5.4-mini` 对同一套 `istio-traffic-management` 条件全量重跑。

| condition | runs | pass | pass rate | skill token estimate | 平均 Codex 秒数 | 平均 input | 平均 cached input | 平均 output | 平均 reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 10 | 8 | 80.0% | 1 | 308.0 | 829405 | 779520 | 14554 | 7046 |
| original | 10 | 7 | 70.0% | 1439 | 307.5 | 659414 | 613504 | 14017 | 6668 |
| checklist | 10 | 8 | 80.0% | 1375 | 308.5 | 539523 | 491533 | 13254 | 5952 |
| narrative | 10 | 7 | 70.0% | 1312 | 340.6 | 802275 | 764774 | 13856 | 6355 |
| example-driven | 10 | 7 | 70.0% | 1359 | 341.1 | 861476 | 807194 | 15115 | 7696 |
| hybrid | 10 | 7 | 70.0% | 1322 | 337.6 | 891520 | 836749 | 15419 | 7451 |

`gpt-5.4-mini` 没有让原始 skill 的优势更明显。

