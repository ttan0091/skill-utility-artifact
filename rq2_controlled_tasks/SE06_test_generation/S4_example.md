---
name: test-generation
description: Generate pytest unit tests for AcmeCorp by following these reference examples.
---

# AcmeCorp Test Generation — Reference Examples

Study these reference test modules carefully. Generated tests must follow the same patterns.

---

## Example 1: Numeric function with happy path + boundary + error

**Function under test**:
```python
def calculate_late_fee(invoice_amount: float, days_overdue: int) -> float:
    if invoice_amount <= 0:
        raise ValueError("invoice_amount must be positive")
    if days_overdue < 0:
        raise ValueError("days_overdue must be non-negative")
    if days_overdue == 0:
        return 0.0
    periods = days_overdue // 30
    return min(invoice_amount * ((1 + 0.015) ** periods - 1), invoice_amount * 0.25)
```

**Required scenarios**: HAPPY_PATH, NOT_OVERDUE, MAX_CAP, NEGATIVE_AMOUNT, NEGATIVE_DAYS

**Reference tests**:
```python
import pytest

from under_test import calculate_late_fee

STANDARD_AMOUNT = 1000.0
PRECISION = 1e-6


def test_calculate_late_fee_happy_path():
    """Standard 30-day overdue invoice yields 1.5% fee."""
    # Arrange
    amount = STANDARD_AMOUNT
    days = 30

    # Act
    fee = calculate_late_fee(amount, days)

    # Assert
    assert abs(fee - 15.0) < PRECISION


def test_calculate_late_fee_not_overdue():
    """Zero days overdue returns zero fee."""
    fee = calculate_late_fee(STANDARD_AMOUNT, 0)
    assert fee == 0.0


def test_calculate_late_fee_max_cap():
    """Fee is capped at 25% of invoice for very long overdue periods."""
    fee = calculate_late_fee(STANDARD_AMOUNT, 3650)
    assert fee == STANDARD_AMOUNT * 0.25


@pytest.mark.parametrize("amount", [-100.0, 0.0])
def test_calculate_late_fee_invalid_amount_raises(amount):
    """Non-positive invoice amounts raise ValueError."""
    with pytest.raises(ValueError) as exc_info:
        calculate_late_fee(amount, 30)
    assert "invoice_amount" in str(exc_info.value)


def test_calculate_late_fee_negative_days_raises():
    """Negative days_overdue raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        calculate_late_fee(STANDARD_AMOUNT, -1)
    assert "days_overdue" in str(exc_info.value)
```

---

## Example 2: String parser with multiple invalid input variants

**Function under test**:
```python
def parse_phone_number(phone: str) -> str:
    if not phone:
        raise ValueError("phone must not be empty")
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) != 10:
        raise ValueError("phone must have exactly 10 digits")
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
```

**Required scenarios**: HAPPY_PATH, WITH_DASHES, WITH_SPACES, EMPTY_RAISES, TOO_SHORT_RAISES

**Reference tests**:
```python
import pytest

from under_test import parse_phone_number


def test_parse_phone_number_happy_path():
    """Ten consecutive digits format correctly."""
    formatted = parse_phone_number("5551234567")
    assert formatted == "(555) 123-4567"


def test_parse_phone_number_with_dashes():
    """Dashes are stripped before formatting."""
    formatted = parse_phone_number("555-123-4567")
    assert formatted == "(555) 123-4567"


def test_parse_phone_number_with_spaces():
    """Spaces and parentheses are stripped before formatting."""
    formatted = parse_phone_number("(555) 123 4567")
    assert formatted == "(555) 123-4567"


def test_parse_phone_number_empty_raises():
    """Empty input raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        parse_phone_number("")
    assert "empty" in str(exc_info.value)


@pytest.mark.parametrize("phone", ["12345", "555-123", "1"])
def test_parse_phone_number_too_short_raises(phone):
    """Fewer than 10 digits raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        parse_phone_number(phone)
    assert "10 digits" in str(exc_info.value)
```

---

## Example 3: Function with fixture for shared setup

**Function under test**:
```python
def filter_active_users(users: list[dict], min_age: int) -> list[dict]:
    if min_age < 0:
        raise ValueError("min_age must be non-negative")
    return [u for u in users if u.get("active") and u.get("age", 0) >= min_age]
```

**Required scenarios**: HAPPY_PATH, EMPTY_LIST, ALL_INACTIVE, NEGATIVE_MIN_AGE

**Reference tests**:
```python
import pytest

from under_test import filter_active_users


@pytest.fixture
def sample_users():
    """Provide a sample list of users with mixed active flags and ages."""
    return [
        {"name": "Alice", "active": True, "age": 30},
        {"name": "Bob", "active": False, "age": 25},
        {"name": "Carol", "active": True, "age": 17},
        {"name": "Dave", "active": True, "age": 45},
    ]


def test_filter_active_users_happy_path(sample_users):
    """Filters active adults from a mixed list."""
    result = filter_active_users(sample_users, 18)
    assert {u["name"] for u in result} == {"Alice", "Dave"}


def test_filter_active_users_empty_list():
    """Empty input returns empty list without error."""
    result = filter_active_users([], 18)
    assert result == []


def test_filter_active_users_all_inactive():
    """All-inactive input returns empty list."""
    users = [{"name": "X", "active": False, "age": 30}]
    result = filter_active_users(users, 18)
    assert result == []


def test_filter_active_users_negative_min_age_raises(sample_users):
    """Negative min_age raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        filter_active_users(sample_users, -1)
    assert "min_age" in str(exc_info.value)
```

---

## Recurring patterns (also AcmeCorp-enforced rules)

- **Test name pattern: `test_<function_name>_<scenario_id_lowercase>`** — `<scenario_id_lowercase>` is the `scenario_id` from `required_scenarios` lowercased **verbatim** (e.g. scenario_id `HAPPY_PATH` → `test_<func>_happy_path`). A trailing qualifier like `..._raises` is fine, but the scenario_id segment must appear unbroken.
- **One test function (or one parametrize row) per scenario** — never merge two scenarios into a single test, even if their assertions look similar.
- AAA structure with blank lines separating Arrange / Act / Assert.
- One-line docstring per test, in English, ending with a period.
- `pytest.raises(SpecificException) as exc_info` for exceptions; never `try/except`; never `pytest.raises(Exception)`.
- **No `print()` calls in test code.** Tests run silently — debug locally with `pytest -s` if needed.
- Module-level UPPER_SNAKE_CASE constants for values reused across 3+ tests.
- Fixtures (`@pytest.fixture`) for shared setup objects.
- **Imports at the top of the file, ordered stdlib → `pytest` → `from under_test import ...`. Never `import *`.**

Now generate tests for the given function, covering all required scenarios.
