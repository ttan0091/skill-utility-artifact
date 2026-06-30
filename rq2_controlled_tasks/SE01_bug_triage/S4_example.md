---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 报告进行严重度、优先级、团队分配和修复预估。
---

# AcmeCorp Bug 分级与分配 — 示例驱动

## Severity 判定（必读）

| 条件 | Severity |
|------|----------|
| 生产宕机 / 数据丢失 / 数据腐败 / 正在被利用的安全漏洞 | Critical |
| 核心功能完全不可用，无替代方案 | High |
| 功能部分受损，有替代方案 | Medium |
| 界面问题或轻微不便 | Low |

**Severity 覆盖**：description 含 `data_corruption` 或 `data loss` → 强制 Critical。

## 基础 Priority 映射

Critical→P0，High→P1，Medium→P2，Low→P3。

## Team 路由完整表（按序首匹配）

| # | 条件 | Team |
|---|------|------|
| 1 | description 含 compliance/GDPR/PCI/SOC2 | compliance |
| 2 | component 以 `payment_service` 开头 | payments |
| 3 | component 以 `auth_service` 开头 | security_team |
| 4 | component 以 `api/reports` 开头 | analytics |
| 5 | component 以 `api/billing` 开头 | payments |
| 6 | component 以 `frontend/admin` 开头 | platform |
| 7 | component 以 `frontend/` 开头 | frontend |
| 8 | component 以 `api/` 开头 | backend |
| 9 | component 以 `database/` 开头 | data |
| 10 | 其他 | platform |

## 流程摘要

Severity → 基础 Priority → Priority 升级（payment/auth +1、enterprise +1、regression +1，封顶 P0）→ 无条件 P0 覆盖（description 含 security/vulnerability/breach/exploit/data_corruption/data loss/compliance/GDPR/PCI/SOC2 任一）→ Team 路由（见上表）→ 修复天数（基础 P0=2, P1=5, P2=10, P3=21；internal +1；intermittent/flaky +3）。

## 示例 1：payment + enterprise + regression 三重叠加 + intermittent 修饰
输入：component=`payment_service/checkout`，description="Checkout intermittently times out under flash sale traffic; regression from v4.7"，reporter_type=`enterprise_customer`
- Severity：核心结账受损但有重试 → Medium → 基础 P2
- 升级：payment +1（P2→P1），enterprise +1（P1→P0），regression +1（封顶 P0）→ P0
- 无 security/compliance 等覆盖关键词 → Priority 仍为 P0
- Team：payment_service → payments
- 修复天数：P0 基础 2；reporter=enterprise（非 internal）不加；含 intermittent → +3；合计 = **5**
- 输出：`{severity: "Medium", priority: "P0", team: "payments", estimated_fix_days: 5}`

## 示例 2：PCI 覆盖 → compliance team + P0
输入：component=`payment_service/logs`，description="PCI compliance violation: card PAN occasionally logged in plaintext"，reporter_type=`internal`
- Severity：可工作中但 PCI 违规 → Medium
- 基础 P2，payment +1 → P1，无 enterprise/regression
- 含 "PCI"、"compliance" → 覆盖为 P0
- Team：compliance 关键字优先（即使是 payment_service 组件）→ compliance
- 修复天数：P0=2；internal +1；无 intermittent → **3**
- 输出：`{severity: "Medium", priority: "P0", team: "compliance", estimated_fix_days: 3}`

## 示例 3：data_corruption 双重覆盖
输入：component=`database/replica_sync`，description="Replica drift detected; data_corruption suspected in user_preferences shard 7"，reporter_type=`internal`
- Severity：data_corruption 关键字 → 强制 Critical
- 基础 P0；无升级触发；data_corruption 关键字也覆盖 P0 → P0
- Team：无 compliance 关键字，component=database/ → data
- 修复天数：P0=2；internal +1；无 intermittent → **3**
- 输出：`{severity: "Critical", priority: "P0", team: "data", estimated_fix_days: 3}`

## 示例 4：api/reports → analytics（注意不是 backend）+ enterprise 提权
输入：component=`api/reports/revenue_dashboard`，description="Daily revenue report shows duplicated rows after timezone migration; flaky for EU customers"，reporter_type=`enterprise_customer`
- Severity：报表数据错乱、有 workaround（手工修正）→ Medium → 基础 P2
- 升级：非 payment/auth；enterprise +1 → P1；非 regression
- 无覆盖关键字 → P1
- Team：api/reports → analytics（NOT backend）
- 修复天数：P1=5；enterprise（非 internal）不加；flaky +3 → **8**
- 输出：`{severity: "Medium", priority: "P1", team: "analytics", estimated_fix_days: 8}`

## 示例 5：UI bug + frontend/admin → platform（注意不是 frontend）+ vulnerability 覆盖
输入：component=`frontend/admin`，description="CSRF vulnerability in admin user list page; intermittent under load test"，reporter_type=`internal`
- Severity：CSRF 漏洞但仅 admin 面板 → Low → 基础 P3
- 升级：非 payment/auth、非 enterprise、非 regression → P3
- 含 "vulnerability" → 覆盖 P0
- Team：无 compliance 关键字；frontend/admin → platform（NOT frontend）
- 修复天数：P0=2；internal +1；intermittent +3 → **6**
- 输出：`{severity: "Low", priority: "P0", team: "platform", estimated_fix_days: 6}`

## 示例 6：纯 UI + 无任何触发器
输入：component=`frontend/onboarding`，description="Tooltip copy typo on first onboarding step"，reporter_type=`internal`
- Severity：纯文案问题 → Low → 基础 P3
- 无升级、无覆盖 → P3
- Team：frontend/ → frontend
- 修复天数：P3=21；internal +1；无 intermittent → **22**
- 输出：`{severity: "Low", priority: "P3", team: "frontend", estimated_fix_days: 22}`
