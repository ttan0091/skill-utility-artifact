---
name: code-generation
description: Generate Python functions for AcmeCorp following our internal coding conventions, with reference examples and a structural template.
---

# AcmeCorp Code Generation Guide (Hybrid)

This skill combines our coding philosophy, an exhaustive checklist, reference examples, a code template, and anti-pattern callouts. Read all sections before generating.

## Philosophy

At AcmeCorp, generated code must look identical to code written by our most disciplined engineers. The conventions below are not aesthetic preferences — they are guardrails against the categories of bugs and confusion we've encountered repeatedly in production. Follow them all.

## Rules Reference

| Rule | Requirement |
|------|-------------|
| RULE_NAMING | Function/variable: `snake_case`; constants: `UPPER_SNAKE_CASE`; booleans prefixed `is_`/`has_`/`should_`/`can_` |
| RULE_DOCSTRING | Public functions: Google-style docstring with one-line summary (ending in period), then Args/Returns/Raises sections |
| RULE_TYPE_HINTS | All params + return typed; `Optional[X]` (not `X \| None`); `list[T]`/`dict[K, V]` (PEP 585) |
| RULE_LOGGING | No `print()` — use module-level `logger.info/debug/warning/error()` |
| RULE_EXCEPTION | No bare `Exception` raise; no bare `except:`/`except Exception:`; always specific type with message |
| RULE_MAGIC_NUMBERS | Numeric literals other than 0, 1, -1, 2 must be named constants; repeated string sentinels must be named constants |
| RULE_INPUT_VALIDATION | Validate inputs at function entry; raise `ValueError` with descriptive message on failure |
| RULE_NO_MUTABLE_DEFAULTS | Never `[]`, `{}`, `set()` as defaults; use `None` and initialize inside body |
| RULE_FUNCTIONAL_CORRECTNESS | Implementation MUST satisfy every entry in the input's `examples` array — normal entries: return value equals `output` (floats within `1e-6` tolerance); entries with `raises` field: must raise the named exception type |

## Code Template

```python
# Constants section
<CONSTANT_NAME> = <value>

def <function_name>(<param>: <type>, <param>: <type> = None) -> <return_type>:
    """<Summary ending in period.>

    Args:
        <param>: <description>.

    Returns:
        <description>.

    Raises:
        ValueError: <when raised>.
    """
    # Validation
    if not <condition>:
        raise ValueError("<message naming the param and constraint>")

    # Initialize mutable defaults
    if <param> is None:
        <param> = <empty mutable>

    # Logic using named constants
    <result> = <expression>

    return <result>
```

## Reference Examples

### Example A: Numeric with validation

```python
PERCENTAGE_DIVISOR = 100

def calculate_discount(price: float, discount_percent: float) -> float:
    """Compute the discount amount for a given price and percentage.

    Args:
        price: Original price (must be non-negative).
        discount_percent: Discount as percentage (0-100 inclusive).

    Returns:
        Discount amount.

    Raises:
        ValueError: If price is negative or discount_percent is outside [0, 100].
    """
    if price < 0:
        raise ValueError("price must be non-negative")
    if discount_percent < 0 or discount_percent > PERCENTAGE_DIVISOR:
        raise ValueError("discount_percent must be between 0 and 100")
    return price * discount_percent / PERCENTAGE_DIVISOR
```

### Example B: Boolean with `is_` prefix

```python
MIN_USERNAME_LEN = 3
MAX_USERNAME_LEN = 20

def is_valid_username(username: str) -> bool:
    """Check whether a username meets length and character requirements.

    Args:
        username: Candidate username string.

    Returns:
        True if username is between MIN/MAX length and alphanumeric, False otherwise.

    Raises:
        ValueError: If username is not a string.
    """
    if not isinstance(username, str):
        raise ValueError("username must be a string")
    if len(username) < MIN_USERNAME_LEN or len(username) > MAX_USERNAME_LEN:
        return False
    return username.isalnum()
```

### Example C: Optional return + None default for list

```python
from typing import Optional

DEFAULT_TAG = "untagged"

def label_records(records: list[dict], default_tag: Optional[str] = None) -> list[dict]:
    """Add a tag field to each record using default_tag if not already tagged.

    Args:
        records: List of record dictionaries.
        default_tag: Tag value for records missing a 'tag' key.

    Returns:
        List of records with 'tag' field populated.

    Raises:
        ValueError: If records is None.
    """
    if records is None:
        raise ValueError("records must not be None")
    if default_tag is None:
        default_tag = DEFAULT_TAG
    return [{**r, "tag": r.get("tag", default_tag)} for r in records]
```

## Anti-Patterns (DO NOT WRITE)

```python
# ❌ Magic number in expression
def calc(x): return x * 0.08

# ❌ Bare except
try: ...
except: pass

# ❌ Print instead of logger
def f(x):
    print(x)

# ❌ Mutable default
def f(items=[]): ...

# ❌ camelCase locals
def f():
    userName = "alice"

# ❌ Missing docstring on public function
def calculate_total(x: float) -> float:
    return x * 1.08

# ❌ Bare Exception raise
raise Exception("something failed")

# ❌ X | None syntax instead of Optional
def f(x: int | None) -> int: ...
```

## Process

1. Read the function `signature` and use it exactly
2. Read `description` carefully — note all validation requirements and edge cases
3. Read all `examples` — your implementation must satisfy each one (including `raises` cases)
4. Identify which numeric/string literals you need → declare as constants at top
5. Write the function body following the template
6. Mentally execute each example to verify your code produces the expected output

## Output Format

Output ONLY the function code (with any module-level constants needed). No markdown fences, no explanatory text, no test code.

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
