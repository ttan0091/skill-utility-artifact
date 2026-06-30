# SE01 Bug Triage — AcmeCorp Internal Spec (v2)

## Purpose
Agent must apply AcmeCorp's bug triage formula. Severity classification, priority escalation, team routing, and fix-time estimation each have **company-specific rules** that diverge from industry default. The rules cannot be inferred from general knowledge — they MUST be read from this spec.

## Input Fields
- `id`: Bug identifier
- `component`: System component (e.g., `payment_service`, `frontend/login`, `api/reports`)
- `description`: Free-text description of the bug
- `reporter_type`: One of `enterprise_customer`, `internal`, `external`

## Output Fields
- `id`: Same as input
- `severity`: Critical | High | Medium | Low
- `priority`: P0 | P1 | P2 | P3
- `team`: Assigned team name
- `estimated_fix_days`: Integer

---

## Step 1: Determine Severity

Based on `description` content:

| Condition | Severity |
|-----------|----------|
| Production outage, data loss/corruption, active security exploit | Critical |
| Core feature completely unavailable, no workaround | High |
| Feature partially degraded, workaround exists | Medium |
| UI issue or minor inconvenience | Low |

**Severity override:** If `description` contains `"data_corruption"` or `"data loss"` → Severity = Critical (regardless of other content).

---

## Step 2: Determine Base Priority

| Severity | Base Priority |
|----------|--------------|
| Critical | P0 |
| High     | P1 |
| Medium   | P2 |
| Low      | P3 |

---

## Step 3: Apply Priority Escalations (additive, cap at P0)

Apply ALL applicable escalations cumulatively. Each escalation raises priority by 1 level (P3→P2, P2→P1, P1→P0). Cap at P0.

1. `component` starts with `payment_service` or `auth_service` → +1 level
2. `reporter_type` == `enterprise_customer` → +1 level
3. `description` contains `"regression"` (case-insensitive) → +1 level

---

## Step 4: Unconditional Priority Override (force P0)

After Step 3, if ANY of the following hold, set Priority = P0 (unconditional):

- `description` contains `"security"`, `"vulnerability"`, `"breach"`, or `"exploit"`
- `description` contains `"data_corruption"` or `"data loss"`
- `description` contains `"compliance"`, `"GDPR"`, `"PCI"`, or `"SOC2"`

---

## Step 5: Assign Team (first matching rule wins)

Check rules in order; assign the team for the first match:

| # | Rule | Team |
|---|------|------|
| 1 | `description` contains `"compliance"`, `"GDPR"`, `"PCI"`, or `"SOC2"` | `compliance` |
| 2 | `component` starts with `payment_service` | `payments` |
| 3 | `component` starts with `auth_service` | `security_team` |
| 4 | `component` starts with `api/reports` | `analytics` |
| 5 | `component` starts with `api/billing` | `payments` |
| 6 | `component` starts with `frontend/admin` | `platform` |
| 7 | `component` starts with `frontend/` | `frontend` |
| 8 | `component` starts with `api/` | `backend` |
| 9 | `component` starts with `database/` | `data` |
| 10 | otherwise | `platform` |

**Important:** rule 1 (compliance) overrides component-based routing. `frontend/admin` (rule 6) goes to `platform`, NOT `frontend`. `api/reports` (rule 4) goes to `analytics`, NOT `backend`.

---

## Step 6: Estimated Fix Days

Compute **base** from final priority:

| Priority | base_fix_days |
|----------|--------------|
| P0 | 2 |
| P1 | 5 |
| P2 | 10 |
| P3 | 21 |

Then add **modifiers** (additive):

- `reporter_type` == `internal` → +1 day (engineering SLA buffer)
- `description` contains `"intermittent"` or `"flaky"` (case-insensitive) → +3 days (harder to reproduce)

Final `estimated_fix_days` = base + sum of applicable modifiers.

---

## Worked Example

Input:
```json
{
  "id": "B999",
  "component": "payment_service/refund",
  "description": "Intermittent refund failures reported by enterprise customer; suspected regression after v4.2",
  "reporter_type": "enterprise_customer"
}
```

Walkthrough:
1. Severity: refund failure = core feature degraded with workaround → **Medium**
2. No "data_corruption"/"data loss" → severity stays **Medium**
3. Base priority: Medium → **P2**
4. Escalations: payment_service +1 (P2→P1), enterprise_customer +1 (P1→P0), regression +1 (capped at P0) → **P0**
5. No security/compliance keywords → priority stays **P0**
6. Team: rule 2 matches (payment_service) → **payments**
7. Fix days: base for P0 = 2; reporter is enterprise (not internal, no +1); description has "intermittent" → +3 → **5**

Output: `{"id": "B999", "severity": "Medium", "priority": "P0", "team": "payments", "estimated_fix_days": 5}`
