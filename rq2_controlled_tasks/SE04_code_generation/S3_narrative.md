---
name: code-generation
description: Generate Python functions for AcmeCorp following our internal coding philosophy.
---

# AcmeCorp Code Generation Guide

At AcmeCorp, code is read more often than it is written. A function someone writes today will be read, debugged, and modified by dozens of engineers over its lifetime. Our internal coding conventions reflect this priority — they exist so that code remains understandable, safe, and predictable even when the original author has long since moved on.

When generating a Python function from a specification, your job is not just to make the code work, but to make it work *the AcmeCorp way*. Every function you write should look like it was written by the same disciplined engineer.

## Naming and Identity

Function names should be `snake_case` and match the required name exactly. The same goes for local variables — we never use `camelCase` or `PascalCase` inside function bodies; that pattern is reserved for class definitions, which we are not generating here. Module-level constants are always `UPPER_SNAKE_CASE`, which makes them visually distinct from variables at a glance.

A subtle but important convention: boolean variables and functions returning booleans should be prefixed with `is_`, `has_`, `should_`, or `can_`. A reader scanning a long expression should know immediately whether a name is asking a yes/no question.

## Documentation as a First-Class Concern

Every public function (one whose name does not start with `_`) carries a Google-style docstring as the first statement of its body. The summary line is a single sentence ending in a period, describing what the function does — not how it does it. After a blank line, `Args:`, `Returns:`, and `Raises:` sections enumerate the contract. The `Raises:` section is required if and only if the function explicitly raises exceptions.

We treat the docstring as part of the function's interface. If the docstring is missing or wrong, the function is incomplete.

## Types Are Documentation

All parameters and the return value must have type hints. We use `Optional[X]` from the `typing` module rather than `X | None` syntax — this is for backwards compatibility with our older Python 3.9 services that haven't been upgraded. We do use the modern `list[T]` and `dict[K, V]` form (PEP 585) for built-in generics.

## Logging Replaces Printing

We do not use `print()` in production code. The `logger` module-level binding is always available; reach for `logger.info()`, `logger.debug()`, `logger.warning()`, or `logger.error()` as appropriate. Do not re-import or re-initialize it.

## Exceptions Tell a Story

Bare `Exception` raises and `except:` clauses hide bugs. Always raise specific exception classes (`ValueError`, `KeyError`, `TypeError`, `RuntimeError`, etc.) with a descriptive message — something a reader can paste into a search bar and find the source. The message should describe what went wrong, not what the caller should have done.

## Magic Numbers Are Banned

Any numeric literal other than `0`, `1`, `-1`, or `2` (the last permitted for halving) must be defined as a named constant at the top of the function or at module scope. The constant's name explains what the value means; the value just shows the magnitude.

Repeated string literals — especially those used as dictionary keys or sentinel values — also deserve to be named constants when they appear more than once.

## Input Validation at the Door

A function that accepts user input or external data must validate that input at the start of the function body, before doing any work. Validation failures raise `ValueError` with a message explaining which parameter was invalid and why. We do not silently coerce; we fail loud and early.

## Mutable Default Arguments Are a Trap

Never use `[]`, `{}`, or `set()` as a default parameter value. Python evaluates default arguments once at function definition time, leading to insidious bugs where the default state mutates across calls. Use `None` as the default and initialize inside the function body.

## Putting It All Together

The functional examples you receive are not just hints — your implementation must produce exactly those outputs (within `1e-6` for floats), and must raise the specified exception types for error cases. Code that fails an example is incorrect, no matter how stylish.

Write the code as if you were submitting a pull request to a senior engineer who will scrutinize every line.
