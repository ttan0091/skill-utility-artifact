---
name: test-generation
description: Generate pytest unit tests for AcmeCorp following our testing conventions, with examples and a template.
---

# AcmeCorp Test Generation Guide (Hybrid)

This skill combines our testing philosophy, an exhaustive rules table, reference examples, a test template, and anti-pattern callouts. Read all sections before generating.

## Philosophy

A unit test is evidence. When it passes, the reader knows what was verified. When it fails, the reader knows which scenario broke and why. Tests at AcmeCorp serve as documentation of the function's contract — they must be readable, independent, and explicit about what's being checked.

Coverage of required scenarios takes precedence over test count. A suite that covers every scenario once is better than fifty redundant happy-path tests.

## Rules Reference

| Rule ID | Requirement |
|---------|-------------|
| RULE_TEST_NAMING | `test_<function>_<scenario_id_lowercase>` snake_case. The `<scenario_id_lowercase>` segment MUST be the `scenario_id` from `required_scenarios`, lowercased verbatim (e.g. scenario_id `HAPPY_PATH` → test name `test_<func>_happy_path`). Never `test_1`, `test_basic`, or invented descriptions. Traceability between test and scenario is non-negotiable. |
| RULE_AAA_PATTERN | Arrange-Act-Assert with blank line separators |
| RULE_NO_TEST_INTERDEPENDENCE | Tests independent; never share mutable module/class state |
| RULE_EXCEPTION_TESTING | `with pytest.raises(SpecificException) as exc_info:` + message assertion when feasible; NEVER try/except |
| RULE_PARAMETRIZE_SIMILAR | Same behavior + different inputs → @pytest.mark.parametrize; different behaviors → separate tests |
| RULE_NO_PRINT_IN_TESTS | NEVER `print()` in test code |
| RULE_DOCSTRING_TESTS | One-line docstring per test (or parametrize block), ending in period |
| RULE_IMPORTS | All imports at top: stdlib → pytest → from under_test; no `import *` |
| RULE_NO_MAGIC_NUMBERS_REPEATED | Literal in 3+ tests → module-level UPPER_SNAKE_CASE constant |

## Test Module Template

```python
import pytest

from under_test import <function_name>

<MODULE_CONSTANT> = <value>


def test_<function_name>_<scenario_id_lowercase>():
    """<Scenario description.>"""
    # ↑ <scenario_id_lowercase> = the scenario_id from required_scenarios,
    #   lowercased verbatim. Use it exactly; do not paraphrase.
    # Arrange
    <inputs>

    # Act
    <result> = <function_name>(<args>)

    # Assert
    assert <condition>


@pytest.mark.parametrize("<param>", [<v1>, <v2>, <v3>])
def test_<function_name>_<grouped_scenario>(<param>):
    """<Group description.>"""
    with pytest.raises(<SpecificException>) as exc_info:
        <function_name>(<param>)
    assert "<msg>" in str(exc_info.value)
```

## Reference Examples

### Example A: Mixed happy path + parametrized errors

```python
import pytest

from under_test import calculate_late_fee

STANDARD_AMOUNT = 1000.0
PRECISION = 1e-6


def test_calculate_late_fee_happy_path():
    """Standard 30-day overdue invoice yields 1.5% fee."""
    fee = calculate_late_fee(STANDARD_AMOUNT, 30)
    assert abs(fee - 15.0) < PRECISION


def test_calculate_late_fee_not_overdue():
    """Zero days overdue returns zero fee."""
    fee = calculate_late_fee(STANDARD_AMOUNT, 0)
    assert fee == 0.0


@pytest.mark.parametrize("amount", [-100.0, 0.0])
def test_calculate_late_fee_invalid_amount_raises(amount):
    """Non-positive invoice amounts raise ValueError."""
    with pytest.raises(ValueError) as exc_info:
        calculate_late_fee(amount, 30)
    assert "invoice_amount" in str(exc_info.value)
```

### Example B: Fixture for shared setup

```python
import pytest

from under_test import filter_active_users


@pytest.fixture
def sample_users():
    """Provide a list of users with mixed active flags and ages."""
    return [
        {"name": "Alice", "active": True, "age": 30},
        {"name": "Bob", "active": False, "age": 25},
        {"name": "Carol", "active": True, "age": 17},
    ]


def test_filter_active_users_happy_path(sample_users):
    """Filters active adults from a mixed list."""
    result = filter_active_users(sample_users, 18)
    assert {u["name"] for u in result} == {"Alice"}


def test_filter_active_users_negative_min_age_raises(sample_users):
    """Negative min_age raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        filter_active_users(sample_users, -1)
    assert "min_age" in str(exc_info.value)
```

## Anti-Patterns (DO NOT WRITE)

```python
# ❌ try/except in test (verbose, error-prone)
def test_invalid():
    try:
        f(-1)
        assert False
    except ValueError:
        pass

# ❌ Generic test name
def test_1():
    assert f(2) == 4

# ❌ Bare Exception
with pytest.raises(Exception):
    f(-1)

# ❌ Shared mutable state across tests
collected = []
def test_a():
    collected.append(f(1))
def test_b():
    assert len(collected) == 1  # depends on test_a

# ❌ No docstring
def test_compute_happy():
    assert f(2) == 4

# ❌ Parametrize over different behaviors (happy + error)
@pytest.mark.parametrize("x,exp", [(2, 4), (-1, ValueError)])
def test_compute(x, exp):
    ...

# ❌ print() for debugging
def test_x():
    print("debug")
    assert f(1) == 1
```

## Process

1. Read the `function_code` to understand inputs, outputs, side effects, exceptions
2. Read `required_scenarios` — each scenario must be covered
3. Group scenarios:
   - Same behavior, different inputs → one parametrize block
   - Different behavior → separate test functions
4. For each test:
   - **Test name MUST include the scenario_id verbatim (lowercased)** — pattern `test_<function_name>_<scenario_id_lower>`. Example: scenario_id `ZERO_PRINCIPAL` → `test_calculate_compound_interest_zero_principal`. You may append a short trailing qualifier (e.g. `..._raises`) but the scenario_id segment MUST appear unbroken — never invent alternative descriptions like `..._standard_monthly_compounding` for `HAPPY_PATH`.
   - Write one-line docstring
   - Use AAA structure (or `pytest.raises` for exceptions)
5. Identify repeated literals (3+ uses) → extract as module-level constants
6. Identify shared setup → use `@pytest.fixture`
7. Place imports at top in proper order
8. Re-verify: every `required_scenario` covered? Every test has docstring? Every exception uses `pytest.raises`?

## Output Format

Output ONLY the test module code — no markdown fences, no commentary.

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
