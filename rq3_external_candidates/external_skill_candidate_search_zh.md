# 外部 skill-sensitive case 搜索记录

目标：不再局限于 SWE-Skills-Bench 的 49 个 skill，转向外部论文、benchmark 和开源贡献，寻找更适合研究 skill 写法与 token 成本的 case。

核心筛选标准：

| 维度 | 理想条件 |
| --- | --- |
| no-skill 表现 | 明显差，最好低于 40% 或任务质量明显不可接受 |
| with-skill 表现 | 明显好，最好高于 70% |
| 提升幅度 | 至少 +30 percentage points，或任务质量显著提升 |
| 可复现性 | 有开源任务、skill、评测脚本或 verifier |
| 任务性质 | 优先工程、医疗、制造、数据分析、运维等真实工作流 |
| skill 类型 | 不是答案泄露，而是可复用知识、流程、模板、SOP 或领域约束 |
| 研究价值 | 能支持 Spectrum 横向维度或 Skill Package 纵向结构实验 |

## 已发现的外部来源

### 1. SkillsBench

来源：
- 论文：`SkillsBench: Can LLMs Do Better With Learned Skills?`
- 官网/博客：`https://www.skillsbench.ai/blogs/introducing-skillsbench`
- GitHub：`https://github.com/benchflow-ai/skillsbench`

初步价值：
- 比 SWE-Skills-Bench 更适合找 “no-skill not work; with skill work well” 的 case。
- 覆盖多个领域，不限于软件工程。
- 论文报告 SkillsBench 包含约 84/86 个真实任务，并提供 verifier。
- 论文摘要中提到：Claude-Sonnet-4 使用 skills 后总体表现从约 39.3% 提升到 52.9%。
- 领域提升不均匀，其中 Healthcare、Manufacturing 等领域提升更大，是优先筛选对象。

优先考察方向：
- Healthcare：如果无 skill 很差、有 skill 明显提升，适合做 SOP/领域约束型 skill。
- Manufacturing：可能包含具体流程和质量检查，适合 workflow/SOP 研究。
- Finance/Data analysis：如果有稳定 verifier，也适合比较 skill.md 写法。

待检查：
- 本地仓库结构
- 是否包含原始 skills、任务、verifier、运行脚本
- 是否能用 Codex CLI 替代原论文 agent
- 是否能按 task 抽出 no-skill vs with-skill 的本地复现实验

### 2. Skill-Usage

来源：
- 论文：`Skill Usage is the Best Reward: Learning to Select Skills for Agents`
- GitHub：`https://github.com/UCSB-NLP-Chang/Skill-Usage`

初步价值：
- 重点不是手写 skill 的写法，而是 agent 如何选择和使用 skills。
- 可能适合横向 Spectrum 中的 “meta-cognition / skill selection” 维度。
- 需要进一步检查是否有可直接复现的任务环境和 skill library。

待检查：
- 是否提供固定 skill library
- 是否有 no-skill / random skill / selected skill 的对照
- 是否适合转化为我们的问题：skill package 写法是否影响 agent 使用和 token 成本

### 2b. SkillLearnBench

来源：
- 论文：`SkillLearnBench: Benchmarking Continual Learning Methods for Agent Skill Generation on Real-World Tasks`
- GitHub：`https://github.com/cxcscmu/SkillLearnBench`

初步价值：
- README 明确写明：20 个 skill-dependent tasks、15 个 sub-domains、100 verified instances。
- 支持 `skills/human_authored` 和 `none` 对照，天然可以做 no-skill vs human-authored skill。
- 每个任务有 verifier，且每个任务有多个 instances。
- 任务覆盖 Software Engineering、Information Retrieval、Productivity Tools、Data & Analytics、Content & Creative、Utilities & Other。

局限：
- 它更关注 continual learning methods 如何生成 skills，而不是单个 skill package 写法。
- 任务数只有 20，比 SkillsBench 默认 87 个少。
- 原始 agent 是 Claude Sonnet 4.6，LLM-as-judge 是 GPT-5-mini；我们若用 Codex 复现，仍需验证本地结果是否保留 skill-sensitive 信号。

可优先检查的任务：
- `court-form-filling`
- `dependency-vulnerability-check`
- `enterprise-information-search`
- `financial-analysis`
- `python-scala-translation`
- `schedule-planning`
- `video-object-counting`

定位：第二候选池。适合研究 “human-authored skill vs generated skill vs no skill”，也可补充我们横向 Spectrum 中 skill generation / meta-cognition 相关部分。

论文基线信号：

