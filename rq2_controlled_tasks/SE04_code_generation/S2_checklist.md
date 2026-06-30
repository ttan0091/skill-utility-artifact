---
name: code-generation
description: Generate Python functions following AcmeCorp's internal coding conventions.
---

# AcmeCorp Code Generation Checklist

Generate a Python function from the given specification. Before submitting, verify EVERY checklist item below. Output ONLY the function code (with any module-level constants needed).

## Naming
- [ ] Function name MUST match the required `function_name` exactly
- [ ] Function name MUST be `snake_case`
- [ ] Local variables MUST be `snake_case` (never camelCase or PascalCase)
- [ ] Module-level constants MUST be `UPPER_SNAKE_CASE`
- [ ] Boolean variables/functions returning bool MUST be prefixed with `is_`, `has_`, `should_`, or `can_`

## Documentation
- [ ] Public functions (not starting with `_`) MUST have a docstring
- [ ] Docstring MUST follow Google style: one-line summary, blank line, then `Args:`, `Returns:`, and `Raises:` sections (when applicable)
- [ ] Summary line MUST end with a period

## Type Hints
- [ ] All parameters MUST have type hints matching the provided signature
- [ ] Return type MUST be annotated, matching the provided signature
- [ ] Use `Optional[X]` (import from `typing`), NOT `X | None`
- [ ] Use `list[T]`, `dict[K, V]` style (PEP 585), NOT `List[T]` from typing

## Logging
- [ ] NEVER use `print()` — use `logger.info/debug/warning/error()` instead
- [ ] Assume `logger` is module-level and available (do NOT re-import)

## Exception Handling
- [ ] NEVER raise bare `Exception`
- [ ] NEVER catch bare `except:` or `except Exception:` — use specific types
- [ ] EVERY raise MUST include a descriptive message: `raise ValueError("amount must be positive")`

## Magic Numbers
- [ ] Numeric literals other than `0`, `1`, `-1`, `2` MUST be defined as named constants
- [ ] Repeated string literals used as keys/sentinels MUST be named constants

## Input Validation
- [ ] Functions accepting external input MUST validate at the start of the function body
- [ ] Validation failures MUST raise `ValueError` with descriptive messages

## Default Arguments
- [ ] NEVER use `[]`, `{}`, or `set()` as default parameter values
- [ ] Use `None` as default and initialize inside the function body

## Functional Correctness
- [ ] Implementation MUST satisfy every example in `examples`
- [ ] For error examples (those with `raises`), the function MUST raise the specified exception type
