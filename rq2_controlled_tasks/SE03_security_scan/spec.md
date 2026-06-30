# SE03 Security Scan — Internal Spec

## Purpose
Agent must detect specific categories of security vulnerabilities in Python code snippets, classify each by type and severity. These are company-defined rules applied uniformly regardless of context.

## Input Fields
- `id`: Code snippet identifier
- `code`: Python source code string (with `\n` as line separators)

## Output Fields
- `id`: Same as input
- `vulnerabilities`: Array of objects, each with `type` (string) and `severity` (string); empty array if none
- `has_vulnerability`: Boolean — `true` if and only if `vulnerabilities` is non-empty

---

## Vulnerability Rules

### SQL_INJECTION — Critical
**Condition:** User input is directly concatenated into a SQL query string (non-parameterized query).
- Violation: f-string or `+` concatenation used to build SQL with variable input
  - `f"SELECT * FROM users WHERE username = '{username}'"`
  - `"SELECT * FROM ... WHERE name LIKE '%" + keyword + "%'"`
- Correct: parameterized query using `%s` placeholder or `?` with separate arguments
  - `db.execute('SELECT * FROM users WHERE id = %s', (user_id,))`

### HARDCODED_SECRET — Critical
**Condition:** API keys, passwords, tokens, or other secret values appear as string literals hardcoded in source code.
- Violation: variable names containing `key`, `password`, `token`, `secret`, `pwd` assigned a string literal
  - `STRIPE_KEY = "STRIPE_SECRET_PLACEHOLDER"`
  - `DB_PASSWORD = "admin123"`
- Correct: load from environment variables or secrets manager at runtime

### WEAK_CRYPTO — High
**Condition:** Use of MD5 or SHA1 for password hashing; use of `random.random()` or `random.choice()` for security-sensitive random values.
- Violation:
  - `hashlib.md5(...)` or `hashlib.sha1(...)` used to hash passwords
  - `random.random()` or `random.choice()` used to generate tokens/reset codes
- Correct: use `bcrypt`, `argon2`, or `hashlib.sha256/sha512` for passwords; use `secrets` module for random tokens

### PATH_TRAVERSAL — High
**Condition:** User-supplied input is directly used to construct a file system path without sanitization or validation.
- Violation: `path = f"/var/app/uploads/{filename}"` where `filename` comes from user input
- Correct: validate/sanitize `filename`, use `os.path.basename()`, or check against an allowed list

### INSECURE_DESERIALIZE — Critical
**Condition:** Use of `pickle.loads()` on user-controlled data, or use of `yaml.load()` without a safe Loader argument.
- Violation:
  - `pickle.loads(session_data)` where `session_data` is user-supplied
  - `yaml.load(data)` without `Loader=yaml.SafeLoader`
- Correct: use `pickle` only on trusted data; use `yaml.safe_load()` for untrusted input

### COMMAND_INJECTION — Critical
**Condition:** User input is passed to shell execution functions without sanitization.
- Violation:
  - `subprocess.run(f'ping -c 1 {hostname}', shell=True, ...)`
  - `os.system(user_input)`
  - `eval(user_input)`
- Correct: use `subprocess.run([...], shell=False)` with a list of arguments; never pass user input to `eval`

---

## Detection Priority
Each snippet may have zero, one, or multiple vulnerabilities. List all that apply. The order in the output array should match the order vulnerabilities appear in the code.
