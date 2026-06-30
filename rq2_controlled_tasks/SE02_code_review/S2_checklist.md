---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

# 编码规范检查规则

## NAMING
- 函数名 MUST 使用 snake_case
- NEVER 使用 camelCase（如 getUserAge）或 PascalCase（如 ProcessPayment）

## MAGIC_NUMBER
- 数字字面量除 `0` 和 `1` 外 MUST 定义为命名常量
- 违规：`amount * 1.08`、`timeout = 30`、`range(32)`

## DB_EXCEPTION
- 含 `db.`、`cursor.`、`session.` 的操作 MUST 包裹在 `try/except` 中
- 违规：裸露的 `db.execute(...)` 无 try/except

## NO_PRINT
- NEVER 使用 `print()`
- MUST 使用 `logger.info/warning/error`

## TYPE_HINT
- 公开函数 MUST 有返回值类型注解（`-> type`）
- 违规：`def foo(x):` 无 `->` 标注

## DOCSTRING
- 公开函数 MUST 以 docstring 作为函数体第一条语句
- 违规：函数体第一行不是三引号字符串

## HARDCODED_CONFIG
- NEVER 硬编码 URL、hostname、超时时间
- MUST 使用 config 对象或环境变量
- 违规：`"https://api.internal.company.com"`、`timeout = 30`

## FUNCTION_LENGTH
- 函数体 MUST NOT 超过 30 行（不含 def 行本身）

## 输出规则
- violations：列出所有违规代码，无违规则为空数组
- pass：true 当且仅当 violations 为空