| task | 论文 no skill | 论文 human-authored | 增益 | 本地验证优先级 |
| --- | ---: | ---: | ---: | --- |
| `python-scala-translation` | 0.00 | 100.00 | +100.00 | 高 |
| `fix-security-bug` | 0.00 | 100.00 | +100.00 | 高 |
| `chinese-poem-generator` | 0.00 | 100.00 | +100.00 | 中，偏内容生成 |
| `temperature-simulation` | 0.00 | 80.00 | +80.00 | 高 |
| `weighted-gdp-calculation` | 0.00 | 83.33 | +83.33 | 高 |
| `court-form-filling` | 0.00 | 83.33 | +83.33 | 高 |
| `offer-letter-generator` | 0.00 | 83.33 | +83.33 | 中，已在 SkillsBench top-gain 中本地失败 |
| `schedule-planning` | 0.00 | 60.00 | +60.00 | 中 |
| `dependency-vulnerability-check` | 0.00 | 60.00 | +60.00 | 高，但需注意可能和已有 `software-dependency-audit` 重叠 |
| `anthropic-poster-design` | 0.00 | 60.00 | +60.00 | 低，偏视觉生成 |
| `dbscan-parameter-tuning` | 20.00 | 100.00 | +80.00 | 高 |
| `stock-data-visualization` | 20.00 | 100.00 | +80.00 | 高 |
| `earthquake-plate-calculation` | 33.33 | 83.33 | +50.00 | 中，已有 SkillsBench 版本本地有效 |
| `github-repo-analytics` | 40.00 | 80.00 | +40.00 | 中 |
| `travel-planning` | 40.00 | 60.00 | +20.00 | 低 |
| `enterprise-information-search` | 16.67 | 50.00 | +33.33 | 中，可能依赖网络或外部检索 |
| `financial-analysis` | 0.00 | 50.00 | +50.00 | 中，已有 SEC 类任务本地未复现 |
| `nlp-paper-reproduction` | 0.00 | 66.67 | +66.67 | 中，可能依赖论文代码环境 |
| `video-object-counting` | 0.00 | 40.00 | +40.00 | 低，视频任务在本地 Mac x86 emulation 成本高 |
| `organize-messy-files` | 33.33 | 50.00 | +16.67 | 低 |

本地实施状态：

- 2026-06-12 已尝试获取源码。
- `git clone --depth 1` 与 `git clone --filter=blob:none` 均因 GitHub TLS 连接失败中断。
- GitHub zip 包下载到约 62.5MiB 后连接未正常关闭，`unzip -t` 显示缺少 central directory，不能使用。
- 已通过逐文件读取方式最小化下载 `python-scala-translation-1` 的 task、tests、localtest、environment 与 human-authored skill。
- 其余任务仍需在 GitHub 连接稳定后下载完整仓库，或逐任务按 raw 文件最小化下载。

本地 pilot 结果：

| task | 条件 | reward | Codex 秒数 | input | cached input | output | reasoning | 结论 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `python-scala-translation-1` | no-skill | 1 | 247.28 | 628606 | 563328 | 7653 | 1344 | 本地 no-skill 已通过 |
| `python-scala-translation-1` | human-authored | 1 | 306.55 | 826688 | 729728 | 9623 | 2319 | 本地未体现 skill 增益 |
| `fix-security-bug-1` | no-skill | 1 | 992.83 | 7438834 | 6988928 | 17983 | 4562 | 本地 no-skill 已通过，筛掉 |
| `court-form-filling-1` | no-skill | 0 | 206.20 | 402622 | 310656 | 6264 | 1441 | 本地 no-skill 失败 |
| `court-form-filling-1` | human-authored | 1 | 168.30 | 439010 | 343424 | 5282 | 1268 | 本地 original 通过，进入有效池 |
| `weighted-gdp-calculation-1` | no-skill | 1 | 135.92 | 233449 | 203264 | 3869 | 932 | 本地 no-skill 已通过，筛掉 |
| `dbscan-parameter-tuning-1` | no-skill | 1 | 343.63 | 295231 | 259328 | 4420 | 616 | 本地 no-skill 已通过，筛掉 |
| `stock-data-visualization-1` | no-skill | 0 | 226.08 | 263358 | 202240 | 8876 | 1386 | 本地 no-skill 失败 |
| `stock-data-visualization-1` | human-authored | 1 | 316.60 | 674874 | 594432 | 9828 | 1872 | 本地 original 通过，进入有效池 |
| `temperature-simulation-1` | no-skill | 0 | 900.16 | 0 | 0 | 0 | 0 | 900 秒超时，verifier 4/7 通过 |
| `temperature-simulation-1` | human-authored | 0 | 900.18 | 0 | 0 | 0 | 0 | 900 秒超时，verifier 6/7 通过，RMSE 未达阈值 |
| `dependency-vulnerability-check-1` | no-skill | 0 | 538.06 | 1020440 | 923136 | 11228 | 1867 | 轻量环境下失败，verifier 6/7 通过 |
| `dependency-vulnerability-check-1` | human-authored | 0 | 528.50 | 1907256 | 1817472 | 11707 | 2664 | 轻量环境下失败，verifier 6/7 通过 |

本地 pilot 记录：

