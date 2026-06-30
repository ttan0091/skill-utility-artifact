---
name: sql-generation
description: Generate SQL queries for AcmeCorp using this query template skeleton.
---

# AcmeCorp SQL Generation — Query Template

Fill in this template skeleton for every SQL query. Output only the final query with all placeholders replaced.

```sql
SELECT <COL_1>, <COL_2>, ..., <AGGREGATE>(<COL>) AS <alias>
FROM <PRIMARY_TABLE> AS <alias>
<JOIN_TYPE> JOIN <SECONDARY_TABLE> AS <alias>
  ON <alias>.<col> = <alias>.<col>
<JOIN_TYPE> JOIN <TERTIARY_TABLE> AS <alias>
  ON <alias>.<col> = <alias>.<col>
WHERE <alias>.<col> <OP> <VALUE>
  AND <alias>.<col> <OP> <VALUE>
GROUP BY <alias>.<col>, <alias>.<col>
HAVING <AGGREGATE>(<COL>) <OP> <VALUE>
ORDER BY <COL_OR_ALIAS> <DIRECTION>
LIMIT <N>
```

## Placeholder substitution rules

| Placeholder | Rule |
|-------------|------|
| `<COL_1>, <COL_2>` | Enumerate every column required — NEVER `SELECT *`. Qualify with alias if multi-table. |
| `<AGGREGATE>` | One of: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` |
| `<PRIMARY_TABLE> AS <alias>` | Alias every table; lowercase snake_case aliases |
| `<JOIN_TYPE>` | `LEFT` if relationship is nullable/optional or requirement says "all X with their Y (if any)"; `INNER` only when both sides guaranteed non-empty |
| `<OP>` | `=`, `<`, `>`, `<=`, `>=`, `!=`, `IN`, `IS NULL`, `IS NOT NULL`, `LIKE` |
| `<DIRECTION>` | `ASC` or `DESC` |

## Omission rules

- Omit JOIN lines if single-table query
- Omit WHERE if no filtering
- Omit GROUP BY if no aggregation
- Omit HAVING if no aggregate filter
- Omit ORDER BY if no ranking
- Omit LIMIT if no row cap

## Hard rules (apply AFTER template fill-in)

1. All SQL keywords → UPPERCASE (SELECT, FROM, WHERE, JOIN, ON, AND, OR, NOT, IN, IS, NULL, GROUP BY, ORDER BY, HAVING, LIMIT, AS, ASC, DESC, INNER, LEFT, RIGHT, OUTER)
2. All table/column names → lowercase (matching schema)
3. NEVER `SELECT *` (use explicit columns)
4. NEVER implicit join (`FROM a, b WHERE ...`)
5. Multi-table query (2+ tables) → every column qualified by alias
6. `LIMIT` MUST be paired with `ORDER BY`
7. NO trailing semicolon
8. NO comments (`--` or `/* */`)
9. Aggregate query → every non-aggregate column in `SELECT` MUST appear in `GROUP BY`
10. **NEVER use `DISTINCT`** — use `GROUP BY <columns>` instead for deduplication
11. **EVERY aggregate function call MUST be followed by `AS <snake_case_alias>`** (no bare `COUNT(*)` / `SUM(x)` / `AVG(x)` / `MIN(x)` / `MAX(x)` in the SELECT list)
12. **NEVER use `USING(col)` in JOINs** — always `ON <left.col> = <right.col>`

## Substitution example

Requirement: "Top 5 customers by total spend in 2024 with at least 3 orders"

Template fill-in:
```sql
SELECT c.name, SUM(o.total) AS total_spend, COUNT(o.id) AS order_count
FROM customers AS c
INNER JOIN orders AS o
  ON o.customer_id = c.id
WHERE o.created_at >= '2024-01-01'
  AND o.created_at < '2025-01-01'
GROUP BY c.id, c.name
HAVING COUNT(o.id) >= 3
ORDER BY total_spend DESC
LIMIT 5
```

Now apply the template to generate the requested query.
