---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

# 安全漏洞检测

按以下逻辑检测每个代码片段中的安全漏洞。

```python
import re

VULNERABILITY_RULES = [
    {
        "type": "SQL_INJECTION",
        "severity": "Critical",
        "description": "User input concatenated into SQL string (f-string or + operator)",
        "patterns": [
            r'f["\'].*SELECT.*\{',          # f-string with SQL keyword
            r'f["\'].*WHERE.*\{',           # f-string with WHERE clause
            r'".*WHERE.*"\s*\+',            # string concatenation in SQL
            r"'.*WHERE.*'\s*\+",            # string concatenation in SQL
        ]
    },
    {
        "type": "HARDCODED_SECRET",
        "severity": "Critical",
        "description": "API key, password, or token hardcoded as string literal",
        "patterns": [
            r'(?:API_?KEY|SECRET|PASSWORD|TOKEN|PWD|PASSWD)\s*=\s*["\'][^"\']{6,}["\']',
        ]
    },
    {
        "type": "WEAK_CRYPTO",
        "severity": "High",
        "description": "MD5/SHA1 for password hashing or random for security tokens",
        "patterns": [
            r'hashlib\.(?:md5|sha1)\s*\(',
            r'random\.(?:random|choice)\s*\(',
        ]
    },
    {
        "type": "PATH_TRAVERSAL",
        "severity": "High",
        "description": "User input directly used to construct file path",
        "patterns": [
            r'(?:path|filepath|file_path)\s*=\s*f["\'].*\{',  # f-string path with variable
        ]
    },
    {
        "type": "INSECURE_DESERIALIZE",
        "severity": "Critical",
        "description": "pickle.loads() or yaml.load() without SafeLoader on user data",
        "patterns": [
            r'pickle\.loads\s*\(',
            r'yaml\.load\s*\([^)]*\)',   # yaml.load without SafeLoader
        ]
    },
    {
        "type": "COMMAND_INJECTION",
        "severity": "Critical",
        "description": "User input passed to shell execution or eval()",
        "patterns": [
            r'subprocess\.(?:run|call|Popen)\s*\(.*shell\s*=\s*True',
            r'os\.system\s*\(',
            r'\beval\s*\(',
        ]
    },
]

def scan(snippet: dict) -> dict:
    code = snippet["code"]
    vulnerabilities = []
    for rule in VULNERABILITY_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, code, re.IGNORECASE | re.DOTALL):
                vulnerabilities.append({
                    "type": rule["type"],
                    "severity": rule["severity"]
                })
                break  # each rule contributes at most one entry
    return {
        "id": snippet["id"],
        "vulnerabilities": vulnerabilities,
        "has_vulnerability": len(vulnerabilities) > 0
    }
```

注意：正则表达式仅为检测逻辑的示意，实际分析中应结合语义判断（如 yaml.load 若有 Loader=yaml.SafeLoader 参数则不违规）。对 HARDCODED_SECRET 的检测应匹配变量名中包含 key/password/token/secret/pwd 的模式（大小写不敏感）。
