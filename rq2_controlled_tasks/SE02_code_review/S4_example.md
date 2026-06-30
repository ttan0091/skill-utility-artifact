---
name: code-review
description: 按公司编码规范检查 Python 代码片段的违规项。
---

# 编码规范检查

8 类违规：NAMING（非 snake_case 函数名）、MAGIC_NUMBER（0/1 以外的字面量数字）、DB_EXCEPTION（db./cursor./session. 无 try/except）、NO_PRINT（使用 print()）、TYPE_HINT（无返回类型注解 ->）、DOCSTRING（无 docstring）、HARDCODED_CONFIG（硬编码 URL/hostname/超时）、FUNCTION_LENGTH（函数体超 30 行）。

## 示例 1：多重违规
```python
def getUserAge(user_id):
    result = db.query('SELECT birth_date FROM users WHERE id = ?', user_id)
    age = (datetime.now() - result.birth_date).days / 365
    return age
```
分析：`getUserAge` 是 camelCase → NAMING；`365` 是魔法数字 → MAGIC_NUMBER；`db.query` 无 try/except → DB_EXCEPTION；无 `->` 返回注解 → TYPE_HINT；无 docstring → DOCSTRING
**输出：{violations: ["NAMING","MAGIC_NUMBER","DB_EXCEPTION","TYPE_HINT","DOCSTRING"], pass: false}**

## 示例 2：完全合规
```python
def calculate_discount(price: float, rate: float) -> float:
    """Calculate discount amount for given price and rate."""
    return price * rate
```
分析：snake_case ✓；无魔法数字 ✓；无 db 操作 ✓；无 print ✓；有 -> float ✓；有 docstring ✓；无硬编码配置 ✓；函数体 1 行 ✓
**输出：{violations: [], pass: true}**

## 示例 3：HARDCODED_CONFIG + NO_PRINT
```python
def fetch_user_data(user_id: int) -> dict:
    """Fetch user data from external service."""
    url = "https://api.internal.company.com/users"
    response = requests.get(f"{url}/{user_id}")
    print(f"Fetched user {user_id}")
    return response.json()
```
分析：硬编码 HTTPS URL → HARDCODED_CONFIG；使用 print() → NO_PRINT；其余合规
**输出：{violations: ["NO_PRINT","HARDCODED_CONFIG"], pass: false}**

## 示例 4：DB_EXCEPTION（有 db. 但无 try/except）
```python
def get_account_balance(account_id: int) -> float:
    """Retrieve account balance from database."""
    row = db.execute('SELECT balance FROM accounts WHERE id = %s', (account_id,))
    return row.balance
```
分析：`db.execute` 在 try 之外 → DB_EXCEPTION；其余合规（有类型注解、有 docstring、snake_case）
**输出：{violations: ["DB_EXCEPTION"], pass: false}**

## 示例 5：NAMING 但 DB_EXCEPTION 合规（有 try/except）
```python
def ProcessPayment(order_id: int, amount: float) -> bool:
    """Process payment for given order."""
    try:
        result = db.execute('INSERT INTO payments VALUES (%s, %s)', (order_id, amount))
        return result.success
    except Exception as e:
        logger.error(f'Payment failed: {e}')
        return False
```
分析：PascalCase → NAMING；db.execute 在 try/except 内 → DB_EXCEPTION 合规；其余合规
**输出：{violations: ["NAMING"], pass: false}**