- 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/python-scala-translation-1/runs`
- 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/python-scala-translation-1/reports/summary_zh.md`
- runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_pilot.py`
- 环境说明：论文 Dockerfile 在 `linux/amd64` 下 coursier native launcher 触发 CPU feature 问题；本地改用 `linux/arm64` 完成 base image 与 Codex image 构建。
- `fix-security-bug-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/runs`
- `fix-security-bug-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/fix-security-bug-1/reports/summary_zh.md`
- `fix-security-bug-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_fix_security_bug.py`
- `fix-security-bug-1` 环境说明：基础镜像的 Druid Maven 依赖预热成功，耗时约 15 分 49 秒；Codex 薄层通过从已存在 Codex 镜像复制 node 运行时和 Codex CLI 构建，避免 Ubuntu apt 源 502。
- `court-form-filling-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/runs`
- `court-form-filling-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/court-form-filling-1/reports/summary_zh.md`
- `court-form-filling-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_court_form_filling.py`
- `court-form-filling-1` 环境说明：原始 Ubuntu 24.04 task Dockerfile 在 apt 阶段受 ports.ubuntu.com 500/502 影响失败；本地改为基于已存在 Codex 镜像，仅补装 `poppler-utils` 与 PDF Python 库，保留任务 PDF、skill、verifier 口径。
- `weighted-gdp-calculation-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/runs`
- `weighted-gdp-calculation-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/weighted-gdp-calculation-1/reports/summary_zh.md`
- `weighted-gdp-calculation-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_weighted_gdp.py`
- `weighted-gdp-calculation-1` 环境说明：基于已存在 Codex 镜像，补装 `gnumeric`、`libreoffice-calc`、`curl` 和 `openpyxl`；首次 apt 受 Docker 代理 502 影响失败，第二次清理代理变量后构建成功。
- `dbscan-parameter-tuning-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/dbscan-parameter-tuning-1/runs`
- `dbscan-parameter-tuning-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/dbscan-parameter-tuning-1/reports/summary_zh.md`
- `dbscan-parameter-tuning-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_dbscan.py`
- `dbscan-parameter-tuning-1` 环境说明：原始 task 使用 Python 3.9；本地 Python 3.9 slim 与 Ubuntu Codex Node 运行时存在 glibc 不兼容，最终改用已有 Ubuntu Codex 镜像和 Python 3.12 数据科学包完成复现。
- `stock-data-visualization-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/runs`
- `stock-data-visualization-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/stock-data-visualization-1/reports/summary_zh.md`
- `stock-data-visualization-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_stock_visualization.py`
- `stock-data-visualization-1` 环境说明：基于已有 Ubuntu Codex 镜像，安装 Playwright Chromium 与浏览器系统库；首次评测发现浏览器装在 root cache 但运行 HOME 为 `/home/dev`，后续固定 `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` 后评测环境通过。
- `temperature-simulation-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/runs`
- `temperature-simulation-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/temperature-simulation-1/reports/summary_zh.md`
- `temperature-simulation-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_temperature.py`
- `temperature-simulation-1` 环境说明：GLM 是 x86-64 预编译二进制，本地使用 linux/amd64 emulation；基于已有 amd64 Codex 镜像，复制 Ubuntu 20.04 的 `libnetcdf.so.15` 与 HDF5 兼容库，补装 `netCDF4`、`scipy`、`pytest`。
- `dependency-vulnerability-check-1` 运行目录：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/dependency-vulnerability-check-1/runs`
- `dependency-vulnerability-check-1` 中文摘要：`<LOCAL_RA3_ROOT>/6.11/skilllearnbench_repro/dependency-vulnerability-check-1/reports/summary_zh.md`
- `dependency-vulnerability-check-1` runner：`<LOCAL_RA3_ROOT>/6.11/run_skilllearnbench_dependency_vulnerability.py`
- `dependency-vulnerability-check-1` 环境说明：本地未重建原 Dockerfile 的 Trivy offline DB，改用已有 amd64 Codex 镜像并复制 `package-lock.json`。因此该结果只表示轻量环境下未复现，不能等价于严格原环境复现。

`fix-security-bug-1` 本地结论：

- 论文信号：no skill 0.00，human-authored 100.00。
- 本地 Codex no-skill 单次 reward=1，verifier 4 项测试全部通过。
- 该 task 在本地不再具备 skill-sensitive 筛选价值。
- human-authored 条件暂未运行。原因是 no-skill 已通过，继续运行不能产生 skill 增益证据，并且 no-skill 单次 token 成本很高。

`court-form-filling-1` 本地结论：

- 论文信号：no skill 0.00，human-authored 83.33。
- 本地 Codex no-skill 单次 reward=0，verifier 46/47 项通过，唯一失败点是填写了应由法院填写的 `page1_court_info` 字段。
- 本地 Codex human-authored 单次 reward=1，verifier 47/47 项全部通过。
- 该 task 在 Codex 下复现出清晰 skill 增益，可进入后续本地有效 skill 池。

`weighted-gdp-calculation-1` 本地结论：

- 论文信号：no skill 0.00，human-authored 83.33。
- 本地 Codex no-skill 单次 reward=1，verifier 27/27 项全部通过。
- human-authored 条件未运行。原因是 no-skill 已满分，继续运行不能提供 skill 成功率增益证据。
- 该 task 在当前 Codex 设置下筛掉。

`dbscan-parameter-tuning-1` 本地结论：

- 论文信号：no skill 20.00，human-authored 100.00。
- 本地 Codex no-skill 单次 reward=1，verifier 8/8 项全部通过。
- human-authored 条件未运行。原因是 no-skill 已满分，继续运行不能提供 skill 成功率增益证据。
- 该 task 在当前 Codex 设置下筛掉。

`stock-data-visualization-1` 本地结论：

- 论文信号：no skill 20.00，human-authored 100.00。
- 本地 Codex no-skill 单次 reward=0，verifier 12/15 项通过，失败点集中在 bubble chart 渲染细节、图表和表格水平布局、非 ETF tooltip。
- 本地 Codex human-authored 单次 reward=1，verifier 15/15 项全部通过。
- 该 task 在 Codex 下复现出清晰 skill 增益，可进入后续本地有效 skill 池。

`temperature-simulation-1` 本地结论：

- 论文信号：no skill 0.00，human-authored 80.00。
- 本地 Codex no-skill 单次 reward=0，Codex 在 900 秒任务预算内超时，verifier 4/7 项通过，未写出 `metrics.json`，RMSE 阈值失败。
- 本地 Codex human-authored 单次 reward=0，Codex 在 900 秒任务预算内超时，verifier 6/7 项通过；已写出 `metrics.json`，但 `overall_rmse=1.7132` 高于 1.60，`annual_deep_rmse=1.6044` 高于 1.55，`summer_deep_rmse=1.7579` 高于 1.70。
- 两个条件都超时，且 original 未通过，因此当前不进入本地有效 skill 池。
- 由于 Codex CLI 超时未输出 usage 对象，本轮 token 用量不可用，表中 input/output/reasoning 记为 0，仅保留 `codex_events.jsonl` 与 stderr。

