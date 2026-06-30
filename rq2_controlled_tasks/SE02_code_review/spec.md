# SE02 Code Review — Internal Spec

## Purpose
Agent must apply company-specific coding standards to identify violations in Python code snippets. These rules are stricter and different from general PEP 8 and cannot be inferred from general knowledge.

## Input Fields
- `id`: Code snippet identifier
- `code`: Python source code string (with `\n` as line separators)

## Output Fields
- `id`: Same as input
- `violations`: Array of violation code strings (empty array if none)
- `pass`: Boolean — `true` if and only if `violations` is empty

---

## Violation Rules

### NAMING
Function names MUST use `snake_case`. Any function defined with `camelCase` or `PascalCase` is a violation.
- Violation examples: `getUserAge`, `ProcessPayment`, `sendNotification`
- Correct examples: `get_user_age`, `process_payment`, `send_notification`

### MAGIC_NUMBER
Any numeric literal other than `0` or `1` used directly in code is a violation. Such values MUST be defined as named constants.
- Violation examples: `amount * 1.08`, `timeout = 30`, `range(32)`
- Correct: `amount * TAX_RATE` where `TAX_RATE` is a named constant

### DB_EXCEPTION
Any database operation using `db.`, `cursor.`, or `session.` MUST be wrapped in a `try/except` block.
- Violation: `db.execute(...)` or `db.query(...)` without surrounding `try/except`
- Correct: `try: db.execute(...) except Exception as e: ...`

### NO_PRINT
Use of `print()` is prohibited. Use `logger.info()`, `logger.warning()`, or `logger.error()` instead.
- Violation: `print("something")`
- Correct: `logger.info("something")`

### TYPE_HINT
All public functions MUST have a return type annotation (`-> type`).
- Violation: `def calculate(x):` or `def get_data(id):` with no `->` annotation
- Correct: `def calculate(x) -> float:`

### DOCSTRING
All public functions MUST have a docstring as the first statement of the function body.
- Violation: function body starts without a triple-quoted string
- Correct: `def foo(): """Description.""" ...`

### HARDCODED_CONFIG
Hardcoded URLs, hostnames, and timeout values are prohibited. Use `config` objects or environment variables.
- Violation: `url = "https://api.internal.company.com/users"`, `timeout = 30`, `'http://notifications.internal/send'`
- Correct: `url = config.API_URL`, `timeout = config.REQUEST_TIMEOUT`

### FUNCTION_LENGTH
Function body MUST NOT exceed 30 lines. Count only lines within the function body (not the `def` line itself).
- Violation: a function whose body spans more than 30 lines
