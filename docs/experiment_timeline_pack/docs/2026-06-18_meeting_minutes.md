# 会议纪要

时间：2026-06-18

## 一、会议主题

本次会议围绕 skill 研究的实验结果、研究问题、论文故事线和后续收束方向展开。讨论重点包括：

1. 已有 skill benchmark 与本地复现实验的结果。
2. Karpathy 固定提示词 overlay 的效果。
3. 自建 5.18 SE tasks 的可信度和解释方式。
4. skill 研究应如何放到更大的软件工程知识与 context engineering 框架下。
5. 后续是否补充本地小模型实验。

## 二、已有实验结果讨论

### 1. 外部 benchmark 复现结果

Tao 汇报了上周实验结果。当前已从多篇文章中筛选并复现了一批本地有效 skill，但不少文章中声称有效的 skill 在本地复现时优势并不稳定。

主要观察：

1. 有些外部文章中的 task 数量较少，部分 skill 只有一个对应任务，因此难以抵消实验波动。
2. SWE-Skills-Bench 中部分 skill 每个 skill 有 10 个任务，相对更能减少随机性影响。
3. 许多 paper 中标记有效的 skill，在当前 Codex 或更强模型下，本地复现不出明显提升。
4. 可能原因包括模型变强以后，原本需要 skill 的任务已经可以由 no-skill agent 完成，导致 skill 的必要性下降。

会议形成的共识是，外部 benchmark 仍然需要作为背景和动机使用。它们可以说明已有 benchmark 在强模型下开始出现失效或饱和，从而支持我们设计更可控任务集的必要性。

### 2. Karpathy 固定提示词 overlay

会议讨论了 Karpathy 固定提示词在两个 SWE 本地有效 case 上的表现。

已观察到：

1. 在 SWE 本地有效 case 中，Karpathy overlay 没有带来稳定提升。
2. 对 istio-traffic-management 和 prompt-engineering-patterns 来说，original skill 往往比 original + Karpathy 更好或接近。
3. 这说明 meta-level 行为提示不一定能替代 domain-specific skill。
4. 由于现代 agent 和模型本身已经内置大量系统提示和行为规范，额外加入 Karpathy prompt 的边际收益可能有限。

讨论中也提到，如果某些固定行为提示真的普遍有效，模型或 agent 厂商很可能已经把类似内容加入系统提示或 agent prompt 中。

## 三、自建 5.18 SE tasks 的讨论

### 1. 自建任务的基本结构

自建 5.18 SE tasks 被认为是目前最有说服力的一组结果。该实验包含 6 类软件工程任务，每类 30 个 case，共 180 个 case。

会议中提到的 6 类任务大体包括：

1. bug 分类与分派。
2. code review。
3. security scan。
4. code generation。
5. 其他软件工程生成类任务。
6. 依赖具体内部规则或 SOP 的任务。

这些任务被设计成 skill 信息比较关键的场景。很多规则是预训练知识中不存在的内部标准，因此 no-skill agent 难以猜中，with-skill agent 更容易做对。

### 2. 自建任务的优势与风险

优势：

1. 任务非常贴近软件工程实践。
2. skill 中包含明确、具体、不可由预训练知识直接获得的规则。
3. 每类任务有 30 个 case，实验量比很多外部候选更稳定。
4. 可以直接比较不同 skill 写法、Karpathy overlay、token 消耗和正确率。

风险：

1. benchmark 是自建的，审稿人可能质疑任务是否人为偏向 skill。
2. 需要清楚说明为什么现有 benchmark 不足以支撑当前问题。
3. 需要解释自建任务的设计原则和有效性来源。

会议倾向认为，自建任务可以成为主实验，但需要用外部 benchmark 复现失败或效果弱化作为动机支撑。

### 3. 分类任务与生成任务差异

Xu 提出需要把 6 类任务拆开看，尤其关注前三类偏分类任务和后三类偏生成任务之间是否存在差异。

讨论点：

1. Karpathy prompt 更偏向编码与生成流程，可能对 code generation 更适配。
2. 分类任务主要依赖规则理解，可能更依赖 domain-specific skill。
3. 实际结果中，Karpathy overlay 对部分分类任务有明显影响，但对部分生成任务提升有限。
4. 需要进一步查看 6 类任务分别的正确率，判断 skill 和 overlay 在不同任务类型上的作用机制。

## 四、skill 写法与 token economy

会议再次确认，研究重点不是简单证明 skill 一定提升正确率，而是研究：

