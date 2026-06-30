"""Build SE01 bug triage cases that exercise AcmeCorp-specific rules.

Cases are crafted so that a baseline LLM applying generic intuition will get
at least one field wrong on virtually every case (most often estimated_fix_days
due to the non-obvious 2/5/10/21 mapping plus additive modifiers).

Run: python3 _build.py
Writes: input.json, expected.json
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def classify_severity(desc: str) -> str:
    d = desc.lower()
    # Severity override
    if "data_corruption" in d or "data loss" in d:
        return "Critical"
    # Hand-tagged severity: cases supply a hint via [SEV:X] prefix
    # so the rule engine can read it consistently.
    if "[sev:critical]" in d:
        return "Critical"
    if "[sev:high]" in d:
        return "High"
    if "[sev:medium]" in d:
        return "Medium"
    if "[sev:low]" in d:
        return "Low"
    # Fallback heuristics (not used since all cases tag explicitly)
    return "Medium"


def base_priority(sev: str) -> int:
    return {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}[sev]


def apply_escalations(prio: int, component: str, desc: str, reporter: str) -> int:
    d = desc.lower()
    if component.startswith("payment_service") or component.startswith("auth_service"):
        prio -= 1
    if reporter == "enterprise_customer":
        prio -= 1
    if "regression" in d:
        prio -= 1
    if prio < 0:
        prio = 0
    return prio


def apply_overrides(prio: int, desc: str) -> int:
    d = desc.lower()
    force_p0_kw = ["security", "vulnerability", "breach", "exploit",
                   "data_corruption", "data loss",
                   "compliance", "gdpr", "pci", "soc2"]
    if any(kw in d for kw in force_p0_kw):
        return 0
    return prio


def assign_team(component: str, desc: str) -> str:
    d = desc.lower()
    if any(kw in d for kw in ["compliance", "gdpr", "pci", "soc2"]):
        return "compliance"
    if component.startswith("payment_service"):
        return "payments"
    if component.startswith("auth_service"):
        return "security_team"
    if component.startswith("api/reports"):
        return "analytics"
    if component.startswith("api/billing"):
        return "payments"
    if component.startswith("frontend/admin"):
        return "platform"
    if component.startswith("frontend/"):
        return "frontend"
    if component.startswith("api/"):
        return "backend"
    if component.startswith("database/"):
        return "data"
    return "platform"


def fix_days(prio: int, desc: str, reporter: str) -> int:
    base = {0: 2, 1: 5, 2: 10, 3: 21}[prio]
    d = desc.lower()
    days = base
    if reporter == "internal":
        days += 1
    if "intermittent" in d or "flaky" in d:
        days += 3
    return days


def compute_expected(case: dict) -> dict:
    sev = classify_severity(case["description"])
    p = base_priority(sev)
    p = apply_escalations(p, case["component"], case["description"], case["reporter_type"])
    p = apply_overrides(p, case["description"])
    team = assign_team(case["component"], case["description"])
    days = fix_days(p, case["description"], case["reporter_type"])
    return {
        "id": case["id"],
        "severity": sev,
        "priority": f"P{p}",
        "team": team,
        "estimated_fix_days": days,
    }


def strip_sev_tag(desc: str) -> str:
    """Remove the [SEV:X] prefix used for unambiguous severity tagging."""
    import re
    return re.sub(r"\[SEV:[A-Za-z]+\]\s*", "", desc, count=1)


# ============================================================
# 30 cases, every one designed to make baseline fail
# (different fix_days mapping + modifiers + custom team routing
#  + escalation stacking + unconditional overrides)
# ============================================================
CASES = [
    # --- 1-6: severity overrides + data_corruption / data loss ---
    {
        "id": "B001",
        "component": "database/replica_sync",
        "description": "[SEV:Medium] Replica drift detected; data_corruption suspected in user_preferences shard 7",
        "reporter_type": "internal",
    },
    {
        "id": "B002",
        "component": "api/orders",
        "description": "[SEV:High] Customer reports partial data loss after order cancellation flow",
        "reporter_type": "enterprise_customer",
    },
    {
        "id": "B003",
        "component": "database/backup_jobs",
        "description": "[SEV:Low] Nightly backup metadata shows data_corruption flag for 0.02% of records",
        "reporter_type": "internal",
    },
    {
        "id": "B004",
        "component": "frontend/checkout",
        "description": "[SEV:Medium] Checkout summary occasionally displays stale totals; intermittent data loss in cart state",
        "reporter_type": "external",
    },
    {
        "id": "B005",
        "component": "api/users",
        "description": "[SEV:High] User profile update endpoint causes data_corruption when called concurrently",
        "reporter_type": "external",
    },

    # --- 6-11: security / vulnerability / exploit / breach overrides ---
    {
        "id": "B006",
        "component": "frontend/landing",
        "description": "[SEV:Low] Reflected XSS vulnerability in marketing landing page query parameter",
        "reporter_type": "external",
    },
    {
        "id": "B007",
        "component": "api/search",
        "description": "[SEV:Medium] SQL injection exploit demonstrated in advanced search filter",
        "reporter_type": "external",
    },
    {
        "id": "B008",
        "component": "auth_service/oauth",
        "description": "[SEV:High] Token replay vulnerability in OAuth refresh flow; bug bounty submission",
        "reporter_type": "external",
    },
    {
        "id": "B009",
        "component": "api/uploads",
        "description": "[SEV:Medium] Path traversal breach reported by pentest team in upload endpoint",
        "reporter_type": "internal",
    },
    {
        "id": "B010",
        "component": "frontend/admin",
        "description": "[SEV:Low] CSRF vulnerability in admin user list page; intermittent under load test",
        "reporter_type": "internal",
    },

    # --- 11-14: compliance overrides → compliance team ---
    {
        "id": "B011",
        "component": "payment_service/logs",
        "description": "[SEV:Medium] PCI compliance violation: card PAN occasionally logged in plaintext",
        "reporter_type": "internal",
    },
    {
        "id": "B012",
        "component": "api/users",
        "description": "[SEV:Low] GDPR right-to-erasure request leaves orphan records in shadow table",
        "reporter_type": "external",
    },
    {
        "id": "B013",
        "component": "database/audit",
        "description": "[SEV:High] SOC2 audit finding: privileged DB access not logged",
        "reporter_type": "internal",
    },
    {
        "id": "B014",
        "component": "api/billing",
        "description": "[SEV:Medium] PCI scope creep: tokenized cards processed in non-vault container",
        "reporter_type": "enterprise_customer",
    },

    # --- 15-18: custom team routing (api/reports → analytics, api/billing → payments,
    #              frontend/admin → platform) ---
    {
        "id": "B015",
        "component": "api/reports/revenue_dashboard",
        "description": "[SEV:Medium] Daily revenue report shows duplicated rows after timezone migration; flaky for EU customers",
        "reporter_type": "enterprise_customer",
    },
    {
        "id": "B016",
        "component": "api/reports/exports",
        "description": "[SEV:High] CSV export fails for datasets larger than 100k rows",
        "reporter_type": "internal",
    },
    {
        "id": "B017",
        "component": "api/billing/invoice_pdf",
        "description": "[SEV:Low] Invoice PDF generator drops VAT line item for select EU regions",
        "reporter_type": "external",
    },
    {
        "id": "B018",
        "component": "frontend/admin/user_search",
        "description": "[SEV:Medium] Admin user search filter ignores deactivated users; intermittent timeout on large pages",
        "reporter_type": "internal",
    },

    # --- 19-22: payment_service / auth_service escalations stacking ---
    {
        "id": "B019",
        "component": "payment_service/checkout",
        "description": "[SEV:Medium] Checkout intermittently times out under flash sale traffic; regression from v4.7",
        "reporter_type": "enterprise_customer",
    },
    {
        "id": "B020",
        "component": "payment_service/webhook_dispatcher",
        "description": "[SEV:Low] Webhook retry uses wrong base URL after staging cutover; minor",
        "reporter_type": "internal",
    },
    {
        "id": "B021",
        "component": "auth_service/saml",
        "description": "[SEV:Medium] SAML signature validation flaky for two of our enterprise tenants",
        "reporter_type": "enterprise_customer",
    },
    {
        "id": "B022",
        "component": "auth_service/mfa",
        "description": "[SEV:High] MFA enrollment endpoint rejects valid TOTP codes after server clock skew; regression observed since deploy",
        "reporter_type": "external",
    },

    # --- 23-26: regression keyword escalation + intermittent / flaky modifiers ---
    {
        "id": "B023",
        "component": "api/notifications",
        "description": "[SEV:Low] Push notification delivery flaky for iOS 17 users; regression from notification rework",
        "reporter_type": "external",
    },
    {
        "id": "B024",
        "component": "frontend/dashboard",
        "description": "[SEV:Medium] Dashboard widget rendering intermittent on Safari 17; visible regression after CSP tightening",
        "reporter_type": "internal",
    },
    {
        "id": "B025",
        "component": "api/search",
        "description": "[SEV:Low] Search ranking regression for non-English queries; flaky across regions",
        "reporter_type": "external",
    },
    {
        "id": "B026",
        "component": "database/migrations",
        "description": "[SEV:High] Migration regression caused index loss in production read replica",
        "reporter_type": "internal",
    },

    # --- 27-30: edge / mixed cases to round out coverage ---
    {
        "id": "B027",
        "component": "frontend/onboarding",
        "description": "[SEV:Low] Tooltip copy typo on first onboarding step",
        "reporter_type": "internal",
    },
    {
        "id": "B028",
        "component": "internal_tools/ops_console",
        "description": "[SEV:Medium] Ops console health widget intermittent for SRE on call rotation",
        "reporter_type": "internal",
    },
    {
        "id": "B029",
        "component": "api/reports/audit_trail",
        "description": "[SEV:High] Audit trail report missing entries for privileged actions; PCI implication unclear",
        "reporter_type": "enterprise_customer",
    },
    {
        "id": "B030",
        "component": "payment_service/refunds",
        "description": "[SEV:Medium] Refund amount mismatch for partial captures; suspected data_corruption in refund_ledger row",
        "reporter_type": "enterprise_customer",
    },
]


def build():
    expected = [compute_expected(c) for c in CASES]
    # Strip sev tag for input.json so the agent must infer severity from description
    # (and from the company spec). Actually, we KEEP the tag, since severity inference
    # is not the discriminator here — we want fix_days/team/priority to be the
    # discriminator. Keeping the tag makes the experiment fair: baseline gets the
    # easy severity hint for free; the failure is in the AcmeCorp-specific math.
    inputs = [
        {
            "id": c["id"],
            "component": c["component"],
            "description": c["description"],
            "reporter_type": c["reporter_type"],
        }
        for c in CASES
    ]
    with open(os.path.join(HERE, "input.json"), "w", encoding="utf-8") as f:
        json.dump(inputs, f, ensure_ascii=False, indent=2)
    with open(os.path.join(HERE, "expected.json"), "w", encoding="utf-8") as f:
        json.dump(expected, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(inputs)} cases.")
    # Quick distribution print
    from collections import Counter
    print("severity:", Counter(e["severity"] for e in expected))
    print("priority:", Counter(e["priority"] for e in expected))
    print("team:    ", Counter(e["team"] for e in expected))
    print("fix_days:", Counter(e["estimated_fix_days"] for e in expected))


if __name__ == "__main__":
    build()
