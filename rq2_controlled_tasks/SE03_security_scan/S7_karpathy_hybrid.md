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

# Karpathy Fixed Behavioral Guidelines Overlay

# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
