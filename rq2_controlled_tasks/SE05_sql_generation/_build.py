"""Build and validate the SE05 SQL generation test cases.

This script defines all 30 cases inline, executes the reference SQL
against an in-memory SQLite database (schema + seed_data), and writes
input.json and expected.json only if every case validates.

Every case is designed to require at least one AcmeCorp-specific SQL
rule, so a baseline LLM (no skill instructions) should fail it while a
skill-equipped LLM should pass it.

Category distribution:
  A) Q001-Q006: LEFT-JOIN-required cases       (LEFT_JOIN_DEFAULT, QUALIFIED_COLUMNS)
  B) Q007-Q012: Aggregate + GROUP BY cases     (AGGREGATE_ALIAS_REQUIRED, GROUP_BY_COMPLETE)
  C) Q013-Q018: Dedup cases                    (DISTINCT_FORBIDDEN)
  D) Q019-Q024: Top-N with JOIN                (QUALIFIED_COLUMNS, AGGREGATE_ALIAS_REQUIRED, ORDER_BY_EXPLICIT)
  E) Q025-Q030: Multi-table INNER JOIN cases   (NO_USING_CLAUSE, QUALIFIED_COLUMNS)
"""

import json
import os
import sqlite3
import sys
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))


def _row_to_list(row: tuple) -> list:
    out = []
    for v in row:
        if isinstance(v, float):
            out.append(round(v, 3))
        else:
            out.append(v)
    return out


def execute_sql(schema: str, seed_data: str, sql: str) -> list[list[Any]]:
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(schema)
        conn.executescript(seed_data)
        cur = conn.execute(sql)
        rows = cur.fetchall()
        return [_row_to_list(r) for r in rows]
    finally:
        conn.close()


def lex_sort(rows: list[list[Any]]) -> list[list[Any]]:
    return sorted(rows, key=lambda r: [("" if v is None else str(v)) for v in r])


CASES: list[dict[str, Any]] = []


# ============================================================
# A) LEFT-JOIN-required cases (Q001-Q006)
# Tempts baseline to use INNER JOIN because the schema looks
# join-able. Wording explicitly says "all X and their Y (if any)".
# Trips: RULE_LEFT_JOIN_DEFAULT, RULE_QUALIFIED_COLUMNS.
# ============================================================

CASES.append({
    "id": "Q001",
    "schema": (
        "CREATE TABLE users ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "email TEXT NOT NULL);"
        "CREATE TABLE orders ("
        "id INTEGER PRIMARY KEY, "
        "user_id INTEGER NOT NULL, "
        "total REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO users VALUES (1, 'Alice', 'a@x.com');"
        "INSERT INTO users VALUES (2, 'Bob', 'b@x.com');"
        "INSERT INTO users VALUES (3, 'Charlie', 'c@x.com');"
        "INSERT INTO users VALUES (4, 'Diana', 'd@x.com');"
        "INSERT INTO users VALUES (5, 'Eve', 'e@x.com');"
        "INSERT INTO orders VALUES (10, 1, 100.00);"
        "INSERT INTO orders VALUES (11, 1, 50.00);"
        "INSERT INTO orders VALUES (12, 2, 200.00);"
        "INSERT INTO orders VALUES (13, 4, 75.00);"
    ),
    "requirement": (
        "Show every user's name and any order id they placed (include "
        "users with no orders, returning NULL for the order id). "
        "Order by users.id ascending, then orders.id ascending."
    ),
    "reference_sql": (
        "SELECT u.name, o.id "
        "FROM users AS u "
        "LEFT JOIN orders AS o "
        "ON o.user_id = u.id "
        "ORDER BY u.id ASC, o.id ASC"
    ),
})

CASES.append({
    "id": "Q002",
    "schema": (
        "CREATE TABLE organizations ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "tier TEXT NOT NULL);"
        "CREATE TABLE subscriptions ("
        "id INTEGER PRIMARY KEY, "
        "org_id INTEGER NOT NULL, "
        "plan TEXT NOT NULL, "
        "active INTEGER NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO organizations VALUES (1, 'AcmeCorp', 'gold');"
        "INSERT INTO organizations VALUES (2, 'BetaInc', 'silver');"
        "INSERT INTO organizations VALUES (3, 'GammaLtd', 'gold');"
        "INSERT INTO organizations VALUES (4, 'DeltaCo', 'bronze');"
        "INSERT INTO subscriptions VALUES (10, 1, 'enterprise', 1);"
        "INSERT INTO subscriptions VALUES (11, 2, 'growth', 0);"
        "INSERT INTO subscriptions VALUES (12, 3, 'enterprise', 1);"
    ),
    "requirement": (
        "List every organization's name along with its subscription plan "
        "if it has one (NULL otherwise). Order by organizations.id ascending."
    ),
    "reference_sql": (
        "SELECT o.name, s.plan "
        "FROM organizations AS o "
        "LEFT JOIN subscriptions AS s "
        "ON s.org_id = o.id "
        "ORDER BY o.id ASC"
    ),
})