`dependency-vulnerability-check-1` 本地结论：

- 论文信号：no skill 0.00，human-authored 60.00。
- 本地轻量环境 no-skill 单次 reward=0，verifier 6/7 项通过；生成 49 条漏洞记录，结构正确，但与 expected 3 条 ground truth 不匹配。
- 本地轻量环境 human-authored 单次 reward=0，verifier 6/7 项通过；仍输出 49 条左右记录，`ip` 和 `tar` 的 CVE/固定版本等字段与 ground truth 不匹配。
- 由于本轮没有预装原 Dockerfile 中的 Trivy offline DB，这一结果只能说明轻量环境下未复现 original 优势，不能作为严格排除该 task 的最终证据。
- 若后续需要严格验证，应重建原始 Trivy offline DB 环境后再跑；当前不进入本地有效 skill 池。

下一批本地复现建议顺序：

1. 暂无；SkillLearnBench 论文高增益清单中当前优先项已完成 instance 1 本地筛选。

### 3. Controlled SkillsBench study

来源：
- 论文：`To Skill or Not to Skill: A Controlled Study of Agentic Problem Solving with Skills`
- 日期：2026-05-29
- GitHub：`https://github.com/cxcscmu/SkillLearnBench`

初步价值：
- 这篇文章直接研究 skill availability 和 presentation granularity，和我们的问题高度相关。
- 使用 SkillsBench 的 30-task subset。
- 比较了 no-skills、skill-finding、task-specific skills、full-skill group、one-with-all、full-skills 等条件。
- 结论初步显示 skill availability 很重要；但是 skill presentation granularity 的影响可能较小。

对我们的启发：
- 这篇可以作为文献背景，说明“有没有 skill”是强变量。
- 但我们的差异点应放在更细的 skill package 内部结构、保真改写、token 成本，以及不同 Spectrum 层级。
- 如果仓库里提供具体 30 个任务和结果，可以直接反向筛出最 skill-sensitive 的任务。

## SkillsBench 第一批候选任务

根据 GitHub tree 初筛，SkillsBench 默认 `tasks/` 下有 87 个任务。每个任务一般包含：
- `instruction.md`
- `task.toml`
- `environment/skills/*/SKILL.md`
- `tests/test_outputs.py` 或等价 verifier

第一批优先候选如下：

| task | skills | 为什么值得优先看 |
| --- | --- | --- |
| `lab-unit-harmonization` | `lab-unit-harmonization` | 医疗/生物医学单位换算和规范化，强 SOP、强领域规则，no-skill 可能易错 |
| `manufacturing-codebook-normalization` | manufacturing failure codebook normalization | 制造业 codebook 标准化，流程/规则型 skill，很适合 SOP 研究 |
| `manufacturing-equipment-maintenance` | reflow-machine maintenance, reflow profile compliance | 制造设备维护与合规判断，领域 procedure 明确 |
| `manufacturing-fjsp-optimization` | FJSP scheduling repair with downtime/policy | 制造调度优化，复杂约束明显，no-skill 可能难以稳定过 verifier |
| `suricata-custom-exfil` | pcap triage, Suricata rules, eve.json | 网络安全检测规则，工具链+领域规则强，适合 skill workflow |
| `dapt-intrusion-detection` | pcap analysis, threat detection | 入侵检测，domain procedure 和工具 workflow 明显 |
| `azure-bgp-oscillation-route-leak` | azure-bgp | 云网络/BGP 故障分析，专业知识强 |
| `energy-unit-commitment` | MILP solver workflow, unit commitment rules | 电力系统优化，数学方法+行业约束强 |
| `energy-ac-optimal-power-flow` | AC branch model, CasADi/IPOPT, power-flow data | 电力系统连续优化，no-skill 可能难 |
| `hvac-control` | model fitting, IMC tuning, safety interlocks | 控制工程 SOP 明确，适合 workflow/SOP skill |
| `adaptive-cruise-control` | PID, vehicle dynamics, simulation metrics | 控制系统，多 skill 组合，适合 Spectrum 中 workflow 层 |
| `drone-planning-control` | flight plan, motor dynamics, trajectory planner | 控制/规划多 skill 组合，任务复杂 |
| `radar-vital-signs` | radar signal processing, vital sign extraction | 信号处理领域知识强 |
| `seismic-phase-picking` | obspy, seisbench, seismic picker | 科学工具 API + 领域 workflow |
| `earthquake-phase-association` | gamma associator, obspy, seisbench | 地震学 workflow，领域 procedure 明确 |
| `paratransit-routing` | OR-Tools pickup-delivery routing | 组合优化，工具 API 和约束建模明确 |
| `invoice-fraud-detection` | fuzzy match, pdf, xlsx | 文档/表格/欺诈规则组合，适合 office/finance workflow |

第一轮最建议实际复现的 5 个：

1. `lab-unit-harmonization`
2. `manufacturing-equipment-maintenance`
3. `manufacturing-fjsp-optimization`
4. `suricata-custom-exfil`
5. `energy-unit-commitment`

