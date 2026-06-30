---
name: sql-generation
description: Generate SQL queries for AcmeCorp following our internal SQL philosophy.
---

# AcmeCorp SQL Generation Guide

A SQL query at AcmeCorp is not just a way to fetch data — it's a long-lived contract. The query you write today will run inside data pipelines, dashboards, alerting rules, and downstream APIs for months or years. Our conventions exist to make queries explicit, safe, and resilient to schema evolution.

## Why Keywords Are Uppercase

Keywords in UPPERCASE and identifiers in lowercase create immediate visual contrast. When scanning hundreds of lines of analytics SQL, the eye can quickly find the structural elements (SELECT, FROM, WHERE, JOIN) without parsing each word. Mixed-case keywords like `Select` or `WHere` create noise. Lowercase identifiers honor the convention used in our schema definitions.

## Why `SELECT *` Is Banned

`SELECT *` works today, breaks tomorrow. When the schema gains a new column, every consumer of the query receives unexpected data — and our serialization layer (JSON, CSV exports) may fail or leak fields the consumer wasn't ready for. Explicitly listing columns documents the query's intent and protects downstream systems from drift.

The exception is `COUNT(*)`, which is a row-count function rather than a column wildcard.

## Why Joins Must Be Explicit

The implicit join syntax `FROM a, b WHERE a.id = b.a_id` is a relic. It's harder to read, doesn't distinguish join conditions from filter predicates, and silently degenerates to a Cartesian product if you forget the WHERE clause. Always use `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN`, or `FULL OUTER JOIN` with explicit `ON` clauses.

Place each JOIN on its own line so the reader can see the table relationships at a glance.

## Why We Prefer LEFT JOIN

`INNER JOIN` silently drops rows when the right side has no match. If the schema permits a nullable foreign key, or if the requirement says "show all X with their Y (if any)", using `INNER JOIN` is a bug — it produces fewer rows than the user expected and they may not notice. Default to `LEFT JOIN` and switch to `INNER JOIN` only when both sides are guaranteed by schema constraints (NOT NULL FK with referential integrity).

## Why Multi-Table Columns Must Be Qualified

In a single-table query, `SELECT id, name FROM users` is unambiguous. In a multi-table query, the same `id` could come from any joined table — and if two tables both have an `id` column, the unqualified reference becomes ambiguous, sometimes silently picking the wrong one. Always qualify columns with the table name or alias in multi-table queries.

## Why Ranking Requires Explicit ORDER BY

`SELECT ... LIMIT 5` without `ORDER BY` returns five arbitrary rows. The database engine may return them in primary-key order, insertion order, storage order, or any order it likes — and that order can change between versions or with index changes. When the requirement mentions top, first, latest, or any ranking concept, an explicit `ORDER BY` is non-negotiable. Always pair `LIMIT` with `ORDER BY`.

## Why No Trailing Semicolons or Comments

The SQL you generate may be embedded as a subquery, passed through a templating layer, or wrapped in a CTE. A trailing semicolon breaks such embedding. Inline comments (`--`, `/* */`) can interact strangely with parameter substitution and template engines. Keep the output a single clean statement, no terminator, no comments.

## Aggregation Strictness

When a query mixes aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) with non-aggregated columns, every non-aggregated column in `SELECT` must appear in `GROUP BY`. SQLite tolerates omitting this, but PostgreSQL and MySQL strict mode reject it. Be portable.

Additionally, **every aggregate-function call in the SELECT list must be aliased with `AS <lowercase_snake_alias>`**. The reason is downstream: our metric stores read column names by string match, and an unaliased `COUNT(*)` returns a column named like `count(*)` on SQLite but `count` on PostgreSQL — a portability landmine. Always write `COUNT(*) AS order_count`, `SUM(amount) AS total_amount`, never the bare form.

## Why DISTINCT Is Banned

The `DISTINCT` keyword is forbidden at AcmeCorp. The reason is that our OLAP ingestion layer rewrites SQL into intermediate representations that don't have a clean equivalent for `SELECT DISTINCT`, and the rewrite frequently produces incorrect plans. The semantically equivalent `GROUP BY <columns>` rewrites cleanly. So replace `SELECT DISTINCT category FROM products` with `SELECT category FROM products GROUP BY category`. This is enforced even when DISTINCT would be the more natural way to express the requirement.

## Why USING(...) Is Banned

JOIN conditions must always be written as `ON <left>.col = <right>.col`. The `USING(col)` shorthand is banned because it hides the column-name dependency from query reviewers — when someone renames a column in the schema, USING-based joins silently break or change semantics, while ON-based joins fail loudly. The explicitness cost (a few extra characters) is worth the safety.

## Putting It Together

When given a natural-language requirement, walk through it in this order:
1. Identify the tables involved
2. Identify the join relationships (and whether they're nullable → LEFT or guaranteed → INNER)
3. Identify the columns to return (explicit list, qualified if multi-table)
4. Identify filters (WHERE)
5. Identify aggregations (GROUP BY + HAVING)
6. Identify ordering (ORDER BY) and limits (LIMIT, only with ORDER BY)
7. Format with uppercase keywords, no `SELECT *`, no trailing `;`, no comments

Output a single query that satisfies both the requirement and the conventions above.
