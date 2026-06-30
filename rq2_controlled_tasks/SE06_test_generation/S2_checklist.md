---
name: test-generation
description: Generate pytest tests for AcmeCorp following our testing conventions checklist.
---

# AcmeCorp Test Generation Checklist

Generate a pytest module that tests the given function. Cover EVERY scenario in `required_scenarios`. Output ONLY the test code — no markdown fences, no commentary.

## Coverage
- [ ] For EVERY scenario in `required_scenarios`, at least one test function (or one parametrize case) MUST cover it
- [ ] Scenario coverage takes priority over test count — don't write 10 tests for one scenario and 0 for another

## Test Naming
- [ ] Every test function name starts with `test_`
- [ ] Names are `snake_case`
- [ ] **Test name pattern: `test_<function_name>_<scenario_id_lowercase>`** where `<scenario_id_lowercase>` is the `scenario_id` from `required_scenarios` lowercased **verbatim** (e.g. `scenario_id="ZERO_PRINCIPAL"` → `test_<func>_zero_principal`). A short trailing qualifier (e.g. `..._raises`) is allowed but the scenario_id segment MUST appear unbroken. Do NOT invent alternative descriptions.
- [ ] **Exactly one test function (or one parametrize entry) per scenario** — never merge two scenarios into a single test
- [ ] NEVER use `test_1`, `test_basic`, `test_case`, `test_default`

## Structure (Arrange-Act-Assert)
- [ ] Every test follows Arrange-Act-Assert pattern with blank lines separating sections
- [ ] Arrange: set up inputs and fixtures
- [ ] Act: call the function under test (single line if possible)
- [ ] Assert: one or more `assert` or `pytest.raises` statements
- [ ] Optional: `# Arrange`, `# Act`, `# Assert` comments

## Independence
- [ ] Each test is runnable in isolation
- [ ] NEVER share mutable state across tests (no module-level list/dict that tests mutate)
- [ ] Use `pytest.fixture` with appropriate scope for shared setup

## Exception Testing
- [ ] Test exceptions using `with pytest.raises(SpecificException) as exc_info:` context manager
- [ ] NEVER use `try/except` in tests for exception checking
- [ ] Exception type MUST be specific (not bare `Exception`)
- [ ] Whenever feasible, ALSO assert on the message: `assert "expected fragment" in str(exc_info.value)`

## Parametrization
- [ ] Multiple scenarios testing the SAME behavior with DIFFERENT inputs → use `@pytest.mark.parametrize`
- [ ] Different scenarios (happy path vs error path) → separate test functions, NOT parametrize

## No Print
- [ ] NEVER use `print()` in test code

## Docstrings
- [ ] Each test function (or parametrize block) has a one-line docstring describing the scenario
- [ ] English, ending with a period

## Imports
- [ ] All imports at the top of the file
- [ ] Order: stdlib → pytest → `from under_test import <function_name>`
- [ ] NEVER use `import *`

## Constants
- [ ] Numeric or string literal appearing in 3+ tests → extract as module-level UPPER_SNAKE_CASE constant
- [ ] One-off literals can stay inline

## Validation
1. Did I cover EVERY required_scenario? (re-read the list)
2. Did I use `pytest.raises` for every exception test?
3. Did I name every test descriptively?
4. Did I write a docstring for every test?
5. Did I extract repeated literals as constants?
