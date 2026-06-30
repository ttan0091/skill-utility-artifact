---
name: test-generation
description: Generate pytest unit tests for AcmeCorp following our testing philosophy.
---

# AcmeCorp Test Generation Guide

A unit test at AcmeCorp is a piece of evidence — evidence that a function does what its specification says. When the test passes, the reader should know what was verified. When it fails, the reader should know which scenario broke and why. The conventions below exist so that our test suite remains a usable reference for the next engineer, not a wall of opaque green checkmarks.

## What Gets Covered

You are given a function and a list of `required_scenarios`. Every scenario must be covered by at least one test (or one parametrize case). Scenarios are not suggestions — they encode the team's understanding of what could break this function. Skipping one is incomplete work.

Coverage is more important than count. A suite that tests every scenario once is better than a suite of fifty redundant tests for the happy path.

## How Tests Are Named

A test name is a sentence. `test_calculate_late_fee_zero_amount` reads as "test that calculate_late_fee handles zero amount." It tells a maintainer, scanning the file, what is being verified without opening the test body.

**The required naming pattern is `test_<function_name>_<scenario_id_lowercase>`**, where `<scenario_id_lowercase>` is the `scenario_id` field from `required_scenarios` lowercased verbatim. So a scenario with `scenario_id = "ZERO_PRINCIPAL"` becomes `test_calculate_compound_interest_zero_principal`. A short trailing qualifier such as `..._raises` is allowed when it aids readability, but the scenario_id segment must appear unbroken — do **not** paraphrase or invent your own scenario descriptions like `..._standard_monthly_compounding` for a `HAPPY_PATH` scenario. This direct mapping is what lets reviewers (and our coverage tooling) trace each test back to the requirement it discharges.

Furthermore, **every scenario gets its own test function** (or its own row inside a `@pytest.mark.parametrize` block, when the scenarios are truly variations of one logical case). Never collapse two scenarios into a single test, even when their assertions look similar — combining `ZERO_PRINCIPAL` and `ZERO_YEARS` into `test_..._zero_inputs` hides the contract.

Avoid name patterns like `test_1`, `test_basic`, or `test_case` — they are noise and force the reader into the body to understand intent.

## How Tests Are Structured

Every test follows the Arrange-Act-Assert pattern with blank lines separating the three sections. Arrange sets up the inputs and any necessary fixtures; Act invokes the function under test in a single line if possible; Assert verifies the result. The blank lines are visual breakpoints — they let a reader find the actual function call without parsing the whole test.

Comments like `# Arrange`, `# Act`, `# Assert` are encouraged for non-trivial tests but optional for simple ones.

## How Tests Stay Independent

A test must be runnable in isolation. If test B depends on test A having mutated some shared list, then running B in isolation fails — and any reorder or parallel run breaks the suite mysteriously. Never share mutable state at module level or class level across tests. If shared setup is genuinely needed, use a `pytest.fixture` with appropriate scope.

## How Exceptions Are Tested

When verifying that a function raises an exception, we always use `with pytest.raises(SpecificException) as exc_info:`. The context manager makes the intent explicit, and `exc_info` lets us inspect the message: `assert "amount must be positive" in str(exc_info.value)`. Wrapping the call in `try/except` is forbidden — it's verbose, error-prone, and easy to write incorrectly (e.g., forgetting to assert that the exception was actually raised).

The expected exception type must always be specific. `pytest.raises(Exception)` is meaningless because every error inherits from Exception.

## How Similar Tests Are Combined

When multiple scenarios test the SAME logical behavior with DIFFERENT inputs and outputs — for example, several invalid inputs all raising the same exception — they belong in one parametrized test. This reduces duplication and makes the table of (input → expected) immediately visible.

But do not parametrize over fundamentally different scenarios. A happy-path test and an error-path test serve different purposes and should remain separate functions even if it costs duplication.

## What Tests Don't Contain

No `print()` statements. Production tests must run silently; debugging belongs to local iteration with pytest's `-s` flag.

Repeated magic values — a numeric or string literal used in 3+ tests — should be extracted to module-level UPPER_SNAKE_CASE constants. One-off literals are fine inline.

## Imports

All imports go at the top of the file, ordered: stdlib first, then `pytest`, then `from under_test import <function_name>`. The function under test is always importable from `under_test` (the eval harness handles the path setup). Never use `import *`.

## Docstrings

Every test function (or each parametrize block) has a single-line docstring describing the scenario being tested. English, ending with a period. The docstring is the answer to "what does this test verify?" — keep it short but specific.

## Putting It Together

Read the `required_scenarios` first — they tell you what your tests must cover. For each scenario, decide whether it belongs in its own test (different behavior) or can be grouped via parametrize (same behavior, different data). Write each test in AAA form with a descriptive name and a docstring. Use `pytest.raises` for any exception scenario. Run through the checklist of conventions before submitting.

Output ONLY the test module code — no markdown, no commentary.