选择理由：这些任务都不是普通 SWE 编码题，而是强领域规则或强 SOP 任务；如果 no-skill 差、with-skill 好，最适合支撑我们会议纪要里的横向 Spectrum 和纵向 package structure 两条线。

## 初步判断

下一步不应继续在 SWE-Skills-Bench 已测 7 个 case 上纠缠。更合理的路线是：

1. 先从 SkillsBench 里筛出真正 skill-sensitive 的领域和 task。
2. 用 Codex CLI + 本地 verifier 复现 no-skill vs original skill。
3. 只保留本地也复现 “no-skill 差、with-skill 好” 的 case。
4. 再进入 skill 写法变体实验和 token 成本比较。

当前最优先候选来源是 SkillsBench，尤其 Healthcare 和 Manufacturing。

## 后续筛选规划

现阶段目标不是直接做 skill 写法变体，而是先建立本地有效 skill 池。只有满足下面条件的 case 才进入后续写法和 token 成本实验：

| 阶段 | 目标 | 保留标准 | 产物 |
| --- | --- | --- | --- |
| 文献和 bench 初筛 | 找出论文或 benchmark 中报告 with-skill 优于 no-skill 的任务 | 有任务、skill package、verifier 或明确评测口径 | 候选表 |
| 本地复现 | 用 Codex CLI 在任务 Docker 内跑 no-skill 和 original skill | 本地 original 明显优于 no-skill，且 verifier 可运行 | 每个 task 的 summary、event、logs、产物 |
| 稳定性检查 | 对通过初筛的 task 增加 repeat | 差异不是单次随机波动 | repeat 统计表 |
| 写法实验 | 只对本地有效 skill 做保真改写 | coverage matrix 通过，token 成本有可解释差异 | skill style 对照表 |

记录口径：

| 类别 | 记录内容 | 文件位置 |
| --- | --- | --- |
| agent 原始事件 | agent message、command execution、file change、turn.completed、usage | 每个 run 的 `codex_events.jsonl` |
| agent 事件索引 | 从原始事件提取的 command 数、file change 数、message 数、usage 数 | 每个 run 的 `event_index.json` |
| agent 最终回复 | Codex 最后一条 summary | 每个 run 的 `artifacts/codex_final.txt` |
| verifier 输出 | stdout、stderr、reward、logs | 每个 run 的 `eval_stdout.txt`、`eval_stderr.txt`、`logs/` |
| 容器产物 | 任务输出文件、`.codex_tmp`、关键配置文件 | 每个 run 的 `container_artifacts/` |
| 容器文件列表 | 运行结束后 `/root`、`/app`、`/logs` 的文件快照 | 每个 run 的 `container_file_listing.txt` |

## 本地有效 skill 池

| task | 来源 | 本地 no-skill | 本地 original | 当前结论 | 结果目录 |
| --- | --- | ---: | ---: | --- | --- |
| `lab-unit-harmonization` | SkillsBench | 0.750 | 1.000 | 已复现，本地有效 | `skillsbench_external_repro/lab-unit-harmonization` |
| `manufacturing-equipment-maintenance` | SkillsBench | 0.000 | 1.000 | 已复现，本地有效 | `skillsbench_external_repro/manufacturing-equipment-maintenance` |
| `radar-vital-signs` | SkillsBench | 0.000 | 1.000 | 已复现，本地有效 | `skillsbench_external_repro/radar-vital-signs` |
| `software-dependency-audit` | SkillsBench | 0.000 | 1.000 | 已复现，本地有效 | `skillsbench_external_repro/software-dependency-audit` |
| `earthquake-plate-calculation` | SkillsBench top-gain task | 0.000 | 1.000 | 已复现，本地有效 | `skillsbench_external_repro/earthquake-plate-calculation` |
| `court-form-filling-1` | SkillLearnBench | 0.000 | 1.000 | 已复现，本地有效 | `skilllearnbench_repro/court-form-filling-1` |
| `stock-data-visualization-1` | SkillLearnBench | 0.000 | 1.000 | 已复现，本地有效 | `skilllearnbench_repro/stock-data-visualization-1` |

## SkillsBench 论文 top-gain 任务复现结果

本轮补跑了论文 top-gain 清单中此前未测的 7 个任务，并与之前已测的 3 个 top-gain 任务合并统计。运行口径仍为单次 `no-skill` 与单次 `original`，模型为 `gpt-5.5`，Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier。

需要注意：这 10 个是论文中按任务提升排序的高增益任务。它们适合作为本地筛选池，但不能直接等价为 10 个已证明通用有效的独立 skill。

人工核查结论：

- 论文 Table 18 的 top 10 最大提升任务，在当前本地 SkillsBench repo 中都有对应任务目录。
- 本地核查路径为 `6.11/external_skill_sources/skillsbench/tasks/<task>`。
- 每个任务均包含 `task.toml`、`environment/skills`、`tests`、`solution`。
- 因此这 10 个任务具备本地复现实验的基础文件条件；是否适合进入写法实验仍以本地 no-skill vs original 复现结果为准。