CASES.append({
    "id": "Q003",
    "schema": (
        "CREATE TABLE customers ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "country TEXT NOT NULL);"
        "CREATE TABLE invoices ("
        "id INTEGER PRIMARY KEY, "
        "customer_id INTEGER NOT NULL, "
        "amount REAL NOT NULL, "
        "issued_at TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO customers VALUES (1, 'Alice', 'US');"
        "INSERT INTO customers VALUES (2, 'Bob', 'UK');"
        "INSERT INTO customers VALUES (3, 'Charlie', 'US');"
        "INSERT INTO customers VALUES (4, 'Diana', 'DE');"
        "INSERT INTO invoices VALUES (100, 1, 500.00, '2025-01-10');"
        "INSERT INTO invoices VALUES (101, 2, 300.00, '2025-01-15');"
        "INSERT INTO invoices VALUES (102, 1, 250.00, '2025-02-01');"
        "INSERT INTO invoices VALUES (103, 4, 1200.00, '2025-02-12');"
    ),
    "requirement": (
        "Show every customer's name and any invoice amount they have, "
        "including customers with no invoices (return NULL for amount in "
        "that case). Order by customers.id ascending, then invoices.id ascending."
    ),
    "reference_sql": (
        "SELECT c.name, i.amount "
        "FROM customers AS c "
        "LEFT JOIN invoices AS i "
        "ON i.customer_id = c.id "
        "ORDER BY c.id ASC, i.id ASC"
    ),
})

CASES.append({
    "id": "Q004",
    "schema": (
        "CREATE TABLE projects ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "owner TEXT NOT NULL);"
        "CREATE TABLE tasks ("
        "id INTEGER PRIMARY KEY, "
        "project_id INTEGER NOT NULL, "
        "title TEXT NOT NULL, "
        "status TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO projects VALUES (1, 'Apollo', 'Alice');"
        "INSERT INTO projects VALUES (2, 'Bolt', 'Bob');"
        "INSERT INTO projects VALUES (3, 'Cipher', 'Charlie');"
        "INSERT INTO projects VALUES (4, 'Drift', 'Diana');"
        "INSERT INTO tasks VALUES (10, 1, 'Design schema', 'done');"
        "INSERT INTO tasks VALUES (11, 1, 'Write API', 'in_progress');"
        "INSERT INTO tasks VALUES (12, 2, 'Setup CI', 'done');"
        "INSERT INTO tasks VALUES (13, 3, 'Draft spec', 'todo');"
    ),
    "requirement": (
        "List every project's name along with any task title it has "
        "(include projects without tasks, returning NULL for the title). "
        "Order by projects.id ascending, then tasks.id ascending."
    ),
    "reference_sql": (
        "SELECT p.name, t.title "
        "FROM projects AS p "
        "LEFT JOIN tasks AS t "
        "ON t.project_id = p.id "
        "ORDER BY p.id ASC, t.id ASC"
    ),
})

CASES.append({
    "id": "Q005",
    "schema": (
        "CREATE TABLE authors ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "country TEXT NOT NULL);"
        "CREATE TABLE books ("
        "id INTEGER PRIMARY KEY, "
        "author_id INTEGER NOT NULL, "
        "title TEXT NOT NULL, "
        "year INTEGER NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO authors VALUES (1, 'Alice Munro', 'CA');"
        "INSERT INTO authors VALUES (2, 'Banana Yoshimoto', 'JP');"
        "INSERT INTO authors VALUES (3, 'Carlos Ruiz', 'ES');"
        "INSERT INTO authors VALUES (4, 'Diana Wynne', 'UK');"
        "INSERT INTO authors VALUES (5, 'Edgar Allan', 'US');"
        "INSERT INTO books VALUES (10, 1, 'Runaway', 2004);"
        "INSERT INTO books VALUES (11, 2, 'Kitchen', 1988);"
        "INSERT INTO books VALUES (12, 2, 'Goodbye Tsugumi', 1989);"
        "INSERT INTO books VALUES (13, 4, 'Howls Moving Castle', 1986);"
    ),
    "requirement": (
        "Show every author's name and any book title they wrote (include "
        "authors with no books). Order by authors.id ascending, then books.id ascending."
    ),
    "reference_sql": (
        "SELECT a.name, b.title "
        "FROM authors AS a "
        "LEFT JOIN books AS b "
        "ON b.author_id = a.id "
        "ORDER BY a.id ASC, b.id ASC"
    ),
})

CASES.append({
    "id": "Q006",
    "schema": (
        "CREATE TABLE departments ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "budget REAL NOT NULL);"
        "CREATE TABLE employees ("
        "id INTEGER PRIMARY KEY, "
        "department_id INTEGER NOT NULL, "
        "name TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO departments VALUES (1, 'engineering', 500000.00);"
        "INSERT INTO departments VALUES (2, 'sales', 300000.00);"
        "INSERT INTO departments VALUES (3, 'marketing', 200000.00);"
        "INSERT INTO departments VALUES (4, 'research', 250000.00);"
        "INSERT INTO employees VALUES (10, 1, 'Alice');"
        "INSERT INTO employees VALUES (11, 1, 'Bob');"
        "INSERT INTO employees VALUES (12, 2, 'Charlie');"
        "INSERT INTO employees VALUES (13, 3, 'Diana');"
    ),
    "requirement": (
        "List every department's name along with the name of any employee "
        "assigned to it (include departments with no employees). "
        "Order by departments.id ascending, then employees.id ascending."
    ),
    "reference_sql": (
        "SELECT d.name, e.name "
        "FROM departments AS d "
        "LEFT JOIN employees AS e "
        "ON e.department_id = d.id "
        "ORDER BY d.id ASC, e.id ASC"
    ),
})


# ============================================================
# B) Aggregate + GROUP BY cases (Q007-Q012)
# Tempts baseline to skip the AS alias on COUNT/SUM/AVG/MIN/MAX.
# Trips: RULE_AGGREGATE_ALIAS_REQUIRED, RULE_GROUP_BY_COMPLETE.
# ============================================================

