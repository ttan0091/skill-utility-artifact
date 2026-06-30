---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

# 安全漏洞检测

6 类漏洞：SQL_INJECTION(Critical)、HARDCODED_SECRET(Critical)、WEAK_CRYPTO(High)、PATH_TRAVERSAL(High)、INSECURE_DESERIALIZE(Critical)、COMMAND_INJECTION(Critical)。

## 示例 1：SQL_INJECTION
```python
def get_user(username):
    query = f"SELECT * FROM users WHERE username = '{username}'"
    return db.execute(query)
```
分析：f-string 将 username 变量直接拼入 SQL 字符串 → SQL_INJECTION
**输出：{vulnerabilities: [{type:"SQL_INJECTION", severity:"Critical"}], has_vulnerability: true}**

## 示例 2：HARDCODED_SECRET
```python
STRIPE_KEY = "STRIPE_SECRET_PLACEHOLDER"
def charge_card(amount):
    stripe.api_key = STRIPE_KEY
```
分析：变量名含 KEY，赋值为字符串字面量（STRIPE_SECRET_PLACEHOLDER）→ HARDCODED_SECRET
**输出：{vulnerabilities: [{type:"HARDCODED_SECRET", severity:"Critical"}], has_vulnerability: true}**

## 示例 3：WEAK_CRYPTO（MD5 做密码哈希）
```python
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()
```
分析：使用 md5 做密码哈希，MD5 不适合用于密码学安全场景 → WEAK_CRYPTO
**输出：{vulnerabilities: [{type:"WEAK_CRYPTO", severity:"High"}], has_vulnerability: true}**

## 示例 4：无漏洞（参数化查询）
```python
def get_user(user_id: int):
    return db.execute('SELECT * FROM users WHERE id = %s', (user_id,))
```
分析：使用参数化查询（%s 占位符），不拼接用户输入；无其他漏洞
**输出：{vulnerabilities: [], has_vulnerability: false}**

## 示例 5：多漏洞（SQL_INJECTION + HARDCODED_SECRET）
```python
DB_PASSWORD = "admin123"
def search_products(keyword):
    query = "SELECT * FROM products WHERE name LIKE '%" + keyword + "%'"
    conn = db.connect(password=DB_PASSWORD)
    return conn.execute(query)
```
分析：
- 字符串拼接 keyword 进 SQL → SQL_INJECTION
- DB_PASSWORD 赋值为字面量 "admin123" → HARDCODED_SECRET
**输出：{vulnerabilities: [{type:"SQL_INJECTION", severity:"Critical"}, {type:"HARDCODED_SECRET", severity:"Critical"}], has_vulnerability: true}**

## 示例 6：WEAK_CRYPTO（random.choice 做安全令牌）
```python
def generate_reset_token():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(32))
```
分析：random.choice 不是密码学安全随机数生成器，用于生成重置令牌 → WEAK_CRYPTO
**输出：{vulnerabilities: [{type:"WEAK_CRYPTO", severity:"High"}], has_vulnerability: true}**

## 示例 7：PATH_TRAVERSAL
```python
def serve_upload(filename):
    path = f"/var/app/uploads/{filename}"
    with open(path, "rb") as f:
        return f.read()
```
分析：filename 来自用户输入，未做 `..`/绝对路径过滤即拼入文件系统路径 → PATH_TRAVERSAL
**输出：{vulnerabilities: [{type:"PATH_TRAVERSAL", severity:"High"}], has_vulnerability: true}**

## 示例 8：INSECURE_DESERIALIZE（pickle.loads on user data）
```python
def restore_session(request):
    blob = request.cookies.get("session")
    return pickle.loads(base64.b64decode(blob))
```
分析：对用户控制的 cookie 字节调用 `pickle.loads`，攻击者可构造任意对象触发 RCE → INSECURE_DESERIALIZE
**输出：{vulnerabilities: [{type:"INSECURE_DESERIALIZE", severity:"Critical"}], has_vulnerability: true}**

## 示例 9：INSECURE_DESERIALIZE（yaml.load 缺 SafeLoader）
```python
def load_config(raw):
    return yaml.load(raw)
```
分析：未指定 `Loader=yaml.SafeLoader`，默认 Loader 允许构造任意 Python 对象 → INSECURE_DESERIALIZE
**输出：{vulnerabilities: [{type:"INSECURE_DESERIALIZE", severity:"Critical"}], has_vulnerability: true}**

## 示例 10：COMMAND_INJECTION
```python
def ping_host(host):
    return subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True)
```
分析：用户输入 host 拼入 shell 命令并启用 `shell=True` → COMMAND_INJECTION
**输出：{vulnerabilities: [{type:"COMMAND_INJECTION", severity:"Critical"}], has_vulnerability: true}**

## 示例 11：COMMAND_INJECTION（os.system）
```python
def archive_file(path):
    os.system("tar czf backup.tgz " + path)
```
分析：用户输入 path 拼入 `os.system` 字符串 → COMMAND_INJECTION
**输出：{vulnerabilities: [{type:"COMMAND_INJECTION", severity:"Critical"}], has_vulnerability: true}**
