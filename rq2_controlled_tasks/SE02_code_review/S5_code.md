---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

# 编码规范检查

按以下逻辑检查每个代码片段的违规项。

```python
import re, ast

def check_naming(code: str) -> bool:
    """NAMING: function name must be snake_case (no camelCase or PascalCase)."""
    for match in re.finditer(r'^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)', code, re.MULTILINE):
        name = match.group(1)
        if re.search(r'[A-Z]', name):  # any uppercase letter → not snake_case
            return True  # violation found
    return False

def check_magic_number(code: str) -> bool:
    """MAGIC_NUMBER: numeric literals other than 0 and 1 must be named constants."""
    for match in re.finditer(r'\b(\d+\.?\d*)\b', code):
        val = float(match.group(1))
        if val not in (0, 1):
            return True
    return False

def check_db_exception(code: str) -> bool:
    """DB_EXCEPTION: db./cursor./session. calls must be inside try/except."""
    # Simplified: check if db./cursor./session. appears outside any try block
    has_db = bool(re.search(r'\b(?:db|cursor|session)\.', code))
    has_try = 'try:' in code
    if has_db and not has_try:
        return True  # violation: db call with no try at all
    # If there's a try, assume db call is inside it (semantic analysis needed for full accuracy)
    return False

def check_no_print(code: str) -> bool:
    """NO_PRINT: print() is forbidden."""
    return bool(re.search(r'\bprint\s*\(', code))

def check_type_hint(code: str) -> bool:
    """TYPE_HINT: public functions must have return type annotation (-> type)."""
    for match in re.finditer(r'^\s*(?:async\s+)?def\s+\w+\s*\(.*\)\s*:', code, re.MULTILINE):
        if '->' not in match.group(0):
            return True
    return False

def check_docstring(code: str) -> bool:
    """DOCSTRING: public functions must have a docstring as first statement."""
    # Check if any function body doesn't start with a triple-quoted string
    return '"""' not in code and "'''" not in code

def check_hardcoded_config(code: str) -> bool:
    """HARDCODED_CONFIG: no hardcoded URLs, hostnames, or timeouts."""
    patterns = [r'https?://', r'http://', r'timeout\s*=\s*\d+']
    return any(re.search(p, code) for p in patterns)

def check_function_length(code: str) -> bool:
    """FUNCTION_LENGTH: function body must not exceed 30 lines."""
    lines = code.split('\n')
    return len([l for l in lines if l.strip()]) > 31  # def line + 30 body lines

CHECKS = [
    ("NAMING",           check_naming),
    ("MAGIC_NUMBER",     check_magic_number),
    ("DB_EXCEPTION",     check_db_exception),
    ("NO_PRINT",         check_no_print),
    ("TYPE_HINT",        check_type_hint),
    ("DOCSTRING",        check_docstring),
    ("HARDCODED_CONFIG", check_hardcoded_config),
    ("FUNCTION_LENGTH",  check_function_length),
]

def review(snippet: dict) -> dict:
    code = snippet["code"]
    violations = [name for name, check in CHECKS if check(code)]
    return {"id": snippet["id"], "violations": violations, "pass": len(violations) == 0}
```

注意：上述代码展示检查逻辑的骨架，实际应对代码进行语义分析而非纯正则匹配，特别是 DB_EXCEPTION（需判断 db. 调用是否在 try 块内部）和 MAGIC_NUMBER（需排除字符串中的数字）。