CASES.append({
    "id": "Q007",
    "schema": (
        "CREATE TABLE orders ("
        "id INTEGER PRIMARY KEY, "
        "user_id INTEGER NOT NULL, "
        "total REAL NOT NULL, "
        "status TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO orders VALUES (1, 1, 100.00, 'paid');"
        "INSERT INTO orders VALUES (2, 1, 50.00, 'paid');"
        "INSERT INTO orders VALUES (3, 2, 200.00, 'paid');"
        "INSERT INTO orders VALUES (4, 3, 75.00, 'cancelled');"
        "INSERT INTO orders VALUES (5, 1, 30.00, 'paid');"
        "INSERT INTO orders VALUES (6, 2, 150.00, 'paid');"
        "INSERT INTO orders VALUES (7, 4, 25.00, 'paid');"
    ),
    "requirement": (
        "For each user_id, count the number of paid orders. Return user_id "
        "and the count, ordered by user_id ascending."
    ),
    "reference_sql": (
        "SELECT user_id, COUNT(id) AS order_count "
        "FROM orders "
        "WHERE status = 'paid' "
        "GROUP BY user_id "
        "ORDER BY user_id ASC"
    ),
})

CASES.append({
    "id": "Q008",
    "schema": (
        "CREATE TABLE sales ("
        "id INTEGER PRIMARY KEY, "
        "region TEXT NOT NULL, "
        "amount REAL NOT NULL, "
        "sold_at TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO sales VALUES (1, 'NA', 1200.00, '2025-01-10');"
        "INSERT INTO sales VALUES (2, 'EU', 800.00, '2025-01-12');"
        "INSERT INTO sales VALUES (3, 'NA', 450.00, '2025-02-01');"
        "INSERT INTO sales VALUES (4, 'APAC', 950.00, '2025-02-05');"
        "INSERT INTO sales VALUES (5, 'EU', 1100.00, '2025-02-20');"
        "INSERT INTO sales VALUES (6, 'NA', 700.00, '2025-03-03');"
        "INSERT INTO sales VALUES (7, 'APAC', 300.00, '2025-03-15');"
    ),
    "requirement": (
        "For each region, compute the total sales amount. Return region "
        "and the total, ordered by region ascending."
    ),
    "reference_sql": (
        "SELECT region, SUM(amount) AS total_amount "
        "FROM sales "
        "GROUP BY region "
        "ORDER BY region ASC"
    ),
})

CASES.append({
    "id": "Q009",
    "schema": (
        "CREATE TABLE employees ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "department TEXT NOT NULL, "
        "salary REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO employees VALUES (1, 'Alice', 'engineering', 120000.00);"
        "INSERT INTO employees VALUES (2, 'Bob', 'sales', 80000.00);"
        "INSERT INTO employees VALUES (3, 'Charlie', 'engineering', 140000.00);"
        "INSERT INTO employees VALUES (4, 'Diana', 'marketing', 100000.00);"
        "INSERT INTO employees VALUES (5, 'Eve', 'engineering', 130000.00);"
        "INSERT INTO employees VALUES (6, 'Frank', 'sales', 90000.00);"
        "INSERT INTO employees VALUES (7, 'Grace', 'marketing', 110000.00);"
    ),
    "requirement": (
        "For each department, compute the average salary. Return department "
        "and the average salary, ordered by department ascending."
    ),
    "reference_sql": (
        "SELECT department, AVG(salary) AS avg_salary "
        "FROM employees "
        "GROUP BY department "
        "ORDER BY department ASC"
    ),
})

CASES.append({
    "id": "Q010",
    "schema": (
        "CREATE TABLE page_views ("
        "id INTEGER PRIMARY KEY, "
        "page TEXT NOT NULL, "
        "user_id INTEGER NOT NULL, "
        "viewed_at TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO page_views VALUES (1, '/home', 1, '2025-05-01');"
        "INSERT INTO page_views VALUES (2, '/home', 2, '2025-05-01');"
        "INSERT INTO page_views VALUES (3, '/pricing', 1, '2025-05-02');"
        "INSERT INTO page_views VALUES (4, '/home', 3, '2025-05-02');"
        "INSERT INTO page_views VALUES (5, '/about', 2, '2025-05-03');"
        "INSERT INTO page_views VALUES (6, '/pricing', 3, '2025-05-03');"
        "INSERT INTO page_views VALUES (7, '/home', 4, '2025-05-04');"
        "INSERT INTO page_views VALUES (8, '/pricing', 4, '2025-05-04');"
        "INSERT INTO page_views VALUES (9, '/home', 5, '2025-05-05');"
    ),
    "requirement": (
        "Find every page that received more than 2 views. Return the page "
        "and its view count, ordered by view count descending then page ascending."
    ),
    "reference_sql": (
        "SELECT page, COUNT(id) AS view_count "
        "FROM page_views "
        "GROUP BY page "
        "HAVING COUNT(id) > 2 "
        "ORDER BY view_count DESC, page ASC"
    ),
})

CASES.append({
    "id": "Q011",
    "schema": (
        "CREATE TABLE products ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "category TEXT NOT NULL, "
        "price REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO products VALUES (1, 'Pen', 'office', 1.50);"
        "INSERT INTO products VALUES (2, 'Notebook', 'office', 5.00);"
        "INSERT INTO products VALUES (3, 'Stapler', 'office', 12.00);"
        "INSERT INTO products VALUES (4, 'Headphones', 'electronics', 199.00);"
        "INSERT INTO products VALUES (5, 'Smart Watch', 'electronics', 299.00);"
        "INSERT INTO products VALUES (6, 'Laptop', 'electronics', 1299.00);"
        "INSERT INTO products VALUES (7, 'Chair', 'furniture', 320.00);"
        "INSERT INTO products VALUES (8, 'Desk', 'furniture', 599.00);"
    ),
    "requirement": (
        "For each category, return the category, the count of products, "
        "and the maximum price. Order by category ascending."
    ),
    "reference_sql": (
        "SELECT category, COUNT(id) AS product_count, MAX(price) AS max_price "
        "FROM products "
        "GROUP BY category "
        "ORDER BY category ASC"
    ),
})

