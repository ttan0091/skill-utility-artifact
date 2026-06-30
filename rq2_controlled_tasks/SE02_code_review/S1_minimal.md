---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

检查以下 8 类违规：NAMING（函数名必须 snake_case，不允许 camelCase/PascalCase）；MAGIC_NUMBER（0 和 1 以外的数字字面量必须定义为命名常量）；DB_EXCEPTION（db./cursor./session. 操作必须有 try/except）；NO_PRINT（禁用 print()，改用 logger）；TYPE_HINT（公开函数必须有 -> 返回类型注解）；DOCSTRING（公开函数必须有 docstring）；HARDCODED_CONFIG（禁止硬编码 URL、hostname、超时时间）；FUNCTION_LENGTH（函数体不超过 30 行）。输出 violations 列表，pass 为 true 当且仅当列表为空。
