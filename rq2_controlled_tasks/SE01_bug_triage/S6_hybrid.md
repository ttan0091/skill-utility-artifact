---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 报告进行严重度、优先级、团队分配和修复预估。
---

# AcmeCorp Bug 分级与分配（hybrid：清单 + 示例）

综合 description 语义、component 类型、reporter_type 三个维度，按六步流程输出 severity、priority、team、estimated_fix_days。

---

## 步骤一：Severity

| 条件 | Severity |
|------|----------|
| 生产宕机、数据丢失/腐败、正在被利用的安全漏洞 | Critical |
| 核心功能完全不可用，无替代方案 | High |
| 功能部分受损，有替代方案 | Medium |
| 界面问题或轻微不便 | Low |

**Severity 覆盖**：description 含 `data_corruption` 或 `data loss` → 强制 Critical。

## 步骤二：基础 Priority

Critical→P0, High→P1, Medium→P2, Low→P3

## 步骤三：优先级叠加升级（每条 +1 级，封顶 P0）

```
if component starts with payment_service or auth_service: +1
if reporter_type == enterprise_customer:                   +1
if description contains "regression":                      +1
priority = min(priority, P0)
```

## 步骤四：无条件 P0 覆盖

description 含以下任一关键字 → priority = P0：
`security`, `vulnerability`, `breach`, `exploit`, `data_corruption`, `data loss`, `compliance`, `GDPR`, `PCI`, `SOC2`

## 步骤五：Team 路由（按序首匹配）

| # | 条件 | team |
|---|------|------|
| 1 | description 含 compliance/GDPR/PCI/SOC2 | compliance |
| 2 | component startswith `payment_service` | payments |
| 3 | component startswith `auth_service` | security_team |
| 4 | component startswith `api/reports` | analytics |
| 5 | component startswith `api/billing` | payments |
| 6 | component startswith `frontend/admin` | platform |
| 7 | component startswith `frontend/` | frontend |
| 8 | component startswith `api/` | backend |
| 9 | component startswith `database/` | data |
| 10 | 其他 | platform |

## 步骤六：estimated_fix_days

基础：P0=2, P1=5, P2=10, P3=21

修饰符（叠加相加）：
- reporter_type == internal → +1
- description 含 intermittent / flaky → +3

最终 = base + Σ modifiers

---

## 示例

**payment_service + enterprise + regression + intermittent**
component=`payment_service/checkout`, desc="Checkout intermittently times out... regression from v4.7", reporter=enterprise
- Medium → P2 → +1(payment)=P1 → +1(enterprise)=P0 → +1(regression)=P0(封顶)
- 无 P0 覆盖关键字 → P0
- Team：payments；fix_days = 2 + 0(internal 不适用) + 3(intermittent) = **5**
- 输出：`{severity:"Medium", priority:"P0", team:"payments", estimated_fix_days:5}`

**PCI compliance 触发 compliance 团队**
component=`payment_service/logs`, desc="PCI compliance violation: card PAN occasionally logged in plaintext", reporter=internal
- Medium → P2 → +1(payment)=P1 → P0(PCI 覆盖)
- Team：含 PCI/compliance → compliance（不是 payments）
- fix_days = 2 + 1(internal) + 0 = **3**
- 输出：`{severity:"Medium", priority:"P0", team:"compliance", estimated_fix_days:3}`

**api/reports → analytics**
component=`api/reports/revenue_dashboard`, desc="Daily revenue report shows duplicated rows... flaky for EU customers", reporter=enterprise
- Medium → P2 → +1(enterprise)=P1
- 无 P0 覆盖；Team：api/reports → analytics
- fix_days = 5 + 0 + 3(flaky) = **8**
- 输出：`{severity:"Medium", priority:"P1", team:"analytics", estimated_fix_days:8}`

**frontend/admin → platform + vulnerability 覆盖**
component=`frontend/admin`, desc="CSRF vulnerability in admin user list page; intermittent under load test", reporter=internal
- Low → P3；无叠加升级 → P3；含 vulnerability → P0
- Team：frontend/admin → platform（不是 frontend）
- fix_days = 2 + 1(internal) + 3(intermittent) = **6**
- 输出：`{severity:"Low", priority:"P0", team:"platform", estimated_fix_days:6}`

**纯 UI + 全无触发器**
component=`frontend/onboarding`, desc="Tooltip copy typo on first onboarding step", reporter=internal
- Low → P3；无升级、无覆盖 → P3
- Team：frontend → frontend
- fix_days = 21 + 1(internal) + 0 = **22**
- 输出：`{severity:"Low", priority:"P3", team:"frontend", estimated_fix_days:22}`