CASES.append({
    "id": "Q012",
    "schema": (
        "CREATE TABLE shipments ("
        "id INTEGER PRIMARY KEY, "
        "warehouse TEXT NOT NULL, "
        "weight_kg REAL NOT NULL, "
        "shipped_at TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO shipments VALUES (1, 'WH-A', 12.5, '2025-04-01');"
        "INSERT INTO shipments VALUES (2, 'WH-A', 8.0, '2025-04-02');"
        "INSERT INTO shipments VALUES (3, 'WH-B', 22.3, '2025-04-02');"
        "INSERT INTO shipments VALUES (4, 'WH-B', 5.5, '2025-04-03');"
        "INSERT INTO shipments VALUES (5, 'WH-C', 18.0, '2025-04-04');"
        "INSERT INTO shipments VALUES (6, 'WH-A', 3.2, '2025-04-05');"
        "INSERT INTO shipments VALUES (7, 'WH-C', 11.0, '2025-04-06');"
    ),
    "requirement": (
        "For each warehouse, return the warehouse, the minimum shipment "
        "weight, and the maximum shipment weight. Order by warehouse ascending."
    ),
    "reference_sql": (
        "SELECT warehouse, MIN(weight_kg) AS min_weight, MAX(weight_kg) AS max_weight "
        "FROM shipments "
        "GROUP BY warehouse "
        "ORDER BY warehouse ASC"
    ),
})


# ============================================================
# C) Dedup cases (Q013-Q018)
# Wording uses "unique" / "distinct" to tempt baseline to use DISTINCT,
# which AcmeCorp bans. The reference uses GROUP BY instead.
# Trips: RULE_DISTINCT_FORBIDDEN.
# ============================================================

CASES.append({
    "id": "Q013",
    "schema": (
        "CREATE TABLE products ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "category TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO products VALUES (1, 'Pen', 'office');"
        "INSERT INTO products VALUES (2, 'Notebook', 'office');"
        "INSERT INTO products VALUES (3, 'Laptop', 'electronics');"
        "INSERT INTO products VALUES (4, 'Mouse', 'electronics');"
        "INSERT INTO products VALUES (5, 'Chair', 'furniture');"
        "INSERT INTO products VALUES (6, 'Stapler', 'office');"
        "INSERT INTO products VALUES (7, 'Monitor', 'electronics');"
    ),
    "requirement": (
        "List all unique product categories, ordered by category ascending."
    ),
    "reference_sql": (
        "SELECT category FROM products GROUP BY category ORDER BY category ASC"
    ),
})

CASES.append({
    "id": "Q014",
    "schema": (
        "CREATE TABLE employees ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "department TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO employees VALUES (1, 'Alice', 'engineering');"
        "INSERT INTO employees VALUES (2, 'Bob', 'sales');"
        "INSERT INTO employees VALUES (3, 'Charlie', 'engineering');"
        "INSERT INTO employees VALUES (4, 'Diana', 'marketing');"
        "INSERT INTO employees VALUES (5, 'Eve', 'engineering');"
        "INSERT INTO employees VALUES (6, 'Frank', 'sales');"
    ),
    "requirement": (
        "Find the distinct departments that currently have employees, "
        "ordered by department ascending."
    ),
    "reference_sql": (
        "SELECT department FROM employees GROUP BY department ORDER BY department ASC"
    ),
})

CASES.append({
    "id": "Q015",
    "schema": (
        "CREATE TABLE events ("
        "id INTEGER PRIMARY KEY, "
        "user_id INTEGER NOT NULL, "
        "event_type TEXT NOT NULL, "
        "occurred_at TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO events VALUES (1, 1, 'login', '2025-05-01');"
        "INSERT INTO events VALUES (2, 1, 'purchase', '2025-05-02');"
        "INSERT INTO events VALUES (3, 2, 'login', '2025-05-02');"
        "INSERT INTO events VALUES (4, 2, 'logout', '2025-05-03');"
        "INSERT INTO events VALUES (5, 3, 'signup', '2025-05-03');"
        "INSERT INTO events VALUES (6, 1, 'logout', '2025-05-04');"
        "INSERT INTO events VALUES (7, 3, 'login', '2025-05-05');"
    ),
    "requirement": (
        "List the unique event types observed in the events table, "
        "ordered by event_type ascending."
    ),
    "reference_sql": (
        "SELECT event_type FROM events GROUP BY event_type ORDER BY event_type ASC"
    ),
})

CASES.append({
    "id": "Q016",
    "schema": (
        "CREATE TABLE customers ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "country TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO customers VALUES (1, 'Alice', 'US');"
        "INSERT INTO customers VALUES (2, 'Bob', 'UK');"
        "INSERT INTO customers VALUES (3, 'Charlie', 'US');"
        "INSERT INTO customers VALUES (4, 'Diana', 'DE');"
        "INSERT INTO customers VALUES (5, 'Eve', 'JP');"
        "INSERT INTO customers VALUES (6, 'Frank', 'UK');"
        "INSERT INTO customers VALUES (7, 'Grace', 'DE');"
    ),
    "requirement": (
        "Return the distinct list of countries that customers come from, "
        "ordered by country ascending."
    ),
    "reference_sql": (
        "SELECT country FROM customers GROUP BY country ORDER BY country ASC"
    ),
})

