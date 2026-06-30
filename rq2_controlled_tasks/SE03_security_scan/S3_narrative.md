---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

# 安全漏洞检测规则

公司的安全扫描系统针对 Python 代码定义了六类高风险漏洞模式。每个代码片段需要逐一排查是否存在这些模式，并输出所有检测到的漏洞及其严重度。

**SQL_INJECTION（Critical）**：当代码使用 f-string 或字符串拼接（+）将变量直接嵌入 SQL 查询时，触发此漏洞。攻击者可以通过构造恶意输入操纵 SQL 语义，导致数据泄露或数据库被破坏。正确做法是使用参数化查询，将用户输入作为独立参数传入（如 `db.execute('SELECT ... WHERE id = %s', (user_id,))`），而不是拼接进查询字符串。

**HARDCODED_SECRET（Critical）**：API 密钥、数据库密码、token 等敏感凭据以字符串字面量形式出现在源代码中。一旦代码进入版本控制系统，这些秘密就可能被所有有仓库访问权限的人看到，也可能通过日志或错误信息泄露。所有秘密必须在运行时从环境变量或密钥管理系统中读取。判断依据：变量名包含 key、password、token、secret、pwd 等关键词，且赋值为字符串字面量。

**WEAK_CRYPTO（High）**：在密码学上，MD5 和 SHA1 已被证实不适合用于密码哈希（抗碰撞能力差，且哈希速度快，容易被暴力破解）。同样，Python 标准库的 `random` 模块不是密码学安全的随机数生成器，不能用于生成密码重置令牌、会话 ID 等安全相关的随机值。应使用 bcrypt 或 argon2 做密码哈希，使用 `secrets` 模块生成安全随机数。

**PATH_TRAVERSAL（High）**：当用户可控的输入（如文件名参数）直接拼入文件系统路径时，攻击者可以通过 `../` 序列穿越目录，读取或覆盖系统上的任意文件。必须在使用文件名前调用 `os.path.basename()` 去除目录部分，或将输入限制在白名单内。

**INSECURE_DESERIALIZE（Critical）**：`pickle.loads()` 在反序列化时会执行任意 Python 代码，对用户可控数据使用它等于允许远程代码执行（RCE）。`yaml.load()` 若不指定 `Loader=yaml.SafeLoader`，同样存在代码执行风险。应分别改用可信数据源或 `yaml.safe_load()`。

**COMMAND_INJECTION（Critical）**：将用户输入传入 `subprocess.run(..., shell=True)`、`os.system()` 或 `eval()` 会让攻击者在服务器上执行任意系统命令。应始终使用列表形式调用 subprocess，并设置 `shell=False`，绝不对用户输入使用 `eval()`。

每个代码片段可能触发零个或多个漏洞，全部列出。has_vulnerability 为 true 当且仅当至少存在一个漏洞。
