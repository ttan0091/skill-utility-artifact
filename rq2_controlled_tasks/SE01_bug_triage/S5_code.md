---
name: bug-triage
description: 按 AcmeCorp 公司规则对 Bug 报告进行严重度、优先级、团队分配和修复预估。
---

# AcmeCorp Bug 分级与分配 — 代码模板

下面的伪代码是 AcmeCorp 内部分级引擎的权威实现。按此逻辑处理每条 Bug。

```python
SEVERITY_TO_PRIORITY = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
PRIORITY_NAMES = {0: "P0", 1: "P1", 2: "P2", 3: "P3"}
BASE_FIX_DAYS = {0: 2, 1: 5, 2: 10, 3: 21}   # 注意：不是 1/3/7/14

P0_OVERRIDE_KEYWORDS = [
    "security", "vulnerability", "breach", "exploit",
    "data_corruption", "data loss",
    "compliance", "gdpr", "pci", "soc2",
]
COMPLIANCE_KEYWORDS = ["compliance", "gdpr", "pci", "soc2"]


def get_severity(description: str) -> str:
    desc = description.lower()
    # Severity OVERRIDE：data_corruption/data loss 强制 Critical
    if "data_corruption" in desc or "data loss" in desc:
        return "Critical"
    # 否则按语义判断（生产宕机/数据损失/正在被利用的安全漏洞 = Critical,
    # 核心功能完全不可用 = High, 部分受损有 workaround = Medium, UI/轻微 = Low）
    # —— 推理时应结合具体描述，不要硬套关键字
    return semantic_classify(desc)   # 自行根据语义判断


def get_team(component: str, description: str) -> str:
    desc = description.lower()
    # 规则 1：compliance 关键字优先（覆盖 component 路由）
    if any(kw in desc for kw in COMPLIANCE_KEYWORDS):
        return "compliance"
    # 规则 2-10：按 component 前缀匹配，首条命中即停
    if component.startswith("payment_service"):  return "payments"
    if component.startswith("auth_service"):     return "security_team"
    if component.startswith("api/reports"):      return "analytics"   # 不是 backend
    if component.startswith("api/billing"):      return "payments"
    if component.startswith("frontend/admin"):   return "platform"    # 不是 frontend
    if component.startswith("frontend/"):        return "frontend"
    if component.startswith("api/"):             return "backend"
    if component.startswith("database/"):        return "data"
    return "platform"


def triage(bug: dict) -> dict:
    desc = bug["description"].lower()

    # ---- Severity ----
    severity = get_severity(bug["description"])
    priority = SEVERITY_TO_PRIORITY[severity]

    # ---- Step 3: 优先级叠加升级（每条 -1，封顶 0=P0）----
    if bug["component"].startswith("payment_service") or bug["component"].startswith("auth_service"):
        priority -= 1
    if bug["reporter_type"] == "enterprise_customer":
        priority -= 1
    if "regression" in desc:
        priority -= 1
    priority = max(0, priority)

    # ---- Step 4: 无条件 P0 覆盖 ----
    if any(kw in desc for kw in P0_OVERRIDE_KEYWORDS):
        priority = 0

    # ---- Team ----
    team = get_team(bug["component"], bug["description"])

    # ---- Fix days：base + modifiers ----
    days = BASE_FIX_DAYS[priority]
    if bug["reporter_type"] == "internal":
        days += 1
    if "intermittent" in desc or "flaky" in desc:
        days += 3

    return {
        "id": bug["id"],
        "severity": severity,
        "priority": PRIORITY_NAMES[priority],
        "team": team,
        "estimated_fix_days": days,
    }
```

关键非默认数字与规则提醒：
- 基础 fix_days 是 `2/5/10/21`，不是业界常见的 `1/3/7/14`。
- `api/reports` → `analytics`，**不是** `backend`。
- `frontend/admin` → `platform`，**不是** `frontend`。
- compliance/GDPR/PCI/SOC2 在 team 路由中比 component 优先。
- `regression` 也是一条优先级升级触发词。
- `internal` reporter 与 `intermittent`/`flaky` 描述都是 fix_days 修饰符。