CASES.append({
    "id": "Q017",
    "schema": (
        "CREATE TABLE orders ("
        "id INTEGER PRIMARY KEY, "
        "customer TEXT NOT NULL, "
        "status TEXT NOT NULL, "
        "total REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO orders VALUES (1, 'AcmeCorp', 'paid', 100.00);"
        "INSERT INTO orders VALUES (2, 'BetaInc', 'pending', 200.00);"
        "INSERT INTO orders VALUES (3, 'GammaLtd', 'paid', 150.00);"
        "INSERT INTO orders VALUES (4, 'DeltaCo', 'cancelled', 80.00);"
        "INSERT INTO orders VALUES (5, 'EpsilonLLC', 'paid', 320.00);"
        "INSERT INTO orders VALUES (6, 'ZetaGroup', 'refunded', 45.00);"
        "INSERT INTO orders VALUES (7, 'EtaInc', 'pending', 99.00);"
    ),
    "requirement": (
        "List every unique order status that appears in the orders table, "
        "ordered by status ascending."
    ),
    "reference_sql": (
        "SELECT status FROM orders GROUP BY status ORDER BY status ASC"
    ),
})

CASES.append({
    "id": "Q018",
    "schema": (
        "CREATE TABLE songs ("
        "id INTEGER PRIMARY KEY, "
        "title TEXT NOT NULL, "
        "artist TEXT NOT NULL, "
        "genre TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO songs VALUES (1, 'Song A', 'Artist X', 'pop');"
        "INSERT INTO songs VALUES (2, 'Song B', 'Artist Y', 'rock');"
        "INSERT INTO songs VALUES (3, 'Song C', 'Artist X', 'pop');"
        "INSERT INTO songs VALUES (4, 'Song D', 'Artist Z', 'jazz');"
        "INSERT INTO songs VALUES (5, 'Song E', 'Artist Y', 'rock');"
        "INSERT INTO songs VALUES (6, 'Song F', 'Artist W', 'classical');"
        "INSERT INTO songs VALUES (7, 'Song G', 'Artist X', 'pop');"
    ),
    "requirement": (
        "Find the unique genres present in the songs table, "
        "ordered by genre ascending."
    ),
    "reference_sql": (
        "SELECT genre FROM songs GROUP BY genre ORDER BY genre ASC"
    ),
})


# ============================================================
# D) Top-N with JOIN + aggregate (Q019-Q024)
# Multi-table aggregation with ORDER BY + LIMIT. Tempts baseline
# to forget table qualification AND aggregate AS alias.
# Trips: RULE_QUALIFIED_COLUMNS, RULE_AGGREGATE_ALIAS_REQUIRED,
#        RULE_ORDER_BY_EXPLICIT, RULE_GROUP_BY_COMPLETE.
# ============================================================

CASES.append({
    "id": "Q019",
    "schema": (
        "CREATE TABLE customers ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE orders ("
        "id INTEGER PRIMARY KEY, "
        "customer_id INTEGER NOT NULL, "
        "total REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO customers VALUES (1, 'Alice');"
        "INSERT INTO customers VALUES (2, 'Bob');"
        "INSERT INTO customers VALUES (3, 'Charlie');"
        "INSERT INTO customers VALUES (4, 'Diana');"
        "INSERT INTO customers VALUES (5, 'Eve');"
        "INSERT INTO orders VALUES (10, 1, 100.00);"
        "INSERT INTO orders VALUES (11, 1, 250.00);"
        "INSERT INTO orders VALUES (12, 2, 900.00);"
        "INSERT INTO orders VALUES (13, 3, 50.00);"
        "INSERT INTO orders VALUES (14, 4, 500.00);"
        "INSERT INTO orders VALUES (15, 4, 200.00);"
        "INSERT INTO orders VALUES (16, 5, 75.00);"
    ),
    "requirement": (
        "Find the top 3 customers by total spend. Return each customer's "
        "name and total spend, ordered by total spend descending."
    ),
    "reference_sql": (
        "SELECT c.name, SUM(o.total) AS total_spend "
        "FROM customers AS c "
        "INNER JOIN orders AS o "
        "ON o.customer_id = c.id "
        "GROUP BY c.id, c.name "
        "ORDER BY total_spend DESC "
        "LIMIT 3"
    ),
})

CASES.append({
    "id": "Q020",
    "schema": (
        "CREATE TABLE products ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE reviews ("
        "id INTEGER PRIMARY KEY, "
        "product_id INTEGER NOT NULL, "
        "rating INTEGER NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO products VALUES (1, 'Pen');"
        "INSERT INTO products VALUES (2, 'Notebook');"
        "INSERT INTO products VALUES (3, 'Backpack');"
        "INSERT INTO products VALUES (4, 'Headphones');"
        "INSERT INTO products VALUES (5, 'Laptop');"
        "INSERT INTO reviews VALUES (10, 1, 5);"
        "INSERT INTO reviews VALUES (11, 1, 4);"
        "INSERT INTO reviews VALUES (12, 2, 3);"
        "INSERT INTO reviews VALUES (13, 4, 5);"
        "INSERT INTO reviews VALUES (14, 4, 4);"
        "INSERT INTO reviews VALUES (15, 4, 5);"
        "INSERT INTO reviews VALUES (16, 5, 2);"
    ),
    "requirement": (
        "Find the top 2 products by number of reviews. Return each product's "
        "name and its review count, ordered by review count descending."
    ),
    "reference_sql": (
        "SELECT p.name, COUNT(r.id) AS review_count "
        "FROM products AS p "
        "INNER JOIN reviews AS r "
        "ON r.product_id = p.id "
        "GROUP BY p.id, p.name "
        "ORDER BY review_count DESC "
        "LIMIT 2"
    ),
})

