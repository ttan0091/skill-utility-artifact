---
name: code-generation
description: Generate Python functions for AcmeCorp using this code template skeleton.
---

# AcmeCorp Code Generation — Code Template

Fill in this template skeleton for every function you generate. Replace ALL placeholders. Do not deviate from the skeleton's structure.

**Functional correctness (mandatory):** Your implementation MUST satisfy every entry in the input's `examples` array. For each example, calling the function with `input` must return `output` (floats compared within `1e-6`). For examples with a `raises` field, calling with `input` must raise the named exception type.

```python
# Step 1: Module-level constants (if function uses any numeric/string literals)
# - All UPPER_SNAKE_CASE
# - Define ALL magic numbers here (anything except 0, 1, -1, 2)
# - Define ALL repeated string literals here
<CONSTANT_NAME_1> = <value_1>
<CONSTANT_NAME_2> = <value_2>


# Step 2: Function signature (matches the required signature exactly)
# - All parameters typed
# - Return type annotated
# - Use Optional[X] from typing (not X | None)
# - Use list[T], dict[K, V] for built-in generics
# - Default arguments: never use [], {}, set() — use None and initialize inside
def <function_name>(<param>: <type>, <param>: <type> = None) -> <return_type>:
    """<One-line summary ending in a period.>

    Args:
        <param>: <Description, including constraints>.
        <param>: <Description, defaults to None>.

    Returns:
        <Description of return value>.

    Raises:
        ValueError: <When this is raised>.
        <SpecificException>: <When this is raised>.
    """
    # Step 3: Input validation (always at the top)
    # - Validate ranges, signs, non-emptiness
    # - Raise ValueError with descriptive message for invalid input
    if not <validation_condition_1>:
        raise ValueError("<descriptive message about which param is invalid and why>")
    if not <validation_condition_2>:
        raise ValueError("<descriptive message>")

    # Step 4: Initialize mutable defaults (if any param defaults to None)
    if <param> is None:
        <param> = <empty mutable initialization>

    # Step 5: Boolean variables — prefix with is_/has_/should_/can_
    is_<condition> = <expression>
    has_<property> = <expression>

    # Step 6: Core logic
    # - Use named constants (from Step 1) for all magic numbers
    # - Use snake_case for all local variables
    # - Never use print() — use logger.<level>() if needed
    <result_var> = <expression using CONSTANTS>

    # Step 7: Optional logging (use logger, never print)
    # logger.info(f"<message>")

    # Step 8: Return
    return <result_var>
```

## Template instantiation rules

- The order of `if` validations in Step 3 should match the order of parameters in the signature
- Validation error messages must name the offending parameter and the violated constraint
- If the function has no validation requirements, omit Step 3 entirely (still keep all other steps)
- If the function has no default `None` parameters, omit Step 4
- If the function returns bool, the function name itself should begin with `is_`, `has_`, `should_`, or `can_`
- If the function does not raise exceptions, omit the `Raises:` section in docstring

## Anti-patterns to avoid (code that violates the template)

```python
# WRONG — magic number not extracted
def calc(x): return x * 0.08

# WRONG — bare exception
def f():
    try: ...
    except: pass

# WRONG — print used
def f(x):
    print(x)
    return x

# WRONG — mutable default
def f(items=[]):
    items.append(1)

# WRONG — no validation, no docstring, no type hints
def divide(a, b):
    return a / b
```

Now apply this template to generate the requested function.
