# Karpathy 固定提示词 overlay 实验摘要

## 实验设置

本实验基于 5.18 自建 SE tasks。

- 任务数：6 个任务类型
- 每个任务 case 数：30
- 新增条件：S7、S8
- S7 定义：原 `S6_hybrid.md` 加 Karpathy 固定行为提示词
- S8 定义：S0 通用提示词加 Karpathy 固定行为提示词
- 运行方式：
  - `python3 <LOCAL_RA3_ROOT>/5.18/tasks/run_experiment.py --style=S7 --parallel`
  - `python3 <LOCAL_RA3_ROOT>/5.18/tasks/run_experiment.py --style=S8 --parallel`
- 结果文件：`<LOCAL_RA3_ROOT>/5.18/tasks/results/agent/summary.json`

## 正确率对比

| task | S0 | S0+Karpathy | S6_hybrid | S7_karpathy_hybrid |
| --- | ---: | ---: | ---: | ---: |
| SE01_bug_triage | 0/30 | 30/30 | 30/30 | 30/30 |
| SE02_code_review | 4/30 | 9/30 | 28/30 | 29/30 |
| SE03_security_scan | 8/30 | 7/30 | 27/30 | 28/30 |
| SE04_code_generation | 0/30 | 0/30 | 30/30 | 30/30 |
| SE05_sql_generation | 16/30 | 16/30 | 30/30 | 30/30 |
| SE06_test_generation | 0/30 | 0/30 | 30/30 | 30/30 |
| 平均 | 15.6% | 34.4% | 97.2% | 98.3% |

## 成本对比

| condition | 平均正确率 | 平均 skill tokens | 平均 input | 平均 output | 平均 reasoning | 平均命令数 | 平均秒数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S0 | 15.6% | 15 | 298.4K | 6618 | 756 | 11.0 | 217.6 |
| S0+Karpathy | 34.4% | 547 | 472.4K | 8544 | 1159 | 13.5 | 316.1 |
| S6_hybrid | 97.2% | 1255 | 275.8K | 8345 | 1036 | 9.7 | 226.0 |
| S7_karpathy_hybrid | 98.3% | 1796 | 362.9K | 6559 | 1153 | 10.2 | 163.5 |

## 结论

- S0+Karpathy 相比 S0 平均正确率从 15.6% 提升到 34.4%，但仍远低于 S6 的 97.2%。
- S0+Karpathy 的提升主要来自 SE01、SE02；SE03 略降，SE04、SE05、SE06 没有改善。
- S0+Karpathy 的平均 skill tokens 从 15 增加到 547，平均 input tokens 从 298.4K 增加到 472.4K。
- S0+Karpathy 的平均运行时间从 217.6 秒增加到 316.1 秒。
- S7 相比 S6 平均正确率从 97.2% 提升到 98.3%，提升很小。
- S7 在 SE02 和 SE03 各多对 1 个 case，其余任务和 S6 持平。
- S7 的平均 skill tokens 从 1255 增加到 1796，提示词长度明显上升。
- S7 的平均 input tokens 从 275.8K 增加到 362.9K，输入成本上升。
- S7 的平均运行时间从 226.0 秒下降到 163.5 秒，本轮运行更快。
- 这组结果支持一个弱结论：Karpathy 固定提示词在自建 5.18 任务上没有带来明显正确率提升，但可能改变 agent 执行路径和耗时。

## 注意

这组自建任务的 no-skill 基线很弱，skill 条件整体接近满分。S0+Karpathy 说明固定行为提示词本身能带来部分提升，但无法替代任务专用 skill。S7 的正确率提升空间很小，因此它更适合观察成本和执行行为，较难作为强正确率提升证据。