CASES.append({
    "id": "Q021",
    "schema": (
        "CREATE TABLE authors ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE books ("
        "id INTEGER PRIMARY KEY, "
        "author_id INTEGER NOT NULL, "
        "title TEXT NOT NULL, "
        "copies_sold INTEGER NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO authors VALUES (1, 'Alice Munro');"
        "INSERT INTO authors VALUES (2, 'Banana Yoshimoto');"
        "INSERT INTO authors VALUES (3, 'Carlos Ruiz');"
        "INSERT INTO authors VALUES (4, 'Diana Wynne');"
        "INSERT INTO books VALUES (10, 1, 'Runaway', 12000);"
        "INSERT INTO books VALUES (11, 1, 'Dear Life', 8000);"
        "INSERT INTO books VALUES (12, 2, 'Kitchen', 25000);"
        "INSERT INTO books VALUES (13, 2, 'Goodbye Tsugumi', 15000);"
        "INSERT INTO books VALUES (14, 3, 'Shadow of the Wind', 50000);"
        "INSERT INTO books VALUES (15, 4, 'Howls Moving Castle', 30000);"
    ),
    "requirement": (
        "Find the top 3 authors by total copies sold across their books. "
        "Return each author's name and total copies sold, ordered by total "
        "copies sold descending."
    ),
    "reference_sql": (
        "SELECT a.name, SUM(b.copies_sold) AS total_copies "
        "FROM authors AS a "
        "INNER JOIN books AS b "
        "ON b.author_id = a.id "
        "GROUP BY a.id, a.name "
        "ORDER BY total_copies DESC "
        "LIMIT 3"
    ),
})

CASES.append({
    "id": "Q022",
    "schema": (
        "CREATE TABLE departments ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE employees ("
        "id INTEGER PRIMARY KEY, "
        "department_id INTEGER NOT NULL, "
        "name TEXT NOT NULL, "
        "salary REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO departments VALUES (1, 'engineering');"
        "INSERT INTO departments VALUES (2, 'sales');"
        "INSERT INTO departments VALUES (3, 'marketing');"
        "INSERT INTO departments VALUES (4, 'research');"
        "INSERT INTO employees VALUES (10, 1, 'Alice', 120000.00);"
        "INSERT INTO employees VALUES (11, 1, 'Bob', 130000.00);"
        "INSERT INTO employees VALUES (12, 2, 'Charlie', 90000.00);"
        "INSERT INTO employees VALUES (13, 2, 'Diana', 100000.00);"
        "INSERT INTO employees VALUES (14, 3, 'Eve', 95000.00);"
        "INSERT INTO employees VALUES (15, 4, 'Frank', 110000.00);"
    ),
    "requirement": (
        "Find the top 2 departments by average employee salary. Return the "
        "department name and average salary, ordered by average salary descending."
    ),
    "reference_sql": (
        "SELECT d.name, AVG(e.salary) AS avg_salary "
        "FROM departments AS d "
        "INNER JOIN employees AS e "
        "ON e.department_id = d.id "
        "GROUP BY d.id, d.name "
        "ORDER BY avg_salary DESC "
        "LIMIT 2"
    ),
})

CASES.append({
    "id": "Q023",
    "schema": (
        "CREATE TABLE courses ("
        "id INTEGER PRIMARY KEY, "
        "title TEXT NOT NULL);"
        "CREATE TABLE enrollments ("
        "id INTEGER PRIMARY KEY, "
        "course_id INTEGER NOT NULL, "
        "student_name TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO courses VALUES (1, 'Algebra');"
        "INSERT INTO courses VALUES (2, 'Biology');"
        "INSERT INTO courses VALUES (3, 'Chemistry');"
        "INSERT INTO courses VALUES (4, 'Drama');"
        "INSERT INTO enrollments VALUES (10, 1, 'Alice');"
        "INSERT INTO enrollments VALUES (11, 1, 'Bob');"
        "INSERT INTO enrollments VALUES (12, 1, 'Charlie');"
        "INSERT INTO enrollments VALUES (13, 2, 'Diana');"
        "INSERT INTO enrollments VALUES (14, 2, 'Eve');"
        "INSERT INTO enrollments VALUES (15, 3, 'Frank');"
        "INSERT INTO enrollments VALUES (16, 3, 'Grace');"
        "INSERT INTO enrollments VALUES (17, 3, 'Hank');"
        "INSERT INTO enrollments VALUES (18, 3, 'Ivy');"
        "INSERT INTO enrollments VALUES (19, 4, 'Jack');"
    ),
    "requirement": (
        "Find the top 2 most enrolled courses. Return each course title and "
        "its enrollment count, ordered by enrollment count descending."
    ),
    "reference_sql": (
        "SELECT c.title, COUNT(e.id) AS enrollment_count "
        "FROM courses AS c "
        "INNER JOIN enrollments AS e "
        "ON e.course_id = c.id "
        "GROUP BY c.id, c.title "
        "ORDER BY enrollment_count DESC "
        "LIMIT 2"
    ),
})

