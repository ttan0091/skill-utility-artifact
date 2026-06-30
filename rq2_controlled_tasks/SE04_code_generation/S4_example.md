---
name: code-generation
description: Generate Python functions for AcmeCorp by following these reference examples.
---

# AcmeCorp Code Generation — Reference Examples

Study these reference implementations carefully. Your generated code must follow the same patterns.

**Functional correctness (mandatory):** Your implementation MUST satisfy every entry in the input's `examples` array. For normal entries, calling the function with `input` must return a value equal to `output` (floats are compared within `1e-6` tolerance). For entries containing a `raises` field, calling with `input` must raise the named exception class.

---

## Example 1: Numeric function with validation

**Spec**: Calculate compound interest. `principal` (positive), `annual_rate` (0-1), `years` (positive int). Raise ValueError on invalid input.

```python
DAYS_PER_YEAR = 365

def calculate_compound_interest(principal: float, annual_rate: float, years: int) -> float:
    """Compute compound interest accrued over the given number of years.

    Args:
        principal: Initial amount (must be positive).
        annual_rate: Annual interest rate as decimal (0.0 to 1.0).
        years: Number of years (positive integer).

    Returns:
        Total interest accrued (excluding principal).

    Raises:
        ValueError: If principal is non-positive, annual_rate is out of range, or years is non-positive.
    """
    if principal <= 0:
        raise ValueError("principal must be positive")
    if annual_rate < 0 or annual_rate > 1:
        raise ValueError("annual_rate must be between 0 and 1")
    if years <= 0:
        raise ValueError("years must be positive")
    return principal * ((1 + annual_rate) ** years - 1)
```

---

## Example 2: String parsing with optional return

**Spec**: Parse an email address into (local, domain) tuple. Return None if invalid.

```python
from typing import Optional

EMAIL_SEPARATOR = "@"

def parse_email(address: str) -> Optional[tuple[str, str]]:
    """Parse an email address into local part and domain.

    Args:
        address: Email address string to parse.

    Returns:
        A tuple (local, domain) if valid, None otherwise.

    Raises:
        ValueError: If address is empty or not a string.
    """
    if not isinstance(address, str):
        raise ValueError("address must be a string")
    if not address:
        raise ValueError("address must not be empty")
    parts = address.split(EMAIL_SEPARATOR)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None
    return parts[0], parts[1]
```

---

## Example 3: Boolean function with `is_` prefix

**Spec**: Check if a year is a leap year by Gregorian calendar rules.

```python
LEAP_CYCLE = 4
CENTURY_CYCLE = 100
QUAD_CENTURY_CYCLE = 400

def is_leap_year(year: int) -> bool:
    """Determine whether the given Gregorian year is a leap year.

    Args:
        year: Four-digit Gregorian year (must be positive integer).

    Returns:
        True if year is a leap year, False otherwise.

    Raises:
        ValueError: If year is not a positive integer.
    """
    if not isinstance(year, int) or year <= 0:
        raise ValueError("year must be a positive integer")
    if year % QUAD_CENTURY_CYCLE == 0:
        return True
    if year % CENTURY_CYCLE == 0:
        return False
    return year % LEAP_CYCLE == 0
```

---

## Example 4: Function with logging and None-default

**Spec**: Append item to a list, log the addition. List defaults to empty.

```python
from typing import Optional

def append_with_log(item: str, items: Optional[list[str]] = None) -> list[str]:
    """Append an item to a list and log the addition.

    Args:
        item: Item to append (must be non-empty string).
        items: Existing list; if None, a new empty list is created.

    Returns:
        The updated list containing item.

    Raises:
        ValueError: If item is empty or not a string.
    """
    if not isinstance(item, str) or not item:
        raise ValueError("item must be a non-empty string")
    if items is None:
        items = []
    items.append(item)
    logger.info(f"Appended item: {item}")
    return items
```

---

## Example 5: Dict-returning function with multiple branches

**Spec**: Classify a credit score into a tier (Excellent/Good/Fair/Poor) and recommended product.

```python
SCORE_EXCELLENT = 800
SCORE_GOOD = 700
SCORE_FAIR = 600
TIER_EXCELLENT = "Excellent"
TIER_GOOD = "Good"
TIER_FAIR = "Fair"
TIER_POOR = "Poor"

def classify_credit_score(score: int) -> dict[str, str]:
    """Classify a credit score into a tier and recommend a product.

    Args:
        score: Credit score (must be between 300 and 850 inclusive).

    Returns:
        Dictionary with 'tier' and 'recommended_product' keys.

    Raises:
        ValueError: If score is outside the valid range [300, 850].
    """
    SCORE_MIN = 300
    SCORE_MAX = 850
    if score < SCORE_MIN or score > SCORE_MAX:
        raise ValueError(f"score must be between {SCORE_MIN} and {SCORE_MAX}")
    if score >= SCORE_EXCELLENT:
        return {"tier": TIER_EXCELLENT, "recommended_product": "platinum_card"}
    if score >= SCORE_GOOD:
        return {"tier": TIER_GOOD, "recommended_product": "gold_card"}
    if score >= SCORE_FAIR:
        return {"tier": TIER_FAIR, "recommended_product": "standard_card"}
    return {"tier": TIER_POOR, "recommended_product": "secured_card"}
```

---

## Example 6: Function with specific exception, no print

**Spec**: Divide safely. Raise specific exception on division by zero.

```python
def safe_divide(numerator: float, denominator: float) -> float:
    """Divide numerator by denominator with explicit zero check.

    Args:
        numerator: Dividend.
        denominator: Divisor (must not be zero).

    Returns:
        Quotient of numerator / denominator.

    Raises:
        ZeroDivisionError: If denominator is zero.
    """
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")
    return numerator / denominator
```

---

Now generate the requested function following the same conventions exactly. Use the same patterns for constants, docstrings, type hints, validation, exceptions, and logger.
