---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 报告进行严重度、优先级、团队分配和修复预估。
---

# AcmeCorp Bug 分级与分配规则

## 第一步：确定 Severity
- Critical：生产宕机、数据丢失、数据腐败、正在被利用的安全漏洞
- High：核心功能完全不可用，无替代方案
- Medium：功能部分受损，有替代方案
- Low：界面问题或轻微不便
- **Severity OVERRIDE**：description 含 `"data_corruption"` 或 `"data loss"` → 强制 Critical

## 第二步：基础 Priority
- Critical → P0
- High → P1
- Medium → P2
- Low → P3

## 第三步：优先级升级（叠加，每条 +1 级，最终封顶 P0）
- [ ] component 以 `payment_service` 或 `auth_service` 开头 → +1 级
- [ ] reporter_type == `enterprise_customer` → +1 级
- [ ] description 含 `"regression"`（不区分大小写）→ +1 级

## 第四步：优先级无条件覆盖（强制 P0）
- description 含以下任一关键字 → Priority = P0：
  - `security`, `vulnerability`, `breach`, `exploit`
  - `data_corruption`, `data loss`
  - `compliance`, `GDPR`, `PCI`, `SOC2`

## 第五步：Team 分配（按序首匹配，命中即停）
1. description 含 `compliance`/`GDPR`/`PCI`/`SOC2` → `compliance`
2. component 以 `payment_service` 开头 → `payments`
3. component 以 `auth_service` 开头 → `security_team`
4. component 以 `api/reports` 开头 → `analytics`（注意：不是 backend）
5. component 以 `api/billing` 开头 → `payments`
6. component 以 `frontend/admin` 开头 → `platform`（注意：不是 frontend）
7. component 以 `frontend/` 开头 → `frontend`
8. component 以 `api/` 开头 → `backend`
9. component 以 `database/` 开头 → `data`
10. 其他 → `platform`

## 第六步：estimated_fix_days
基础（按最终 Priority）：
- P0 → 2
- P1 → 5
- P2 → 10
- P3 → 21

修饰符（叠加相加）：
- [ ] reporter_type == `internal` → +1（工程 SLA buffer）
- [ ] description 含 `intermittent` 或 `flaky` → +3（难复现）

最终 = 基础 + 各修饰符之和。