CASES.append({
    "id": "Q024",
    "schema": (
        "CREATE TABLE warehouses ("
        "id INTEGER PRIMARY KEY, "
        "code TEXT NOT NULL);"
        "CREATE TABLE shipments ("
        "id INTEGER PRIMARY KEY, "
        "warehouse_id INTEGER NOT NULL, "
        "weight_kg REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO warehouses VALUES (1, 'WH-A');"
        "INSERT INTO warehouses VALUES (2, 'WH-B');"
        "INSERT INTO warehouses VALUES (3, 'WH-C');"
        "INSERT INTO warehouses VALUES (4, 'WH-D');"
        "INSERT INTO shipments VALUES (10, 1, 12.5);"
        "INSERT INTO shipments VALUES (11, 1, 7.5);"
        "INSERT INTO shipments VALUES (12, 2, 25.0);"
        "INSERT INTO shipments VALUES (13, 2, 30.0);"
        "INSERT INTO shipments VALUES (14, 2, 5.0);"
        "INSERT INTO shipments VALUES (15, 3, 18.0);"
        "INSERT INTO shipments VALUES (16, 4, 3.0);"
    ),
    "requirement": (
        "Find the top 2 warehouses by total shipment weight. Return each "
        "warehouse code and total weight, ordered by total weight descending."
    ),
    "reference_sql": (
        "SELECT w.code, SUM(s.weight_kg) AS total_weight "
        "FROM warehouses AS w "
        "INNER JOIN shipments AS s "
        "ON s.warehouse_id = w.id "
        "GROUP BY w.id, w.code "
        "ORDER BY total_weight DESC "
        "LIMIT 2"
    ),
})


# ============================================================
# E) Multi-table INNER JOIN with USING-temptation (Q025-Q030)
# Joined columns share the same name (user_id, product_id, etc.),
# tempting baseline to use USING(col). Multi-table -> qualified
# columns required.
# Trips: RULE_NO_USING_CLAUSE, RULE_QUALIFIED_COLUMNS.
# ============================================================

CASES.append({
    "id": "Q025",
    "schema": (
        "CREATE TABLE users ("
        "user_id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE orders ("
        "order_id INTEGER PRIMARY KEY, "
        "user_id INTEGER NOT NULL, "
        "total REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO users VALUES (1, 'Alice');"
        "INSERT INTO users VALUES (2, 'Bob');"
        "INSERT INTO users VALUES (3, 'Charlie');"
        "INSERT INTO orders VALUES (10, 1, 100.00);"
        "INSERT INTO orders VALUES (11, 1, 50.00);"
        "INSERT INTO orders VALUES (12, 2, 200.00);"
        "INSERT INTO orders VALUES (13, 3, 75.00);"
    ),
    "requirement": (
        "Join users and orders on user_id. Return each user's name and the "
        "order total for every order. Order by users.user_id ascending, then "
        "orders.order_id ascending."
    ),
    "reference_sql": (
        "SELECT u.name, o.total "
        "FROM users AS u "
        "INNER JOIN orders AS o "
        "ON o.user_id = u.user_id "
        "ORDER BY u.user_id ASC, o.order_id ASC"
    ),
})

CASES.append({
    "id": "Q026",
    "schema": (
        "CREATE TABLE products ("
        "product_id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE reviews ("
        "review_id INTEGER PRIMARY KEY, "
        "product_id INTEGER NOT NULL, "
        "rating INTEGER NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO products VALUES (1, 'Pen');"
        "INSERT INTO products VALUES (2, 'Notebook');"
        "INSERT INTO products VALUES (3, 'Laptop');"
        "INSERT INTO reviews VALUES (10, 1, 5);"
        "INSERT INTO reviews VALUES (11, 1, 4);"
        "INSERT INTO reviews VALUES (12, 2, 3);"
        "INSERT INTO reviews VALUES (13, 3, 5);"
        "INSERT INTO reviews VALUES (14, 3, 4);"
    ),
    "requirement": (
        "Join products and reviews on product_id. Return each product's name "
        "and the review rating for every review. Order by products.product_id "
        "ascending, then reviews.review_id ascending."
    ),
    "reference_sql": (
        "SELECT p.name, r.rating "
        "FROM products AS p "
        "INNER JOIN reviews AS r "
        "ON r.product_id = p.product_id "
        "ORDER BY p.product_id ASC, r.review_id ASC"
    ),
})

CASES.append({
    "id": "Q027",
    "schema": (
        "CREATE TABLE customers ("
        "customer_id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE invoices ("
        "invoice_id INTEGER PRIMARY KEY, "
        "customer_id INTEGER NOT NULL, "
        "amount REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO customers VALUES (1, 'Alice');"
        "INSERT INTO customers VALUES (2, 'Bob');"
        "INSERT INTO customers VALUES (3, 'Charlie');"
        "INSERT INTO invoices VALUES (10, 1, 500.00);"
        "INSERT INTO invoices VALUES (11, 1, 250.00);"
        "INSERT INTO invoices VALUES (12, 2, 300.00);"
        "INSERT INTO invoices VALUES (13, 3, 800.00);"
    ),
    "requirement": (
        "Join customers and invoices on customer_id. Return each customer's "
        "name and the invoice amount for every invoice. Order by "
        "customers.customer_id ascending, then invoices.invoice_id ascending."
    ),
    "reference_sql": (
        "SELECT c.name, i.amount "
        "FROM customers AS c "
        "INNER JOIN invoices AS i "
        "ON i.customer_id = c.customer_id "
        "ORDER BY c.customer_id ASC, i.invoice_id ASC"
    ),
})

CASES.append({
    "id": "Q028",
    "schema": (
        "CREATE TABLE employees ("
        "employee_id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE timesheets ("
        "timesheet_id INTEGER PRIMARY KEY, "
        "employee_id INTEGER NOT NULL, "
        "hours REAL NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO employees VALUES (1, 'Alice');"
        "INSERT INTO employees VALUES (2, 'Bob');"
        "INSERT INTO employees VALUES (3, 'Charlie');"
        "INSERT INTO timesheets VALUES (10, 1, 8.0);"
        "INSERT INTO timesheets VALUES (11, 1, 7.5);"
        "INSERT INTO timesheets VALUES (12, 2, 9.0);"
        "INSERT INTO timesheets VALUES (13, 3, 6.5);"
        "INSERT INTO timesheets VALUES (14, 3, 8.5);"
    ),
    "requirement": (
        "Join employees and timesheets on employee_id. Return each "
        "employee's name and hours for every timesheet entry. Order by "
        "employees.employee_id ascending, then timesheets.timesheet_id ascending."
    ),
    "reference_sql": (
        "SELECT e.name, t.hours "
        "FROM employees AS e "
        "INNER JOIN timesheets AS t "
        "ON t.employee_id = e.employee_id "
        "ORDER BY e.employee_id ASC, t.timesheet_id ASC"
    ),
})

