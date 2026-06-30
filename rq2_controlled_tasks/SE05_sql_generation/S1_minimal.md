---
name: sql-generation
description: Generate SQL queries following AcmeCorp internal SQL conventions.
---

按需求生成 SQL，必须全部满足：关键字大写；表名/列名小写；禁 SELECT *，必须列出列；禁隐式 JOIN，用显式 INNER/LEFT JOIN ... ON；可空或"if any"关系用 LEFT JOIN；多表查询所有列必须用 table.col 限定；top/first/latest/most 等排序需求必须显式 ORDER BY 并配 LIMIT；输出单条语句无尾分号；聚合时所有非聚合 SELECT 列必须出现在 GROUP BY；禁 SQL 注释（-- 和 /\* \*/）；**禁用 DISTINCT 关键字（用 GROUP BY 去重）**；**每个聚合 COUNT/SUM/AVG/MIN/MAX 必须用 AS 起小写蛇形别名**；**JOIN 必须用 ON，禁用 USING(col)**。