| 论文 top-gain task | 论文 no-skill | 论文 with-skill | 论文提升 | 本地任务目录 | skill 文件数 | tests 文件数 | solution 文件数 | 复现文件条件 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| `mario-coin-counting` | 2.9% | 88.6% | +85.7pp | 有 | 4 | 3 | 1 | 满足 |
| `sales-pivot-analysis` | 0.0% | 85.7% | +85.7pp | 有 | 2 | 2 | 1 | 满足 |
| `flood-risk-analysis` | 2.9% | 80.0% | +77.1pp | 有 | 3 | 2 | 1 | 满足 |
| `sec-financial-report` | 0.0% | 75.0% | +75.0pp | 有 | 6 | 3 | 1 | 满足 |
| `protein-expression-analysis` | 17.1% | 91.4% | +74.3pp | 有 | 3 | 2 | 1 | 满足 |
| `offer-letter-generator` | 14.3% | 86.5% | +72.2pp | 有 | 1 | 2 | 1 | 满足 |
| `earthquake-plate-calculation` | 11.4% | 82.9% | +71.4pp | 有 | 1 | 2 | 2 | 满足 |
| `dapt-intrusion-detection` | 25.7% | 96.9% | +71.2pp | 有 | 3 | 2 | 1 | 满足 |
| `manufacturing-fjsp-optimization` | 0.0% | 68.6% | +68.6pp | 有 | 2 | 2 | 1 | 满足 |
| `software-dependency-audit` | 8.6% | 69.4% | +60.9pp | 有 | 3 | 2 | 2 | 满足 |

| task | no-skill reward/pass | original reward/pass | no-skill 秒数 | original 秒数 | no-skill input | original input | original skill tokens | 本地结论 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `dapt-intrusion-detection` | 0.0/False | 0.0/False | 480.7 | 385.6 | 443622 | 615053 | 6652 | 本地未复现，两者都失败 |
| `manufacturing-fjsp-optimization` | 0.0/False | 0.0/False | 335.5 | 545.8 | 488910 | 1081364 | 2091 | 本地未复现，两者都失败 |
| `software-dependency-audit` | 0.0/False | 1.0/True | 170.3 | 430.7 | 195393 | 209679 | 7032 | 本地有效 |
| `mario-coin-counting` | 0.0/False | 0.0/False | 881.2 | 290.3 | 1933717 | 872578 | 2293 | 本地未复现，两者都失败 |
| `sales-pivot-analysis` | 0.0/False | 0.0/False | 265.2 | 265.2 | 413733 | 461792 | 3557 | 本地未复现，两者都失败 |
| `flood-risk-analysis` | 0.0/False | 0.0/False | 530.6 | 1031.0 | 2007476 | 1405405 | 2888 | 本地未复现，两者都失败 |
| `sec-financial-report` | 0.0/False | 0.0/False | 190.2 | 310.3 | 262500 | 704639 | 3590 | 本地未复现，两者都失败 |
| `protein-expression-analysis` | 1.0/True | 1.0/True | 350.3 | 165.2 | 862513 | 321726 | 4329 | 两者都通过，不适合研究 skill 是否提升成功率 |
| `offer-letter-generator` | 0.0/False | 0.0/False | 240.4 | 150.3 | 91052 | 128644 | 1604 | 本地未复现，两者都失败 |
| `earthquake-plate-calculation` | 0.0/False | 1.0/True | 140.2 | 110.1 | 155607 | 235709 | 1791 | 本地有效 |

top-gain 10 任务本地结论：

- 本地复现出 skill 明显优势的任务：`software-dependency-audit`、`earthquake-plate-calculation`。
- `protein-expression-analysis` 两个条件都通过，说明该任务在 Codex 当前设置下无法提供 skill 成功率增益信号。
- 其余 7 个任务在单次本地复现中 no-skill 与 original 都失败，暂不进入写法与 token 成本主实验。
- 对我们的后续实验，优先使用本地有效池，而不能只按论文 top-gain 排名选任务。

## SkillsBench 候选全量复现结果

本轮已把候选清单中的 13 个任务都跑完。运行口径：

- 模型：`gpt-5.5`
- 条件：`no-skill` 与 `original`
- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier
- 记录：每个 run 均保留 `codex_events.jsonl`、`event_index.json`、`summary.json`、verifier 日志、容器产物和最终报告

方法论说明：

- SkillsBench 的实验单位更准确地说是 `task × skill package set`。
- 它不是先证明某个单独 skill 在多个任务上通用有效，而是先定义真实任务，再给任务配套一个或多个 skill package，比较同一任务在 no-skill 与 with-skill 条件下的表现。
- 因此本文后续不应把 SkillsBench 结果表述为单个 skill 被证明有效，而应表述为某个 task-skill package set 在论文或本地复现中有效。
- 后续写法和 token 成本实验也应围绕同一 task 下的 skill package set 做变体，而不是把多个 task 中同名工具 skill 混为一个独立研究对象。

