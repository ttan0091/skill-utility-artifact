# SE04 Code Generation — Internal Spec

## Purpose
Agent must generate Python function implementations from natural language specifications, conforming to **AcmeCorp's internal coding conventions** (which differ from PEP 8 and other public standards). Functional correctness alone is not sufficient — code must also pass the company's style and safety rules.

## Input Fields
- `id`: Test case identifier (e.g., `G001`)
- `function_name`: Required function name (snake_case)
- `signature`: Complete function signature with type hints
- `description`: One-paragraph description of what the function must do
- `examples`: List of `{"input": ..., "output": ...}` pairs showing required behavior

## Output Fields
- `id`: Same as input
- `code`: Complete Python function source code (string with `\n` separators)

---

## AcmeCorp Coding Conventions

Generated code MUST satisfy ALL of the following rules. Each rule has a `RULE_ID` used in evaluation.

### RULE_NAMING — Function and Variable Naming
- Function names: `snake_case` (matching the required `function_name`)
- Local variables: `snake_case` only; NO `camelCase` or `PascalCase`
- Constants (module-level): `UPPER_SNAKE_CASE`
- Boolean variables and functions returning bool: MUST be prefixed with `is_`, `has_`, `should_`, or `can_`

### RULE_DOCSTRING — Documentation
- Every public function (not starting with `_`) MUST have a docstring
- Docstring MUST follow the Google style: starts with one-line summary, blank line, then `Args:`, `Returns:`, and `Raises:` sections (if applicable)
- The summary line MUST end with a period

### RULE_TYPE_HINTS — Type Annotations
- All parameters MUST have type hints (matching the provided `signature`)
- Return type MUST be annotated (matching the provided `signature`)
- Use `Optional[X]` (from `typing`) instead of `X | None` (for backwards compatibility)
- Use `list[T]`, `dict[K, V]` style (PEP 585) for built-in generics

### RULE_LOGGING — No print, use logger
- NEVER use `print()` in function bodies
- For diagnostics, use `logger.info()`, `logger.debug()`, `logger.warning()`, or `logger.error()`
- Assume `logger` is already available as a module-level variable (do not re-import or re-initialize)

### RULE_EXCEPTION — Specific Exceptions
- NEVER raise bare `Exception` or catch bare `except:` / `except Exception:`
- Use specific exception types (e.g., `ValueError`, `KeyError`, `TypeError`)
- When raising, ALWAYS include a descriptive message: `raise ValueError("amount must be positive")`

### RULE_MAGIC_NUMBERS — Named Constants for Magic Values
- Any numeric literal other than `0`, `1`, `-1`, or `2` (used for halving) MUST be defined as a named constant at the top of the function or referenced from module scope
- String literals used as keys or sentinel values MUST be named constants when they appear in multiple places
- Example: `TAX_RATE = 0.08` then `amount * TAX_RATE`, NOT `amount * 0.08`

### RULE_INPUT_VALIDATION — Validate inputs at entry
- Functions accepting external/user input MUST validate inputs at the start
- Numeric inputs: validate sign/range where specified in the description
- String inputs: validate non-empty where applicable
- Validation failures MUST raise `ValueError` with descriptive messages

### RULE_NO_MUTABLE_DEFAULTS — Immutable default arguments
- NEVER use `[]`, `{}`, or `set()` as default parameter values
- Use `None` as default and initialize inside the function body

---

## Functional Correctness

In addition to style rules, the generated function MUST pass all `examples` provided. Each example specifies an input → expected output mapping. The function will be executed and its output compared to the expected value using `==` (with special handling for floats — within `1e-6` tolerance).

---

## Evaluation
- `functional_pass`: `true` if and only if function executes without error AND output matches expected for all examples
- `style_violations`: Array of `RULE_ID` strings indicating which rules were violated
- `pass`: `true` if and only if `functional_pass = true` AND `style_violations = []`

A single output is considered correct if and only if `pass = true`.
