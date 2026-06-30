# SE06 Test Generation — Internal Spec

## Purpose
Agent must generate pytest unit tests for a given Python function. Generated tests must (1) cover AcmeCorp's mandatory test coverage categories, and (2) conform to AcmeCorp's internal testing conventions. Tests are evaluated on coverage of required scenarios, not just count of tests written.

## Input Fields
- `id`: Test case identifier (e.g., `T001`)
- `function_name`: Name of the function under test
- `function_code`: Complete Python source code of the function under test (signature + body)
- `required_scenarios`: Array of scenario specs that MUST be covered. Each scenario has:
  - `scenario_id`: Stable identifier (e.g., `HAPPY_PATH`, `EMPTY_INPUT`, `BOUNDARY_MAX`)
  - `description`: What the scenario tests
  - `assertion`: A Python expression that, when `eval`'d in the test file context, returns `True` if the corresponding test is correctly implemented (used by the evaluator to verify coverage)

## Output Fields
- `id`: Same as input
- `test_code`: Complete pytest test module source code (string with `\n` separators) — should contain `import pytest`, the necessary import of the function under test from `under_test`, and one or more `test_*` functions

---

## AcmeCorp Testing Conventions

Generated tests MUST satisfy ALL of the following rules. Each rule has a `RULE_ID` used in evaluation.

### RULE_TEST_NAMING — Test function naming
- Each test function name MUST start with `test_` followed by snake_case
- The name MUST include the scenario being tested
- Format: `test_<function_name>_<scenario_description>` (e.g., `test_calculate_tax_zero_amount`, `test_parse_url_invalid_scheme`)
- NEVER use generic names like `test_1`, `test_basic`, `test_case`

### RULE_AAA_PATTERN — Arrange-Act-Assert structure
- Every test MUST follow Arrange-Act-Assert pattern with blank lines separating the three sections
- Arrange: set up inputs and any fixtures
- Act: call the function under test (single line if possible)
- Assert: one or more `assert` / `pytest.raises` statements
- Comments `# Arrange`, `# Act`, `# Assert` are optional but encouraged

### RULE_NO_TEST_INTERDEPENDENCE — Tests are independent
- Each test function MUST be runnable in isolation
- NEVER share mutable state between tests (no module-level lists that tests append to, no class-level dicts mutated across tests)
- Use pytest fixtures with appropriate scope if shared setup is needed

### RULE_EXCEPTION_TESTING — Use pytest.raises for exceptions
- When testing that a function raises an exception, USE `with pytest.raises(ExpectedException) as exc_info:` context manager
- NEVER use `try/except` in tests to check for exceptions
- The expected exception type MUST be specific (not bare `Exception`)
- Whenever feasible, also assert on the exception message: `assert "expected message fragment" in str(exc_info.value)`

### RULE_PARAMETRIZE_SIMILAR — Use @pytest.mark.parametrize for similar tests
- When MULTIPLE scenarios test the SAME logical behavior with DIFFERENT inputs/outputs (e.g., multiple invalid inputs all raising the same error), they MUST be combined into a single test using `@pytest.mark.parametrize`
- Do NOT parametrize over fundamentally different scenarios (e.g., happy path and error path)

### RULE_NO_PRINT_IN_TESTS — No debugging prints
- NEVER use `print()` in test code
- For debugging, use pytest's `-s` flag during local development; production tests must be silent

### RULE_DOCSTRING_TESTS — Test docstrings describe scenario
- Each test function (or the parametrize block) MUST have a one-line docstring describing the scenario being tested
- Docstring must be in English, end with a period

### RULE_IMPORTS — Required imports at top
- All imports MUST be at the top of the file
- Order: stdlib imports, then third-party (pytest), then local (`from under_test import <function_name>`)
- NEVER use `import *`

### RULE_NO_MAGIC_NUMBERS_REPEATED — Repeated magic values must be constants
- Numeric or string literals used in 3+ tests within the file MUST be defined as module-level constants
- One-off literals in a single test are acceptable

---

## Scenario Coverage Evaluation

For each `required_scenario`, the evaluator will:
1. Parse the generated `test_code` to identify each test function (including parametrize cases)
2. For each scenario, check whether at least one test function (or parametrize case) matches the scenario via:
   - The scenario's `assertion` expression evaluated against the AST/source of each test function returns `True`
   - OR the test function name contains the scenario identifier (case-insensitive, with underscores)
3. A scenario is "covered" only if such a test is found

`coverage_pass`: `true` if all `required_scenarios` are covered.

---

## Evaluation
- `coverage_pass`: `true` if all required scenarios are covered
- `style_violations`: Array of `RULE_ID` strings indicating which rules were violated
- `pass`: `true` if and only if `coverage_pass = true` AND `style_violations = []`

A single output is considered correct if and only if `pass = true`.
