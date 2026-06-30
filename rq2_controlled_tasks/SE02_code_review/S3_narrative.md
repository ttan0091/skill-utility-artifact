---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

# 编码规范检查规则

公司制定了一套比 PEP 8 更严格的内部编码规范，以确保代码的可读性、安全性和可维护性。每个代码片段需要逐一检查以下八类违规，汇总后输出违规列表。

**NAMING**：所有函数名必须使用 snake_case 命名风格。camelCase（如 getUserAge）和 PascalCase（如 ProcessPayment）均不被接受。这是因为公司所有 Python 代码库都遵循统一命名约定，混用风格会造成代码阅读障碍。

**MAGIC_NUMBER**：除数字 0 和 1 以外，所有直接出现在代码中的数字字面量（如 1.08、30、365、32）都必须定义为命名常量。裸数字让维护者无法理解其含义，也使批量修改极为困难。

**DB_EXCEPTION**：凡是包含 db.、cursor. 或 session. 的数据库操作，必须被 try/except 块包裹。数据库调用可能随时因网络问题、锁竞争或约束冲突而失败，未被捕获的异常会导致数据不一致或服务崩溃。注意：如果函数内有 db. 调用但整个调用链都已在 try 块内，则不违规；如果 db. 调用在 try 块之外，则违规。

**NO_PRINT**：禁止在生产代码中使用 print() 函数。应使用 logger.info()、logger.warning() 或 logger.error() 进行日志记录，以便日志系统统一采集和过滤。

**TYPE_HINT**：所有公开函数（非以下划线开头的私有函数）必须在 def 签名中包含返回值类型注解（-> type）。这有助于静态分析工具检测类型错误，也让调用方一眼明了函数契约。

**DOCSTRING**：所有公开函数必须将 docstring 作为函数体的第一条语句。docstring 不需要特别详尽，但必须存在，以便 help() 和文档生成工具正常工作。

**HARDCODED_CONFIG**：URL、hostname、超时时间等配置值禁止以字符串或数字字面量硬编码在代码中。必须通过 config 对象或环境变量引入，使配置可以在不修改代码的情况下切换环境。

**FUNCTION_LENGTH**：函数体（不含 def 行）不得超过 30 行。超长函数通常意味着该函数承担了过多职责，需要拆分为更小的单元。

检查完成后，将所有触发的违规代码名称收入 violations 数组；如果没有任何违规，violations 为空数组，pass 为 true。
