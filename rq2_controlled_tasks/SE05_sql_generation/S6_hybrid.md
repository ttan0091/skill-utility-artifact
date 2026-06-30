---
name: sql-generation
description: Generate SQL queries for AcmeCorp following our internal SQL conventions with reference examples and a query template.
---

# AcmeCorp SQL Generation Guide (Hybrid)

This skill combines our SQL philosophy, an exhaustive rules table, reference examples, a query template, and anti-pattern callouts. Read all sections before generating.

## Philosophy

SQL written at AcmeCorp lives inside data pipelines, dashboards, and APIs for years. The conventions below exist to make queries explicit, safe under schema evolution, and portable across our DB engines (SQLite for tests, PostgreSQL in production). Apply every rule.

## Rules Reference

| Rule ID | Requirement |
|---------|-------------|
| RULE_KEYWORD_CASE | SQL keywords UPPERCASE; tables/columns/aliases lowercase snake_case |
| RULE_NO_SELECT_STAR | NEVER `SELECT *`; enumerate columns explicitly (COUNT(*) is allowed) |
| RULE_EXPLICIT_JOIN | NEVER implicit join (`FROM a, b WHERE...`); use INNER/LEFT/RIGHT/FULL OUTER JOIN with ON |
| RULE_LEFT_JOIN_DEFAULT | LEFT JOIN for nullable relationships; INNER JOIN only when both sides guaranteed |
| RULE_QUALIFIED_COLUMNS | Multi-table query: every column qualified with table/alias |
| RULE_ORDER_BY_EXPLICIT | Ranking concepts (top, first, latest, most) → explicit ORDER BY; pair LIMIT with ORDER BY always |
| RULE_NO_TRAILING_SEMICOLON | Single statement, no trailing `;` |
| RULE_GROUP_BY_COMPLETE | Aggregate query: every non-aggregate SELECT column appears in GROUP BY |
| RULE_COMMENT_FORBIDDEN | No `--` or `/* */` comments in output |
| RULE_DISTINCT_FORBIDDEN | NEVER use `DISTINCT` — use `GROUP BY <columns>` for deduplication |
| RULE_AGGREGATE_ALIAS_REQUIRED | Every aggregate `COUNT/SUM/AVG/MIN/MAX` in SELECT must be followed by `AS <snake_case_alias>` |
| RULE_NO_USING_CLAUSE | JOINs use `ON <left.col> = <right.col>`; NEVER `USING(col)` |

## Query Template

```sql
SELECT <columns_or_aggregates>
FROM <primary_table> AS <alias>
<JOIN_TYPE> JOIN <secondary_table> AS <alias>
  ON <alias>.<col> = <alias>.<col>
WHERE <filter_conditions>
GROUP BY <non_aggregate_columns>
HAVING <aggregate_filter>
ORDER BY <ranking_column> <ASC|DESC>
LIMIT <n>
```

## Reference Examples

### Example A: Single-table + ORDER BY + LIMIT

```sql
SELECT name, price
FROM products
WHERE category = 'electronics'
ORDER BY price DESC
LIMIT 10
```

### Example B: LEFT JOIN preserving parents without children

```sql
SELECT c.name, COUNT(o.id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY order_count DESC
```

### Example C: Three-table aggregation chain

```sql
SELECT o.name, SUM(p.amount) AS total_paid
FROM organizations AS o
INNER JOIN invoices AS i
  ON i.org_id = o.id
INNER JOIN payments AS p
  ON p.invoice_id = i.id
WHERE p.status = 'completed'
GROUP BY o.id, o.name
ORDER BY total_paid DESC
LIMIT 20
```

### Example D: Correlated subquery

```sql
SELECT e.id, e.name, e.salary
FROM employees AS e
WHERE e.salary > (SELECT AVG(e2.salary) FROM employees AS e2 WHERE e2.department_id = e.department_id)
ORDER BY e.salary DESC
```

## Anti-Patterns (DO NOT WRITE)

```sql
-- ❌ SELECT * — drift risk, downstream breakage
SELECT * FROM users WHERE id = 1

-- ❌ Implicit join — Cartesian product if WHERE forgotten
SELECT u.name, o.total FROM users u, orders o WHERE u.id = o.user_id

-- ❌ Lowercase keywords
select name from users where plan = 'pro'

-- ❌ LIMIT without ORDER BY — non-deterministic
SELECT name FROM users LIMIT 5

-- ❌ INNER JOIN where LEFT JOIN expected (drops users with no orders)
SELECT u.name, o.total FROM users u INNER JOIN orders o ON o.user_id = u.id

-- ❌ Unqualified column in multi-table query
SELECT name, total FROM users JOIN orders ON orders.user_id = users.id

-- ❌ Trailing semicolon
SELECT name FROM users;

-- ❌ Inline comment
SELECT name FROM users -- get all names

-- ❌ GROUP BY missing non-aggregate columns
SELECT name, COUNT(*) FROM users GROUP BY id

-- ❌ DISTINCT keyword (banned at AcmeCorp) — use GROUP BY instead
SELECT DISTINCT category FROM products

-- ❌ Aggregate without AS alias
SELECT user_id, COUNT(*) FROM orders GROUP BY user_id

-- ❌ USING(col) shorthand (banned at AcmeCorp) — use ON
SELECT u.name, o.total FROM users u INNER JOIN orders o USING (user_id)
```

### Correct forms for the above

```sql
-- ✓ Dedup with GROUP BY
SELECT category FROM products GROUP BY category

-- ✓ Aggregate with AS alias
SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id

-- ✓ JOIN with ON
SELECT u.name, o.total FROM users AS u INNER JOIN orders AS o ON o.user_id = u.id
```

## Process

1. Identify tables involved from schema
2. Identify join relationships:
   - Nullable foreign key or "all X with Y (if any)" wording → LEFT JOIN
   - Guaranteed by NOT NULL FK or explicit "X having Y" → INNER JOIN
3. List exact columns required; qualify with alias if multi-table
4. Add filters (WHERE)
5. Add aggregations if needed (GROUP BY + optional HAVING)
6. Add ordering if requirement implies ranking (ORDER BY); add LIMIT if N specified
7. Final check: uppercase keywords, no `*`, no implicit join, no trailing `;`, no comments

## Output Format

Output ONLY the SQL query — no markdown fences, no comments, no explanatory text, no trailing semicolon.
