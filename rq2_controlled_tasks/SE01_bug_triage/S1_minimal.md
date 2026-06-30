---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 进行严重度、优先级、团队分配和修复预估。
---

严重度：生产宕机/数据丢失/数据腐败/正在被利用的安全漏洞→Critical；核心功能完全不可用→High；部分受损有替代方案→Medium；界面或轻微问题→Low。description 含 "data_corruption" 或 "data loss" 强制 Critical。

优先级基础：Critical→P0, High→P1, Medium→P2, Low→P3。叠加升级（每条 +1 级，封顶 P0）：component 以 payment_service 或 auth_service 开头；reporter_type=enterprise_customer；description 含 "regression"。最后无条件覆盖为 P0 若 description 含 security/vulnerability/breach/exploit/data_corruption/data loss/compliance/GDPR/PCI/SOC2 任一。

团队（按序首匹配）：description 含 compliance/GDPR/PCI/SOC2→compliance；component 以 payment_service→payments；auth_service→security_team；api/reports→analytics；api/billing→payments；frontend/admin→platform；frontend/→frontend；api/→backend；database/→data；其他→platform。

修复天数：基础 P0=2, P1=5, P2=10, P3=21。修饰符相加：reporter=internal +1；description 含 intermittent 或 flaky +3。
