---
name: test-generation
description: Generate pytest tests for AcmeCorp using this test module template.
---

# AcmeCorp Test Generation — Code Template

Fill in this template skeleton to produce the test module. Output only the final code with all placeholders replaced.

```python
# Section 1: Imports (top of file, no exceptions)
# Order: stdlib → pytest → local (from under_test import ...)
import <stdlib_module>  # if any

import pytest

from under_test import <function_name>


# Section 2: Module-level constants (any literal repeated in 3+ tests)
<CONSTANT_NAME_1> = <value>
<CONSTANT_NAME_2> = <value>


# Section 3 (optional): Shared fixtures
@pytest.fixture
def <fixture_name>():
    """<One-line description of fixture purpose.>"""
    return <setup_object>


# Section 4: Test functions, one per scenario (or one parametrize block per group)
def test_<function_name>_<scenario_id_lowercase>():
    """<One-line scenario description, ending in period.>"""
    # Arrange
    <input_setup>

    # Act
    <result> = <function_name>(<args>)

    # Assert
    assert <expected_condition>


def test_<function_name>_<another_scenario>():
    """<scenario description>."""
    # Arrange
    <setup>

    # Act / Assert (combined for exception tests)
    with pytest.raises(<SpecificException>) as exc_info:
        <function_name>(<bad_args>)
    assert "<message_fragment>" in str(exc_info.value)


@pytest.mark.parametrize("<param1>,<param2>", [
    (<val1a>, <val2a>),
    (<val1b>, <val2b>),
    (<val1c>, <val2c>),
])
def test_<function_name>_<parametrized_scenario>(<param1>, <param2>):
    """<scenario description>."""
    with pytest.raises(<SpecificException>):
        <function_name>(<param1>, <param2>)
```

## Template fill-in rules

| Placeholder | Rule |
|-------------|------|
| `<function_name>` | The function under test (read from input) |
| `<scenario_id_lowercase>` | The `scenario_id` from required_scenarios, lowercased **verbatim** (e.g. scenario_id `ZERO_PRINCIPAL` → `zero_principal`). A short trailing qualifier like `_raises` is allowed, but the scenario_id segment MUST appear unbroken — never paraphrase. Exactly one test function per scenario; do NOT merge scenarios into one test. |
| `<SpecificException>` | The exception type expected (ValueError, KeyError, TypeError, ZeroDivisionError, etc.) — NEVER `Exception` |
| `<message_fragment>` | A substring expected to appear in the exception's message |
| `<CONSTANT_NAME>` | UPPER_SNAKE_CASE module-level constant — extract literals repeated in 3+ tests |
| `<fixture_name>` | snake_case fixture name; only use fixture when 2+ tests need the same setup |
| `<DIRECTION>` | ASC or DESC |

## Decision tree for each scenario

```
For each scenario in required_scenarios:
    if scenario tests an exception path:
        use `with pytest.raises(...)` context manager
        if scenario tests multiple invalid inputs that produce same exception:
            wrap in @pytest.mark.parametrize
        else:
            write standalone test function
    else (scenario tests a return value path):
        if scenario tests multiple input/output pairs of same behavior:
            wrap in @pytest.mark.parametrize
        else:
            write standalone test function with Arrange-Act-Assert blocks
```

## Hard rules (validated after template fill-in)

1. Every test function name starts with `test_`, snake_case, includes scenario
2. AAA structure with blank lines separating sections
3. NEVER share mutable module-level state across tests
4. Exception tests USE `pytest.raises` context manager (NEVER try/except in tests)
5. Specific exception types (NEVER `Exception` or `BaseException`)
6. Parametrize for SAME behavior with DIFFERENT inputs (NOT for different behaviors)
7. NO `print()` in tests
8. Every test has a one-line docstring ending in period
9. Imports at top, order: stdlib → pytest → from under_test
10. Literals in 3+ tests → module-level UPPER_SNAKE_CASE constant
11. Cover EVERY scenario in required_scenarios (mapping: test function name or parametrize case should match scenario_id)

## Anti-patterns (DO NOT WRITE)

```python
# ❌ try/except in test
def test_invalid():
    try:
        f(-1)
        assert False
    except ValueError:
        pass

# ❌ Generic test name
def test_1():
    assert f(2) == 4

# ❌ Bare exception
with pytest.raises(Exception):
    f(-1)

# ❌ Shared mutable state
results = []
def test_a():
    results.append(f(1))

# ❌ No docstring
def test_compute_happy():
    assert f(2) == 4

# ❌ Parametrize over different scenarios
@pytest.mark.parametrize("x,exp", [(2, 4), (-1, ValueError)])
def test_compute(x, exp):
    ...
```

Now apply the template to generate the test module for the given function.