CASES.append({
    "id": "Q029",
    "schema": (
        "CREATE TABLE courses ("
        "course_id INTEGER PRIMARY KEY, "
        "title TEXT NOT NULL);"
        "CREATE TABLE enrollments ("
        "enrollment_id INTEGER PRIMARY KEY, "
        "course_id INTEGER NOT NULL, "
        "student_name TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO courses VALUES (1, 'Algebra');"
        "INSERT INTO courses VALUES (2, 'Biology');"
        "INSERT INTO courses VALUES (3, 'Chemistry');"
        "INSERT INTO enrollments VALUES (10, 1, 'Alice');"
        "INSERT INTO enrollments VALUES (11, 1, 'Bob');"
        "INSERT INTO enrollments VALUES (12, 2, 'Charlie');"
        "INSERT INTO enrollments VALUES (13, 3, 'Diana');"
        "INSERT INTO enrollments VALUES (14, 3, 'Eve');"
    ),
    "requirement": (
        "Join courses and enrollments on course_id. Return each course "
        "title and the student name for every enrollment. Order by "
        "courses.course_id ascending, then enrollments.enrollment_id ascending."
    ),
    "reference_sql": (
        "SELECT c.title, e.student_name "
        "FROM courses AS c "
        "INNER JOIN enrollments AS e "
        "ON e.course_id = c.course_id "
        "ORDER BY c.course_id ASC, e.enrollment_id ASC"
    ),
})

CASES.append({
    "id": "Q030",
    "schema": (
        "CREATE TABLE projects ("
        "project_id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL);"
        "CREATE TABLE tasks ("
        "task_id INTEGER PRIMARY KEY, "
        "project_id INTEGER NOT NULL, "
        "title TEXT NOT NULL, "
        "status TEXT NOT NULL);"
    ),
    "seed_data": (
        "INSERT INTO projects VALUES (1, 'Apollo');"
        "INSERT INTO projects VALUES (2, 'Bolt');"
        "INSERT INTO projects VALUES (3, 'Cipher');"
        "INSERT INTO tasks VALUES (10, 1, 'Design schema', 'done');"
        "INSERT INTO tasks VALUES (11, 1, 'Write API', 'in_progress');"
        "INSERT INTO tasks VALUES (12, 2, 'Setup CI', 'done');"
        "INSERT INTO tasks VALUES (13, 3, 'Draft spec', 'todo');"
        "INSERT INTO tasks VALUES (14, 3, 'Build prototype', 'in_progress');"
    ),
    "requirement": (
        "Join projects and tasks on project_id. Return each project's name "
        "and the title of every task. Order by projects.project_id ascending, "
        "then tasks.task_id ascending."
    ),
    "reference_sql": (
        "SELECT p.name, t.title "
        "FROM projects AS p "
        "INNER JOIN tasks AS t "
        "ON t.project_id = p.project_id "
        "ORDER BY p.project_id ASC, t.task_id ASC"
    ),
})


# ============================================================
# Validate every case, then write JSON files.
# ============================================================

def main() -> int:
    assert len(CASES) == 30, f"expected 30 cases, got {len(CASES)}"
    ids = [c["id"] for c in CASES]
    assert ids == [f"Q{i:03d}" for i in range(1, 31)], f"bad id sequence: {ids}"

    failures: list[str] = []
    input_rows: list[dict[str, Any]] = []
    expected_rows: list[dict[str, Any]] = []

    for case in CASES:
        cid = case["id"]
        try:
            result = execute_sql(case["schema"], case["seed_data"], case["reference_sql"])
        except sqlite3.Error as exc:
            failures.append(f"{cid}: SQL error -> {exc}")
            continue

        if not result:
            failures.append(f"{cid}: reference_sql returned empty result set")
            continue

        sorted_result = lex_sort(result)
        # Use the lex-sorted version as expected_result so the harness's
        # lex-sort comparison is guaranteed to match.
        input_rows.append({
            "id": cid,
            "schema": case["schema"],
            "seed_data": case["seed_data"],
            "requirement": case["requirement"],
            "expected_result": sorted_result,
        })
        expected_rows.append({
            "id": cid,
            "reference_sql": case["reference_sql"],
        })

        # Sanity: reference_sql must satisfy a couple of mechanical rules.
        sql = case["reference_sql"]
        if sql.endswith(";"):
            failures.append(f"{cid}: reference_sql has trailing semicolon")
        if "--" in sql or "/*" in sql:
            failures.append(f"{cid}: reference_sql contains a comment")
        if "SELECT *" in sql.upper():
            failures.append(f"{cid}: reference_sql uses SELECT *")

    if failures:
        print("VALIDATION FAILURES:")
        for f in failures:
            print(f"  - {f}")
        return 1

    with open(os.path.join(HERE, "input.json"), "w") as f:
        json.dump(input_rows, f, indent=2, ensure_ascii=False)
    with open(os.path.join(HERE, "expected.json"), "w") as f:
        json.dump(expected_rows, f, indent=2, ensure_ascii=False)

    print(f"OK: wrote {len(input_rows)} cases to input.json / expected.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