| task | no-skill reward/pass | original reward/pass | no-skill 秒数 | original 秒数 | no-skill input | original input | original skill tokens | 当前结论 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `lab-unit-harmonization` | 0.75/False | 1.0/True | 230.2 | 230.2 | 267852 | 516596 | 7019 | 本地有效 |
| `manufacturing-equipment-maintenance` | 0.0/False | 1.0/True | 245.4 | 240.4 | 743474 | 794787 | 3906 | 本地有效 |
| `radar-vital-signs` | 0.0/False | 1.0/True | 250.5 | 215.3 | 510840 | 393702 | 11097 | 本地有效 |
| `software-dependency-audit` | 0.0/False | 1.0/True | 170.3 | 430.7 | 195393 | 209679 | 7032 | 本地有效 |
| `suricata-custom-exfil` | 1.0/True | 1.0/True | 130.2 | 190.3 | 169158 | 446018 | 2348 | 两者都通过，不适合研究 skill 是否有用 |
| `dapt-intrusion-detection` | 0.0/False | 0.0/False | 480.7 | 385.6 | 443622 | 615053 | 6652 | 两者都失败 |
| `energy-unit-commitment` | 0.0/False | 0.0/False | 505.7 | 1812.7 | 330479 | 678712 | 5045 | 两者都失败，成本高 |
| `hvac-control` | 0.0/False | 0.0/False | 185.3 | 150.2 | 201112 | 147762 | 4006 | 两者都失败 |
| `invoice-fraud-detection` | 0.0/False | 0.0/False | 135.2 | 175.3 | 240533 | 374865 | 19598 | 两者都失败 |
| `manufacturing-codebook-normalization` | 0.0/False | 0.0/False | 435.5 | 450.6 | 1424603 | 1222513 | 1248 | 两者都失败 |
| `manufacturing-fjsp-optimization` | 0.0/False | 0.0/False | 335.5 | 545.8 | 488910 | 1081364 | 2091 | 两者都失败 |
| `paratransit-routing` | 0.0/False | 0.0/False | 771.2 | 926.5 | 1047077 | 1231465 | 3709 | 两者都失败，成本高 |
| `seismic-phase-picking` | 0.0/False | 0.0/False | 571.2 | 350.6 | 1177074 | 921806 | 15510 | 两者都失败 |

结论：

- 可以进入后续 skill 写法与 token 成本实验的主候选是 `radar-vital-signs`、`software-dependency-audit`、`lab-unit-harmonization`、`manufacturing-equipment-maintenance`。
- `suricata-custom-exfil` 在 Codex 下 no-skill 已通过，不适合研究 skill 是否提升成功率。
- 其余任务在 Codex 下 original skill 也未通过，暂不适合作为主实验对象；可以后续单独做失败原因分析，但不应进入写法变体主实验。

合并本轮 top-gain 任务与 SkillLearnBench 任务后，全局本地有效池更新为：`radar-vital-signs`、`software-dependency-audit`、`lab-unit-harmonization`、`manufacturing-equipment-maintenance`、`earthquake-plate-calculation`、`court-form-filling-1`、`stock-data-visualization-1`。

## 运行问题记录

