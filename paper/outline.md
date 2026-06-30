核心叙事

Skill 的主要价值是补充模型缺少的任务知识；不同写法主要影响执行成本。其效果取决于任务是否存在真实知识缺口，而非始终有效。 

1. Introduction

* 软件工程 Agent 需要内部规则、SOP 和决策知识。
* Skill 是封装这些知识的可复用软件制品。
* 提出三个问题：Skill 如何组织、写法如何影响 Agent、Skill 在什么条件下有效。

2. RQ1：现实 Skill 如何组织？

* 分析 1,000 个 popular 和 1,000 个 random Skill。
* 从 package、instruction component、presentation 三个层次描述 Skill。
* 总结六类写法：minimal、checklist、narrative、example-driven、code-template、hybrid。
* 结论：Skill 不只是提示词文件，还可能包含脚本、配置、示例和数据资产。

3. RQ2：Skill 知识与写法如何影响 Agent？

* 在六类软件工程任务上比较 no-skill 和六种写法。
* no-skill 平均通过率为 15.6%，Skill 条件达到 96.7%–99.4%。
* 不同 Skill 写法之间正确率差异较小，但 token、时间和工具调用存在差异。
* 结论：知识完整性决定正确率，表达方式主要影响效率。  

4. RQ3：Skill 在什么条件下仍然有效？

* 复现外部 benchmark：7 个原本有效的 Skill 中，仅 2 个仍保持优势。
* Istio 高保真改写表明，不同组织形式可以保持相近正确率，但没有一种写法在所有成本指标上最优。
* 较弱模型实验也未显示“模型越弱，Skill 越有效”。
* 结论：Skill 效果由模型能力、任务难度、知识缺口和上下文成本共同决定。 

5. Discussion

提出统一解释：

Skill 净收益 = 弥补知识缺口的收益 − 上下文与执行成本。

实践建议：

* 优先保证规则和约束完整；
* 不只优化 Skill 文件长度，还要评估运行时成本；
* Skill 应针对具体模型和任务重新验证。

6. Threats to Validity

讨论自建任务的知识缺口设计、写法间的信息等价性、模型与任务覆盖范围，以及外部实验样本量有限的问题。

7. Conclusion

Skill 并非普遍有效的提示增强方法。它在补充模型缺失知识时显著提高正确率，而组织方式主要影响 Agent 使用这些知识的效率。