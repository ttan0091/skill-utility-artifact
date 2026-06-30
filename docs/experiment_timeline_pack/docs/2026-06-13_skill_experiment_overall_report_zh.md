# 6.13 Skill 实验报告

汇总目前已做的 skill 复现实验和 overlay 实验，用于回答两个问题：

- 哪些来自论文或 bench 的 skill case 在本地 Codex 设置下仍然有效。
- 在本地有效 case 上叠加 Karpathy 固定提示词后，正确率和成本是否改善。

本地主要运行口径：

- Agent：Codex CLI
- 模型：主要为 `gpt-5.5`
- 执行：尽量在任务 Docker 或 benchmark image 内运行
- 评测：优先使用原 benchmark verifier

## 本地有效池

测试了[SWE-Skills-Bench](https://arxiv.org/pdf/2603.15401v1)，[SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench)，[SkillLearnBench](https://github.com/cxcscmu/SkillLearnBench)三篇文章里的 skills，本地能复现有效的一共 9 个，其中7 个 skill 只有单任务，两个有 10 个任务。

| case | 来源 | 本地 no-skill | 本地 original | 本地结论 |
| --- | --- | ---: | ---: | --- |
| `istio-traffic-management` | [SWE-Skills-Bench](https://arxiv.org/pdf/2603.15401v1) | 7/10 | 8/10 | 有效，提升较小 |
| `prompt-engineering-patterns` | [SWE-Skills-Bench](https://arxiv.org/pdf/2603.15401v1) | 4/10 | 6/10 | 有效，提升较小 |
| `lab-unit-harmonization` | [SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench) | 0.750 | 1.000 | single task有效 |
| `manufacturing-equipment-maintenance` | [SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench) | 0.000 | 1.000 | single task有效 |
| `radar-vital-signs` | [SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench) | 0.000 | 1.000 | single task有效 |
| `software-dependency-audit` | [SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench) | 0.000 | 1.000 | single task有效 |
| `earthquake-plate-calculation` | [SkillsBench](https://www.skillsbench.ai/blogs/introducing-skillsbench) | 0.000 | 1.000 | single task有效 |
| `court-form-filling-1` | [SkillLearnBench](https://github.com/cxcscmu/SkillLearnBench) | 0.000 | 1.000 | single task有效 |
| `stock-data-visualization-1` | [SkillLearnBench](https://github.com/cxcscmu/SkillLearnBench) | 0.000 | 1.000 | single task有效 |

## Karpathy 固定提示词 overlay

### SWE 本地有效 case

固定提示词来源：[andrej-karpathy-skills CLAUDE.md](https://github.com/multica-ai/andrej-karpathy-skills/blob/main/README.md)。本地实验补充了 `no-skill-karpathy`，并保留原有 `original-karpathy` 条件。

**正确率表**

| skill | no-skill | no-skill+Karpathy | original | original+Karpathy |
| --- | ---: | ---: | ---: | ---: |
| `istio-traffic-management` | 7/10 | 7/10 | 8/10 | 7/10 |
| `prompt-engineering-patterns` | 4/10 | 5/10 | 6/10 | 5/10 |

**详表**

| skill                       | condition         | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate | avg_input | avg_cached_input | avg_output | avg_reasoning |
| --------------------------- | ----------------- | ---: | ---: | --------: | ------------: | -------------------: | --------: | ---------------: | ---------: | ------------: |
| istio-traffic-management    | no-skill          |   10 |    7 |     0.700 |         282.3 |                    1 |  363953.7 |         296422.4 |     7643.1 |        1013.4 |
| istio-traffic-management    | no-skill-karpathy |   10 |    7 |     0.700 |         268.4 |                  541 |  373997.9 |         318553.6 |     7510.8 |        1122.2 |
| istio-traffic-management    | original          |   10 |    8 |     0.800 |         236.3 |                 1439 |  318960.5 |         257100.8 |     7480.6 |        1079.0 |
| istio-traffic-management    | original-karpathy |   10 |    7 |     0.700 |         282.3 |                 1986 |  422218.8 |         364659.2 |     7940.5 |        1116.9 |
| prompt-engineering-patterns | no-skill          |   10 |    4 |     0.400 |         496.5 |                    1 |  793373.2 |         725388.8 |    11641.9 |        1950.4 |
| prompt-engineering-patterns | no-skill-karpathy |   10 |    5 |     0.500 |         355.6 |                  541 |  639080.0 |         564121.6 |    10694.3 |        2130.4 |
| prompt-engineering-patterns | original          |   10 |    6 |     0.600 |         517.3 |                 1394 | 1027811.3 |         949875.2 |    11514.0 |        1921.2 |
| prompt-engineering-patterns | original-karpathy |   10 |    5 |     0.500 |         294.9 |                 1941 |  636510.8 |         578905.6 |    10548.0 |        1570.3 |

结论：

- `no-skill-karpathy` 对 `istio-traffic-management` 没有提升，仍为 7/10。
- `no-skill-karpathy` 对 `prompt-engineering-patterns` 从 4/10 到 5/10，但仍低于 `original` 的 6/10。
- 总体没有显示 Karpathy 固定提示词优于原始 skill。
- 叠加提示词增加 skill token，缺少 token 成本优势。

### 自建 5.18 SE tasks 补充实验

5.18 日自建实验不是论文 bench，它用于观察 skill 写法和 prompt overlay 对 6 类工程任务的影响。每类任务有 30 个 case。补充Karpathy提示词后：

| condition | correct | total | avg score |
| --- | ---: | ---: | ---: |
| S0 no skill | 28 | 180 | 15.6% |
| S0 + Karpathy | 62 | 180 | 34.4% |
| S6 hybrid | 175 | 180 | 97.2% |
| S7 hybrid + Karpathy | 177 | 180 | 98.3% |

token 消耗：

| condition          | 平均正确率 | 平均 skill tokens | 平均 input | 平均 output | 平均 reasoning | 平均命令数 | 平均秒数 |
| ------------------ | ---------: | ----------------: | ---------: | ----------: | -------------: | ---------: | -------: |
| S0                 |      15.6% |                15 |     298.4K |        6618 |            756 |       11.0 |    217.6 |
| S0+Karpathy        |      34.4% |               547 |     472.4K |        8544 |           1159 |       13.5 |    316.1 |
| S6_hybrid          |      97.2% |              1255 |     275.8K |        8345 |           1036 |        9.7 |    226.0 |
| S7_karpathy_hybrid |      98.3% |              1796 |     362.9K |        6559 |           1153 |       10.2 |    163.5 |

结论：

- S0+Karpathy 比 S0 多对 34 个 case，平均正确率从 15.6% 到 34.4%，但仍远低于 S6。
- S0+Karpathy 的平均 input 和运行时间都高于 S0。
- S7 比 S6 多对 2 个 case，正确率提升很小。
- S7 时间缩短，token 消耗增多。

#  本地有效池复现记录

## SWE-Skills-Bench 复现（上周已经讨论过）

来源：[SWE-Skills-Bench: Do Agent Skills Actually Help in Real-World Software Engineering?](https://arxiv.org/pdf/2603.15401v1)

本地复现了论文中 7 个带 skill 优于 no-skill 的 case。每个 case 在当前 checkout 下有 10 个 task。

| skill | 论文带 skill | 论文 no-skill | 本地 original | 本地 no-skill | 本地结论 |
| --- | ---: | ---: | ---: | ---: | --- |
| `risk-metrics-calculation` | 100.0% | 70.0% | 10/10 | 10/10 | 无效，no-skill 已满分 |
| `gitlab-ci-patterns` | 78.6% | 64.3% | 6/10 | 7/10 | 无效，original 更差 |
| `prompt-engineering-patterns` | 100.0% | 90.0% | 6/10 | 4/10 | 有效 |
| `similarity-search-patterns` | 100.0% | 90.0% | 6/10 | 6/10 | 无效，打平 |
| `distributed-tracing` | 100.0% | 92.3% | 5/10 | 5/10 | 无效，打平 |
| `tdd-workflow` | 28.6% | 21.4% | 2/10 | 3/10 | 无效，original 更差 |
| `istio-traffic-management` | 100.0% | 92.9% | 8/10 | 7/10 | 有效 |

结论：

- 7 个论文正向 case 中，本地 Codex 只复现出 2 个有效 case。
- `risk-metrics-calculation` 虽然论文提升很大，但本地 no-skill 已满分。

## SkillsBench 复现

来源：[SkillsBench: Can LLMs Do Better With Learned Skills?](https://www.skillsbench.ai/blogs/introducing-skillsbench)

SkillsBench 的实验单位更准确是 task 与 skill package set。它不能直接表述成某个单独 skill 在多个任务上被证明通用有效。

### 本地有效项

| task | no-skill | original | original skill tokens | 本地结论 |
| --- | ---: | ---: | ---: | --- |
| `lab-unit-harmonization` | 0.750 | 1.000 | 7019 | 有效 |
| `manufacturing-equipment-maintenance` | 0.000 | 1.000 | 3906 | 有效 |
| `radar-vital-signs` | 0.000 | 1.000 | 11097 | 有效 |
| `software-dependency-audit` | 0.000 | 1.000 | 7032 | 有效 |
| `earthquake-plate-calculation` | 0.000 | 1.000 | 1791 | 有效 |

### 本地筛掉项

| task | no-skill | original | 本地结论 |
| --- | ---: | ---: | --- |
| `suricata-custom-exfil` | 1.000 | 1.000 | 两者都通过，无法研究 skill 是否提升成功率 |
| `protein-expression-analysis` | 1.000 | 1.000 | 两者都通过，无法研究 skill 是否提升成功率 |
| `dapt-intrusion-detection` | 0.000 | 0.000 | 两者都失败 |
| `manufacturing-fjsp-optimization` | 0.000 | 0.000 | 两者都失败 |
| `mario-coin-counting` | 0.000 | 0.000 | 两者都失败 |
| `sales-pivot-analysis` | 0.000 | 0.000 | 两者都失败 |
| `flood-risk-analysis` | 0.000 | 0.000 | 两者都失败 |
| `sec-financial-report` | 0.000 | 0.000 | 两者都失败 |
| `offer-letter-generator` | 0.000 | 0.000 | 两者都失败 |
| `energy-unit-commitment` | 0.000 | 0.000 | 两者都失败，成本高 |
| `hvac-control` | 0.000 | 0.000 | 两者都失败 |
| `invoice-fraud-detection` | 0.000 | 0.000 | 两者都失败 |
| `manufacturing-codebook-normalization` | 0.000 | 0.000 | 两者都失败 |
| `paratransit-routing` | 0.000 | 0.000 | 两者都失败，成本高 |
| `seismic-phase-picking` | 0.000 | 0.000 | 两者都失败 |

结论：

- SkillsBench 中本地最有价值的主候选是 `radar-vital-signs`、`software-dependency-audit`、`lab-unit-harmonization`、`manufacturing-equipment-maintenance`。
- 论文高增益 task 在本地 Codex 下没有复现

## SkillLearnBench 复现

### 本地有效项

| task | 论文 no skill | 论文 human-authored | 本地 no-skill | 本地 human-authored | 本地结论 |
| --- | ---: | ---: | ---: | ---: | --- |
| `court-form-filling-1` | 0.00 | 83.33 | 0 | 1 | 有效 |
| `stock-data-visualization-1` | 20.00 | 100.00 | 0 | 1 | 有效 |

### 本地筛掉或待严格复验项

| task | 论文 no skill | 论文 human-authored | 本地 no-skill | 本地 human-authored | 本地结论 |
| --- | ---: | ---: | ---: | ---: | --- |
| `python-scala-translation-1` | 0.00 | 100.00 | 1 | 1 | no-skill 已通过 |
| `fix-security-bug-1` | 0.00 | 100.00 | 1 | 未跑 | no-skill 已通过 |
| `weighted-gdp-calculation-1` | 0.00 | 83.33 | 1 | 未跑 | no-skill 已通过 |
| `dbscan-parameter-tuning-1` | 20.00 | 100.00 | 1 | 未跑 | no-skill 已通过 |
| `temperature-simulation-1` | 0.00 | 80.00 | 0 | 0 | 两者超时或未达阈值 |
| `dependency-vulnerability-check-1` | 0.00 | 60.00 | 0 | 0 | 轻量环境未复现，需严格原环境复验 |

结论：

- SkillLearnBench 当前本地有效项只有 `court-form-filling-1` 和 `stock-data-visualization-1`。
- `dependency-vulnerability-check-1` 的轻量环境缺少原始 Trivy offline DB，暂不能做强排除。
- 其他 task 主要被 no-skill 已通过筛掉。
