---
name: sql-generation
description: Generate SQL queries for AcmeCorp by following these reference examples.
---

# AcmeCorp SQL Generation — Reference Examples

Study these reference queries carefully. Your generated SQL must follow the same patterns exactly.

---

## Example 1: Single-table SELECT with WHERE + ORDER BY

**Schema**:
```sql
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, plan TEXT, signup_date TEXT);
```
**Requirement**: List name and email of users on the 'pro' plan, ordered by signup_date ascending.

**Generated SQL**:
```sql
SELECT name, email
FROM users
WHERE plan = 'pro'
ORDER BY signup_date ASC
```

---

## Example 2: Top-N with ORDER BY + LIMIT

**Schema**:
```sql
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL, category TEXT);
```
**Requirement**: Return the 5 most expensive products' names and prices.

**Generated SQL**:
```sql
SELECT name, price
FROM products
ORDER BY price DESC
LIMIT 5
```

---

## Example 3: LEFT JOIN for "all X with their Y (if any)"

**Schema**:
```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL, status TEXT);
```
**Requirement**: For every customer in 'US', show their name and the total of their most recent paid order (NULL if none).

**Generated SQL**:
```sql
SELECT c.name, o.total
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.id AND o.status = 'paid'
WHERE c.country = 'US'
ORDER BY c.name ASC
```

(Use LEFT JOIN because customers may have no paid orders. All multi-table columns qualified with aliases.)

---

## Example 4: Aggregation with GROUP BY + HAVING

**Schema**:
```sql
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL, created_at TEXT);
```
**Requirement**: For each customer, return customer_id and total spend, only for customers whose total spend exceeds 1000, ordered by total spend descending.

**Generated SQL**:
```sql
SELECT customer_id, SUM(total) AS total_spend
FROM orders
GROUP BY customer_id
HAVING SUM(total) > 1000
ORDER BY total_spend DESC
```

---

## Example 5: Three-table join with qualified columns

**Schema**:
```sql
CREATE TABLE organizations (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE users (id INTEGER PRIMARY KEY, org_id INTEGER, name TEXT);
CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER, event_type TEXT, occurred_at TEXT);
```
**Requirement**: Count how many 'login' events occurred per organization. Show org name and count, ordered by count descending.

**Generated SQL**:
```sql
SELECT o.name, COUNT(e.id) AS login_count
FROM organizations AS o
LEFT JOIN users AS u
  ON u.org_id = o.id
LEFT JOIN events AS e
  ON e.user_id = u.id AND e.event_type = 'login'
GROUP BY o.id, o.name
ORDER BY login_count DESC
```

(LEFT JOIN preserves orgs with no users and orgs with users but no logins. All columns qualified.)

---

## Example 6: Subquery for "above average"

**Schema**:
```sql
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL, category TEXT);
```
**Requirement**: List names and prices of products priced above the average price across all products.

**Generated SQL**:
```sql
SELECT name, price
FROM products
WHERE price > (SELECT AVG(price) FROM products)
ORDER BY price DESC
```

---

## Example 7: Deduplication — GROUP BY instead of DISTINCT

**Schema**:
```sql
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT);
```
**Requirement**: List all unique categories that appear in the products table.

**Generated SQL** (note: NO `DISTINCT`):
```sql
SELECT category
FROM products
GROUP BY category
ORDER BY category ASC
```

(WRONG would be `SELECT DISTINCT category FROM products` — AcmeCorp bans `DISTINCT`. Use `GROUP BY` to deduplicate.)

---

## Example 8: Aggregate alias required + JOIN with ON (not USING)

**Schema**:
```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE invoices (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
```
**Requirement**: For each customer, return their name and the total of their invoices, ordered by total desc.

**Generated SQL**:
```sql
SELECT c.name, SUM(i.amount) AS total_amount
FROM customers AS c
INNER JOIN invoices AS i
  ON i.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY total_amount DESC
```

(WRONG would be: `INNER JOIN invoices USING (customer_id)` — USING is banned. WRONG would also be: `SELECT c.name, SUM(i.amount) FROM ...` — every aggregate must have an `AS <alias>` clause.)

---

## Recurring patterns

- Multi-table queries → use aliases (`AS u`, `AS o`) and qualify every column
- Single-table queries → bare column names are fine
- Optional/nullable relationships → `LEFT JOIN`
- Required/non-null relationships → `INNER JOIN`
- Ranking concepts → always `ORDER BY` + (optional) `LIMIT`
- Aggregation → list every non-aggregate column in `GROUP BY`
- **Every aggregate `COUNT(...)`/`SUM(...)`/`AVG(...)`/`MIN(...)`/`MAX(...)` must have an `AS <snake_case_alias>` immediately after**
- **NEVER use `DISTINCT` — use `GROUP BY` to deduplicate**
- **JOINs use `ON <left.col> = <right.col>` — never `USING(...)`**
- Single-line short queries OK; multi-clause queries → one clause per line
- No trailing semicolon. No comments.

Now generate the requested query following these patterns.