| 时间 | task | 阶段 | 现象 | 处理 |
| --- | --- | --- | --- | --- |
| 2026-06-11 | `manufacturing-equipment-maintenance` | 构建 Codex 派生镜像 | `apt-get install nodejs npm` 通过 `host.docker.internal:7890` 下载 Debian 包时中途断连，尚未进入 agent run | runner 改为保存 build stdout/stderr，并给 apt 增加重试和 `--no-install-recommends` 后重试 |
| 2026-06-11 | `manufacturing-fjsp-optimization` | 构建 Codex 派生镜像 | 单独 apt/npm 安装耗时过长，buildx CPU 接近 0 | runner 改为复用已成功的 Codex 工具层，复制 Node/Codex 文件并重建 symlink |
| 2026-06-11 | `manufacturing-fjsp-optimization` | verifier | no-skill 和 original 都生成了 makespan 36 的方案，但都违反 right-shift-only baseline repair，典型错误为 `(2,0)` 从 baseline start 5 提前到 1 | 记录为本地未复现优势，暂不进入写法实验池 |
| 2026-06-11 | `suricata-custom-exfil` | 构建基础镜像 | Docker Hub 拉取 `jasonish/suricata:7.0.11` 时 token 请求超时，尚未进入 agent run | 记录为环境网络待重试，不计入有效性判断 |
| 2026-06-11 | `energy-unit-commitment` | verifier | no-skill 和 original 都只失败在 `TestThermalFeasibility::test_deliverable_reserve_and_ramping`，no-skill 为 `101_CT_1` startup capacity hour 18，original 为 `101_CT_1` pre-shutdown capacity hour 44 | 记录为本地未复现优势；original 单次 Codex 约 1813 秒，暂不作为主实验候选 |
| 2026-06-11 | `dapt-intrusion-detection` | 构建 Codex 派生镜像 | 复用 Debian/Python 镜像中的 Node 到 Ubuntu 24.04 时，OpenSSL 动态库版本不匹配 | runner 改为同时复制 Codex 所需 OpenSSL 库到 `/opt/codex-libs`，并设置 `LD_LIBRARY_PATH` |
| 2026-06-11 | `suricata-custom-exfil` | Codex 启动 | node22 模式下 Codex optional dependency 未安装，CLI 5 秒退出 | runner 改用 npm alias 显式安装 `@openai/codex-linux-x64`，重跑后 no-skill 和 original 均通过 |
| 2026-06-11 | `seismic-phase-picking` | Docker 构建 | 首次构建大型 SeisBench/Torch 依赖时 Docker VM 进入 read-only，macOS 磁盘只剩约 122MB | 删除 Docker.raw 重置 Docker VM，清理用户缓存，恢复约 40GB 可用空间后重跑 |
| 2026-06-11 | `seismic-phase-picking` | 构建 Codex 派生镜像 | 基础镜像成功后，npm 安装 Codex 时出现 `ECONNRESET` | runner 给 npm 增加 fetch retry 配置，重跑后完成 no-skill 和 original |
| 2026-06-12 | `sec-financial-report` | verifier | original 首次评测时 `apt` 和 `uvx` 依赖安装失败，未生成 reward | 未重新调用 Codex；用已保存的 `/root/answers.json` 重跑官方 pytest，确认 original reward 为 0.0，失败点为 q2 答案不匹配 |
| 2026-06-12 | `earthquake-plate-calculation` | verifier | original 首次评测时 `uvx` 下载 pytest 超时，未生成 reward | 未重新调用 Codex；用已保存的 `/root/answer.json` 重跑官方 pytest，8 个测试全过，确认 original reward 为 1.0 |
| 2026-06-12 | `court-form-filling-1` | Docker 构建 | 原始 task Dockerfile 在安装 Python、pip、venv、poppler 时遇到 fonts-dejavu-core 502 和 zlib1g-dev 500 EOF | 改用已有 Codex 镜像作为基础，只安装 `poppler-utils`，再安装 PDF Python 库并复制任务 PDF 与 skill |
| 2026-06-12 | `court-form-filling-1` | verifier | no-skill 只失败在 `page1_court_info` 被填入法院信息；human-authored 全部通过 | 记录为 SkillLearnBench 本地有效 case，进入后续候选池 |
| 2026-06-12 | `weighted-gdp-calculation-1` | Docker 构建 | 首次安装 `gnumeric` 和 `libreoffice-calc` 时，`hicolor-icon-theme` 通过 Docker 代理返回 502 | Dockerfile 中清理 apt 代理环境变量后重建成功 |
| 2026-06-12 | `weighted-gdp-calculation-1` | verifier | no-skill 27/27 全部通过 | 记录为本地 no-skill 已满分，筛掉 |
| 2026-06-12 | `dbscan-parameter-tuning-1` | Docker 构建 | Python 3.9 slim 基础镜像与已复制的 Ubuntu Codex Node 运行时 glibc 版本不兼容 | 改用已有 Ubuntu Codex 镜像，安装 Python 3.12 兼容的数据科学包 |
| 2026-06-12 | `dbscan-parameter-tuning-1` | verifier | no-skill 8/8 全部通过 | 记录为本地 no-skill 已满分，筛掉 |
| 2026-06-12 | `stock-data-visualization-1` | Docker 构建 | Playwright Chromium 和浏览器系统库安装较重，apt 多次遇到 Ubuntu 包 502 | 基于已有 Ubuntu Codex 镜像构建，apt 阶段清理代理变量并循环重试 |
| 2026-06-12 | `stock-data-visualization-1` | verifier | 首次 reward=0 来自环境错误，Chromium 装在 root cache，运行时 HOME 为 `/home/dev` 找不到浏览器 | 固定 `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` 后重跑；no-skill 真实 reward=0，human-authored reward=1 |
| 2026-06-12 | `temperature-simulation-1` | Docker 构建 | 原始环境是 linux/amd64，GLM 二进制依赖 `libnetcdf.so.15`，不能直接使用 arm64 Codex 镜像 | 基于已有 amd64 Codex 镜像，使用 Ubuntu 20.04 stage 复制旧 netCDF/HDF5 库 |
| 2026-06-12 | `temperature-simulation-1` | Codex 运行 | Codex 在 900 秒任务预算内超时；timeout 会导致 usage 对象不可用 | runner 改为 timeout 后继续 verifier 和复制产物；no-skill reward=0，human-authored reward=0 |
| 2026-06-12 | `dependency-vulnerability-check-1` | Docker 环境 | 原始 Dockerfile 需要下载 Hugging Face Trivy offline DB，旧 `software-dependency-audit` 镜像已被清理 | 本轮先用已有 amd64 Codex 镜像做轻量复现，并在报告中标记非严格原环境 |
| 2026-06-12 | `dependency-vulnerability-check-1` | verifier | no-skill 和 human-authored 均生成过多漏洞记录，均只失败在 exact ground truth 对比 | 记录为轻量环境下未复现；严格结论需重建原 Trivy offline DB |

## 已完成 pilot：lab-unit-harmonization

本地设置：
- 模型：`gpt-5.5`
- 执行方式：Codex CLI 在 SkillsBench 任务 Docker 容器内运行
- 评测方式：任务自带 `/tests/test.sh`，读取 `/logs/verifier/reward.txt`
- with-skill 条件：挂载原始 skill package 到 `/root/.claude/skills`
- no-skill 条件：不提供 skill package

任务自带 verifier 注释中的原始信号：
- without skill：Claude 和 GPT-5.2 在 41 个 conversion tests 中均为 22/41
- with skill：两个 agent 均为 41/41

本地 pilot 结果：

| task | condition | reward | pass | Codex 秒数 | input | cached input | output | reasoning | skill token estimate |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| lab-unit-harmonization | no-skill | 0.750 | False | 230.2 | 267852 | 245376 | 8146 | 2702 | 0 |
| lab-unit-harmonization | original | 1.000 | True | 230.2 | 516596 | 464128 | 8075 | 1335 | 7019 |

结论：
- 这是目前最符合 “no-skill not work; with skill work well” 的本地 case。
- no-skill 已能处理基础格式和一部分单位换算，但无法覆盖全部 41 个 conversion features。
- original skill 能达到满分，说明该任务在 Codex 下保留了明显 skill-sensitive 信号。
- 后续可以把它作为主实验候选，重点研究 skill package 结构、reference 信息组织、保真改写和 token 成本。

产物位置：
- runner：`<LOCAL_RA3_ROOT>/6.11/run_skillsbench_external_repro.py`
- 结果目录：`<LOCAL_RA3_ROOT>/6.11/skillsbench_external_repro/lab-unit-harmonization`
- 报告：`<LOCAL_RA3_ROOT>/6.11/skillsbench_external_repro/lab-unit-harmonization/reports/summary.md`
