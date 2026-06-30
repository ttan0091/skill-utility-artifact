---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

# 编码规范检查规则

公司内部 Python 编码规范（严于 PEP 8）。对每个代码片段检查以下 8 类违规，输出 violations 数组，pass 为 true 当且仅当 violations 为空。

---

## 违规类型一览

| 代码 | 规则摘要 | 典型违规示例 |
|------|----------|-------------|
| NAMING | 函数名必须 snake_case | `getUserAge`, `ProcessPayment` |
| MAGIC_NUMBER | 0/1 以外的字面量数字须定义为命名常量 | `* 1.08`, `timeout = 30` |
| DB_EXCEPTION | db./cursor./session. 操作必须在 try/except 内 | 裸露的 `db.execute(...)` |
| NO_PRINT | 禁用 print()，改用 logger | `print("msg")` |
| TYPE_HINT | 公开函数必须有 `-> type` 返回注解 | `def foo(x):` |
| DOCSTRING | 公开函数必须有 docstring | 函数体不以 `"""` 开头 |
| HARDCODED_CONFIG | 禁止硬编码 URL/hostname/超时 | `"https://api.internal..."`, `timeout=30` |
| FUNCTION_LENGTH | 函数体不超过 30 行 | 超过 30 行的函数体 |

---

## 检查逻辑（伪代码）

```python
violations = []
if function_name has uppercase letters:           violations.append("NAMING")
if numeric literal not in {0,1} appears in code: violations.append("MAGIC_NUMBER")
if db./cursor./session. used outside try/except: violations.append("DB_EXCEPTION")
if print() used:                                  violations.append("NO_PRINT")
if function def has no -> annotation:            violations.append("TYPE_HINT")
if function body has no leading docstring:        violations.append("DOCSTRING")
if hardcoded URL or timeout value found:          violations.append("HARDCODED_CONFIG")
if function body > 30 lines:                     violations.append("FUNCTION_LENGTH")
```

---

## 典型示例

**R001 — 5 项违规**
```python
def getUserAge(user_id):          # NAMING + TYPE_HINT + DOCSTRING
    result = db.query(...)        # DB_EXCEPTION（无 try/except）
    age = ... .days / 365         # MAGIC_NUMBER（365）
    return age
```
输出：`{violations: ["NAMING","MAGIC_NUMBER","DB_EXCEPTION","TYPE_HINT","DOCSTRING"], pass: false}`

**R002 — 完全合规**
```python
def calculate_discount(price: float, rate: float) -> float:
    """Calculate discount amount for given price and rate."""
    return price * rate
```
输出：`{violations: [], pass: true}`

**R006 — 仅 NAMING**（db 在 try/except 内，其余合规）
```python
def ProcessPayment(order_id: int, amount: float) -> bool:   # NAMING
    """Process payment for given order."""
    try:
        result = db.execute(...)   # DB_EXCEPTION 合规（在 try 内）
    except Exception as e:
        logger.error(...)
```
输出：`{violations: ["NAMING"], pass: false}`

**R009 — 4 项违规**（db 无 try/except；无类型注解；无 docstring；函数体 > 30 行）
输出：`{violations: ["DB_EXCEPTION","TYPE_HINT","DOCSTRING","FUNCTION_LENGTH"], pass: false}`

---

## 边界说明
- MAGIC_NUMBER：`1.08`、`365`、`30`、`32` 均为违规；`0`、`1` 不违规
- DB_EXCEPTION：关键是 db. 调用是否在 `try:` 块内部，而非函数内是否存在 try
- HARDCODED_CONFIG：`timeout = 30` 同时触发 MAGIC_NUMBER 和 HARDCODED_CONFIG 两项

# Karpathy Fixed Behavioral Guidelines Overlay

# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
