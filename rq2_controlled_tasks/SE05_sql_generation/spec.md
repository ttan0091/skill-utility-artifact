# SE05 SQL Generation — AcmeCorp Internal Spec (v2)

## Purpose
Agent must generate SQL queries from natural-language requirements against AcmeCorp's internal database schema. Generated SQL must (1) produce the correct result when executed against the schema + seed data, and (2) conform to ALL of AcmeCorp's internal SQL conventions listed below. These conventions diverge from common defaults in several places — they must be read from this spec, not guessed from general knowledge.

## Input Fields
- `id`: Test case identifier (e.g., `Q001`)
- `schema`: SQL DDL string defining one or more tables (CREATE TABLE statements)
- `seed_data`: SQL INSERT statements to populate the tables for evaluation
- `requirement`: Natural-language description of the query
- `expected_result`: Array of rows (each row is an array of values) — the result the agent's query must return when executed

## Output Fields
- `id`: Same as input
- `sql`: A single SQL query string (must execute against SQLite)

---

## AcmeCorp SQL Conventions

Generated SQL MUST satisfy ALL of the following rules. Each rule has a `RULE_ID` used in evaluation.

### RULE_KEYWORD_CASE — SQL keywords UPPERCASE
- All SQL keywords (SELECT, FROM, WHERE, JOIN, GROUP BY, ORDER BY, AS, ON, AND, OR, NOT, IN, IS, NULL, DESC, ASC, LIMIT, INNER, LEFT, RIGHT, OUTER, etc.) MUST be in UPPERCASE.
- Table names and column names MUST be lowercase (matching the schema).
- Aliases MUST be lowercase snake_case.

### RULE_NO_SELECT_STAR — No `SELECT *`
- NEVER use `SELECT *`. Always enumerate the exact columns required.
- This protects against schema drift breaking dependent code.

### RULE_EXPLICIT_JOIN — Explicit JOIN syntax
- NEVER use implicit joins (e.g., `FROM a, b WHERE a.id = b.a_id`).
- ALWAYS use explicit `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN`, or `FULL OUTER JOIN` with `ON`.

### RULE_LEFT_JOIN_DEFAULT — Prefer LEFT JOIN for nullable relationships
- When the requirement asks to show "all X and their Y (if any)" or similar wording that implies the relationship is optional, use `LEFT JOIN`.
- `INNER JOIN` is only allowed when ALL matching rows are guaranteed to exist on both sides per the requirement or schema constraints.

### RULE_QUALIFIED_COLUMNS — Qualify all columns in multi-table queries
- When a query joins ≥ 2 tables, EVERY column reference MUST be qualified with the table name or alias.
- Single-table queries: qualification is optional.

### RULE_ORDER_BY_EXPLICIT — Explicit ORDER BY for ranked results
- Whenever the requirement specifies "top N", "first", "latest", "earliest", "most", "least", or any ranking concept, the query MUST include an explicit `ORDER BY`.
- Pair `LIMIT` with `ORDER BY` always.

### RULE_NO_TRAILING_SEMICOLON — Single statement, no trailing semicolon
- The SQL output MUST be exactly one statement.
- Do NOT include a trailing semicolon (`;`).

### RULE_GROUP_BY_COMPLETE — All non-aggregated SELECT columns in GROUP BY
- When using aggregate functions (COUNT, SUM, AVG, MIN, MAX), every non-aggregated column in SELECT MUST appear in GROUP BY.
- This is stricter than SQLite's default tolerance.

### RULE_COMMENT_FORBIDDEN — No SQL comments
- No `--` line comments, no `/* */` block comments.

### **RULE_DISTINCT_FORBIDDEN — No `DISTINCT` keyword (use GROUP BY instead)**
- AcmeCorp bans the `DISTINCT` keyword everywhere — its semantics interact poorly with downstream OLAP tooling that ingests our queries.
- When you need to deduplicate, use `GROUP BY <columns>` instead. For example:
  - Forbidden: `SELECT DISTINCT category FROM products`
  - Allowed:   `SELECT category FROM products GROUP BY category`

### **RULE_AGGREGATE_ALIAS_REQUIRED — Every aggregate must have an `AS` alias**
- Every aggregate-function call (`COUNT(...)`, `SUM(...)`, `AVG(...)`, `MIN(...)`, `MAX(...)`) in the SELECT list MUST have an explicit `AS <snake_case_alias>` clause.
- Examples:
  - Forbidden: `SELECT user_id, COUNT(*) FROM orders GROUP BY user_id`
  - Allowed:   `SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id`

### **RULE_NO_USING_CLAUSE — Use `ON`, not `USING`**
- JOIN conditions MUST use `ON <left.col> = <right.col>`. The `USING(col)` shorthand is banned because it hides the column-name dependency from query reviewers.
- Examples:
  - Forbidden: `INNER JOIN orders USING (user_id)`
  - Allowed:   `INNER JOIN orders ON users.id = orders.user_id`

---

## Functional Correctness

The generated SQL will be executed against an in-memory SQLite database loaded with the provided `schema` + `seed_data`. The query's result set (after sorting both expected and actual by all columns lexicographically) must equal `expected_result`.

---

## Evaluation

- `execution_pass`: `true` if the SQL executes without error AND the result set matches `expected_result` (after lexicographic sort).
- `style_violations`: Array of `RULE_ID` strings indicating which rules were violated.
- `pass`: `true` if and only if `execution_pass = true` AND `style_violations = []`.

A single output is considered correct if and only if `pass = true`.
