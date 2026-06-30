---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 报告进行严重度、优先级、团队分配和修复预估。
---

# AcmeCorp Bug 分级与分配规则

公司的 Bug 分级流程将有限工程资源导向真正紧迫的问题。每条 Bug 必须依次走过严重度评估、优先级计算、团队路由、修复天数估算四个阶段，规则与业界惯例多处不同——必须严格按本文档执行，不要套用通用直觉。

**第一阶段：确定 Severity。** Severity 反映问题的客观技术影响。若 description 描述生产宕机、数据丢失、数据腐败或正在被利用的安全漏洞，定为 Critical；若核心业务功能完全无法使用且无替代方案，定为 High；若功能部分受损但存在临时替代手段，定为 Medium；仅为界面问题或轻微不便定为 Low。Severity 有一条强制覆盖：description 出现 `data_corruption` 或 `data loss` 字样，不论其他描述，Severity 直接强制 Critical。

**第二阶段：计算 Priority。** 基础映射：Critical→P0、High→P1、Medium→P2、Low→P3。随后按顺序累加最多三条升级规则，每条让 Priority 上升一级（P3→P2→P1→P0），最终封顶 P0：(1) 若 component 以 `payment_service` 或 `auth_service` 开头，+1；(2) 若 reporter_type 是 `enterprise_customer`，+1；(3) 若 description 含 `regression`（不区分大小写），+1。叠加完毕后再做一次无条件覆盖：若 description 含 `security`、`vulnerability`、`breach`、`exploit`、`data_corruption`、`data loss`、`compliance`、`GDPR`、`PCI`、`SOC2` 任一关键字，Priority 直接覆盖为 P0。

**第三阶段：分配 Team。** 路由规则按顺序检查，首条命中即停。第一条特殊：若 description 含 `compliance`/`GDPR`/`PCI`/`SOC2`，团队为 `compliance`，不再看 component。其后才按 component 前缀分流：`payment_service`→`payments`、`auth_service`→`security_team`、`api/reports`→`analytics`（注意是分析团队，不是 backend）、`api/billing`→`payments`、`frontend/admin`→`platform`（管理台归平台团队，不是 frontend）、`frontend/`→`frontend`、`api/`→`backend`、`database/`→`data`，其他归 `platform`。

**第四阶段：估算 estimated_fix_days。** 基础天数按最终 Priority：P0=2、P1=5、P2=10、P3=21（注意：与业界常见的 1/3/7/14 不同，本公司 SLA 略宽松）。在此基础上再加修饰符：reporter_type=`internal` 时 +1 天（工程自报留缓冲）；description 含 `intermittent` 或 `flaky` 时 +3 天（难复现）。最终值 = 基础 + 各修饰符之和。
