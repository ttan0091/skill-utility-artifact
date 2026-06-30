---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

# 安全漏洞检测规则

## SQL_INJECTION — Critical
- 用户输入通过 f-string 或字符串拼接（+）直接嵌入 SQL 查询
- NEVER 使用 `f"SELECT ... WHERE x = '{var}'"` 或 `"... LIKE '%" + var + "%'"`
- 合规：使用参数化查询 `db.execute('... WHERE id = %s', (var,))`

## HARDCODED_SECRET — Critical
- API key、password、token、secret 等以字符串字面量出现在代码中
- 违规：`STRIPE_KEY = "STRIPE_SECRET_PLACEHOLDER"`, `DB_PASSWORD = "admin123"`
- 合规：通过环境变量或 secrets manager 加载

## WEAK_CRYPTO — High
- 使用 `hashlib.md5()` 或 `hashlib.sha1()` 做密码哈希
- 使用 `random.random()` 或 `random.choice()` 生成安全令牌
- 合规：密码用 bcrypt/argon2；令牌用 `secrets` 模块

## PATH_TRAVERSAL — High
- 用户输入直接用于构造文件系统路径，无过滤或白名单校验
- 违规：`path = f"/var/app/uploads/{filename}"` 其中 filename 来自用户
- 合规：使用 `os.path.basename(filename)` 或路径白名单

## INSECURE_DESERIALIZE — Critical
- 对用户可控数据使用 `pickle.loads()`
- 使用 `yaml.load()` 而不指定 `Loader=yaml.SafeLoader`
- 合规：用 `yaml.safe_load()`；pickle 仅用于可信内部数据

## COMMAND_INJECTION — Critical
- 用户输入传入 `subprocess.run(..., shell=True)` 或 `os.system()`
- 使用 `eval()` 执行用户输入
- 合规：`subprocess.run([cmd, arg], shell=False)` 使用列表形式

## 输出规则
- vulnerabilities：所有检测到的漏洞对象列表 `{type, severity}`
- has_vulnerability：true 当且仅当 vulnerabilities 非空
- 一个代码片段可以有多个漏洞
