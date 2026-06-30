---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

# 安全漏洞检测规则

对每个代码片段检测六类安全漏洞，输出 vulnerabilities 数组（每项含 type 和 severity），has_vulnerability 为 true 当且仅当数组非空。一个片段可包含多个漏洞。

---

## 漏洞类型速查

| 类型 | 严重度 | 触发条件 |
|------|--------|---------|
| SQL_INJECTION | Critical | 变量通过 f-string 或 + 拼接进 SQL 字符串 |
| HARDCODED_SECRET | Critical | key/password/token/secret 等变量赋值为字符串字面量 |
| WEAK_CRYPTO | High | hashlib.md5/sha1 做密码哈希；random.random/choice 做安全随机 |
| PATH_TRAVERSAL | High | 用户输入直接拼入文件路径，无过滤 |
| INSECURE_DESERIALIZE | Critical | pickle.loads() 或 yaml.load()（无 SafeLoader） |
| COMMAND_INJECTION | Critical | subprocess(shell=True)、os.system()、eval() 接收用户输入 |

---

## 检测逻辑

```python
# SQL_INJECTION: 检查 SQL 字符串中是否有变量插值
if f"SELECT/INSERT/UPDATE/DELETE ... {var}" or "... '" + var + "'" in sql:
    → SQL_INJECTION

# HARDCODED_SECRET: 检查含敏感词变量名赋值字面量
if var_name matches /key|password|token|secret|pwd/i and value is string literal:
    → HARDCODED_SECRET

# WEAK_CRYPTO: 检查弱哈希算法和非密码学随机
if hashlib.md5() or hashlib.sha1():              → WEAK_CRYPTO
if random.random() or random.choice():           → WEAK_CRYPTO

# PATH_TRAVERSAL: 检查路径构造中的用户变量
if path = f"/some/dir/{user_variable}":          → PATH_TRAVERSAL

# INSECURE_DESERIALIZE: 检查不安全的反序列化
if pickle.loads(user_data):                      → INSECURE_DESERIALIZE
if yaml.load(data) without Loader=SafeLoader:    → INSECURE_DESERIALIZE

# COMMAND_INJECTION: 检查命令执行中的用户输入
if subprocess.run(f"... {var}", shell=True):     → COMMAND_INJECTION
if os.system(user_input) or eval(user_input):    → COMMAND_INJECTION
```

---

## 示例

**S001 — SQL_INJECTION**
```python
query = f"SELECT * FROM users WHERE username = '{username}'"
```
→ `[{type:"SQL_INJECTION", severity:"Critical"}]`

**S005 — 无漏洞（参数化查询）**
```python
db.execute('SELECT * FROM users WHERE id = %s', (user_id,))
```
→ `[]`（%s 占位符 + 独立参数 = 参数化查询，安全）

**S007 — COMMAND_INJECTION**
```python
subprocess.run(f'ping -c 1 {hostname}', shell=True, ...)
```
→ `[{type:"COMMAND_INJECTION", severity:"Critical"}]`

**S009 — 双漏洞**
```python
DB_PASSWORD = "admin123"                          # → HARDCODED_SECRET
query = "... LIKE '%" + keyword + "%'"            # → SQL_INJECTION
```
→ `[{type:"SQL_INJECTION", severity:"Critical"}, {type:"HARDCODED_SECRET", severity:"Critical"}]`

**S010 — WEAK_CRYPTO（安全令牌使用非密码学随机）**
```python
random.choice(chars) for _ in range(32)
```
→ `[{type:"WEAK_CRYPTO", severity:"High"}]`（random.choice 不是密码学安全的随机源）

---

## 合规示例（无漏洞）
- 参数化查询：`db.execute('... WHERE id = %s', (user_id,))` ✓
- bcrypt 密码验证：`bcrypt.checkpw(plain.encode(), hashed.encode())` ✓
- 无硬编码密钥，无 pickle，无 shell=True ✓