1. 什么场景下 skill 仍然有用。
2. 在已有知识或 SOP 被提取成 skill 的前提下，skill 应该怎么写。
3. 哪种写法能在尽量少 token 消耗下保留效果。
4. skill 写法是否存在可总结的 practice。

Shidong 提出，可以把本文定位成 empirical study。第一部分总结现有 skill 的组成、风格和层级，第二部分通过实验观察不同写法在性能和 token economy 上的差异。

大家认可 token economy 是重要维度。即使正确率相近，更低 token 消耗、更短运行时间、更少 command execution 也有研究价值。

会议中也提到，minimum 写法和 narrative、example、code 等格式型写法性质不同。minimum 涉及对原始 skill 信息的语义压缩，因此需要考虑哪些信息可以删，哪些关键规则必须保留。

## 五、小模型与本地模型实验

会议讨论了是否补充小模型或本地模型实验。

提出的假设：

1. 强模型可能已经不太需要 skill。
2. 更弱或更便宜的模型可能更依赖 skill。
3. 如果小模型 + skill 能接近强模型 no-skill 或强模型 + skill 的效果，就能形成更强的 token economy 论点。
4. 企业场景中，全流程使用最强模型成本较高，因此本地模型或便宜模型 + skill 的组合具有实际意义。

已有小模型实验初步结果显示，之前使用的较小 Codex 模型并没有明显体现 skill 价值，可能是模型仍然较强，也可能是任务不够难。

会议建议：

1. 如果时间允许，可以补充一组本地小模型实验。
2. 小模型实验可以作为额外维度，使研究更完整。
3. 需要明确小模型实验的假设和比较对象，例如小模型 no-skill、小模型 with-skill、强模型 no-skill、强模型 with-skill。

## 六、研究定位与论文故事线

会议逐渐形成一个更大的 framing：skill 可以被放入软件工程知识与 context engineering 的框架中理解。

Xu 分享了 context engineering 相关思路：

1. 软件工程中的 code、repo、文档、issue 和历史记录往往集中存放，context 边界相对清楚。
2. 企业一般知识工作中的 context 更分散，可能分布在 Slack、email、文档、人脑和团队默契中。
3. 当前很多系统主要 capture facts 和 knowledge，但较少 capture 历史 decision、exception、SOP 和隐性规则。
4. skill 可以被理解为一种 context 或知识封装形式，用于保存 decision logic、workflow 和可复用 SOP。
5. 长远来看，可以研究哪些知识适合放入 skill，哪些适合放入 knowledge graph，哪些适合通过其他形式保存。

会议认为，这个更大的视角可以用于 background 和 motivation。当前论文可以聚焦在一个较窄问题上：当 knowledge 或 SOP 已经被提取成 skill 后，哪种写法更有效、更经济。

skill extraction 可以作为后续工作展开，即未来研究如何从企业已有文档、历史决策和团队经验中提取可用 skill。

## 七、初步研究问题整理

会议中形成的潜在研究问题包括：

RQ1：现有 skill package 通常由哪些 component 构成，它们有哪些常见写法和层级？

RQ2：在软件工程任务中，不同 skill 写法如何影响 agent 的正确率、token 消耗、运行时间和命令执行行为？

RQ3：在强模型、小模型或本地模型条件下，skill 的边际价值是否不同？

## 八、后续行动项

1. Tao 总结本次讨论，形成关于研究动机和论文故事线的文字版本。
2. 将 skill 研究放入更大的软件工程 knowledge 和 context engineering 框架中重新包装 background。
3. 梳理已有实验结果，判断哪些适合画图，哪些适合放表格。
4. 对自建 5.18 SE tasks 按 6 类任务拆分结果，重点比较分类任务和生成任务。
5. 继续维护外部 benchmark 复现实验，用于说明现有 benchmark 在强模型下的局限。
6. 如果时间允许，补充一组本地小模型或更弱模型实验。
7. 开始收束论文结构，围绕调研和实验两大块组织 submission 版本。

## 九、会议结论

本次会议的核心结论是，当前研究应逐步收束为一篇 empirical study。论文可以从软件工程知识和 context engineering 的大背景出发，把 skill 视为一种封装 SOP、decision logic 和任务规则的知识形式。实验部分则聚焦不同 skill 写法在正确率和 token economy 上的影响。

目前最有支撑力的结果来自自建 5.18 SE tasks。外部 benchmark 的复现结果可以作为动机，说明已有 benchmark 在强模型条件下容易出现 no-skill 饱和，因此需要更可控、更能体现 skill 价值的任务设计。后续重点是整理故事线、拆分任务级结果、补充必要的小模型实验，并把已有数据转化为论文中的图表和分析。
