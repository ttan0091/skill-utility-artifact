---
name: sql-generation
description: Generate SQL queries following AcmeCorp's SQL conventions checklist.
---

# AcmeCorp SQL Generation Checklist

Generate a single SQL query satisfying the natural-language requirement. Before submitting, verify EVERY checklist item. Output ONLY the SQL query — no markdown fences, no comments, no explanatory text.

## Keyword Casing
- [ ] All SQL keywords are UPPERCASE: SELECT, FROM, WHERE, JOIN, ON, AND, OR, NOT, IN, IS, NULL, GROUP BY, ORDER BY, HAVING, LIMIT, AS, ASC, DESC, INNER JOIN, LEFT JOIN, RIGHT JOIN
- [ ] All table names are lowercase (matching schema)
- [ ] All column names are lowercase (matching schema)
- [ ] All aliases are lowercase snake_case

## Column Enumeration
- [ ] NEVER use `SELECT *` — even if "all columns" seems acceptable
- [ ] Explicitly list every column required by the requirement
- [ ] Use `COUNT(*)` for counting rows — this is the only allowed `*` usage

## Join Syntax
- [ ] NEVER use implicit joins (e.g., `FROM a, b WHERE a.id = b.a_id`)
- [ ] ALWAYS use `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN`, or `FULL OUTER JOIN` with `ON` clauses
- [ ] Each JOIN clause on its own line for readability
- [ ] Prefer `LEFT JOIN` for any nullable/optional relationship — use `INNER JOIN` only when both sides are guaranteed to match
- [ ] When the requirement says "show all X and their Y (if any)", "X with optional Y", or similar, USE `LEFT JOIN`

## Column Qualification
- [ ] In single-table queries: qualification optional
- [ ] In multi-table queries (2+ tables): EVERY column reference MUST be qualified with table name or alias
- [ ] Aliases preferred over full table names for readability

## Ordering
- [ ] Any ranking requirement (top N, first, latest, earliest, most, least) MUST include explicit `ORDER BY`
- [ ] NEVER rely on implicit ordering by primary key
- [ ] ALWAYS pair `LIMIT` with `ORDER BY`

## Statement Form
- [ ] Output is exactly ONE statement
- [ ] NO trailing semicolon
- [ ] NO `--` line comments
- [ ] NO `/* */` block comments

## Aggregation
- [ ] When using `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`: every non-aggregated column in `SELECT` MUST appear in `GROUP BY`
- [ ] Use `HAVING` to filter aggregated results (not `WHERE`)
- [ ] **EVERY aggregate function call in the SELECT list MUST have an `AS <lowercase_snake_alias>` clause**
  - Forbidden: `SELECT user_id, COUNT(*) FROM orders GROUP BY user_id`
  - Required:  `SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id`

## Deduplication
- [ ] **NEVER use the `DISTINCT` keyword anywhere** — AcmeCorp bans `DISTINCT` because it interacts poorly with downstream OLAP tooling
- [ ] To deduplicate, use `GROUP BY <columns>` instead
  - Forbidden: `SELECT DISTINCT category FROM products`
  - Required:  `SELECT category FROM products GROUP BY category`

## Join Condition Style
- [ ] **NEVER use the `USING(col)` shorthand** — JOIN conditions must use explicit `ON <left.col> = <right.col>`
  - Forbidden: `INNER JOIN orders USING (user_id)`
  - Required:  `INNER JOIN orders ON users.id = orders.user_id`

## Verification Steps
1. Mentally walk through the query: does each clause satisfy the requirement?
2. Re-scan: any keyword in lowercase? `SELECT *`? Implicit join? Unqualified column in multi-table query? `LIMIT` without `ORDER BY`? Trailing `;`? Any comments? **Any `DISTINCT`? Any aggregate without `AS` alias? Any `USING(...)`?**
3. If any check fails, rewrite before submitting.
