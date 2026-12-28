---
id: w37-05-sql-basics-and-null-pitfalls
title: "SQL basics and the pitfalls the lecture skips"
week: 37
order: 5
minutes: 35
objectives:
  - write SELECT, INSERT, UPDATE and DELETE statements with WHERE, ORDER BY and aggregates
  - predict how NULL behaves in comparisons, NOT IN, COUNT, SUM and AVG
  - avoid AND/OR precedence errors, text-versus-number comparisons and quoting mistakes
  - tell standard SQL from one vendor's dialect in the lecture's examples
sources:
  - {id: nu-ctinfmgl, scope: "07 - Introduction to SQL/CTINFMGL_Lecture07.pdf (what SQL is; SELECT, DISTINCT, WHERE, ORDER BY, AND, OR, NOT; INSERT; NULL values; UPDATE; DELETE; MIN, MAX, COUNT, SUM, AVG; LIKE and wildcards; IN)"}
verified: false
---
# SQL basics and the pitfalls the lecture skips

Lecture 07 is a tour of basic SQL, in the style of a web tutorial: one statement per slide, each with a short example against a Customers table. Its explanations are mostly accurate. What it leaves out is where real queries go wrong: NULLs, precedence, types and quoting. Every result below was checked in SQLite.

## The statement shapes

```sql
SELECT DISTINCT country FROM customers WHERE city <> 'Berlin' ORDER BY country DESC;
INSERT INTO customers (name, city, country) VALUES ('Ana', 'Cebu', 'Philippines');
UPDATE customers SET city = 'Davao' WHERE id = 7;
DELETE FROM customers WHERE id = 7;
SELECT country, COUNT(*) AS n, AVG(credit) FROM customers GROUP BY country;
```

The lecture's warning about UPDATE is right and worth repeating for DELETE: without WHERE, the statement changes or removes **every** row. A habit that helps: write the WHERE clause first, run it as a SELECT, check the rows, then change SELECT to UPDATE or DELETE.

## NULL is not a value

The lecture says a NULL field is "one that has been left blank during record creation". Its own previous sentence adds that an UPDATE can leave a field NULL too. A NULL can also come from a LEFT JOIN, or from an aggregate over no rows. What matters is how it behaves. Any comparison with NULL gives **unknown**, and WHERE keeps only rows where the condition is true:

- `WHERE address = NULL` returns no rows, ever. Use `IS NULL`. The lecture says this correctly.
- `WHERE country <> 'Spain'` skips rows whose country is NULL. They are not "not Spain"; they are unknown.
- `WHERE id NOT IN (1, NULL)` returns **no rows at all**. For id 5, the test asks "5 ≠ 1 and 5 ≠ NULL", and the second part is unknown. This bites hardest with `NOT IN (SELECT ...)` when the subquery can return a NULL. `NOT EXISTS` does not have this problem.

Aggregates skip NULLs, which the lecture mentions only for COUNT:

| Expression | Over values 10, NULL, 20 |
|---|---|
| `COUNT(*)` | 3 (counts rows) |
| `COUNT(col)` | 2 (skips NULL) |
| `SUM(col)` | 30 |
| `AVG(col)` | 15, not 10 |

AVG divides by 2, not 3. If NULL means "zero" in your data, write `AVG(COALESCE(col, 0))`. And `SUM` over no rows returns NULL, not 0; SQLite's `total()` or `COALESCE(SUM(col), 0)` gives 0.

## AND binds tighter than OR

The lecture's Spain example is right: without parentheses, `country = 'Spain' AND name LIKE 'G%' OR name LIKE 'R%'` returns every customer whose name starts with R, in any country. AND is evaluated first, like multiplication before addition. Put parentheses around every OR that sits next to an AND, even when you think you know the order.

## Text versus numbers

One lecture example selects customers whose PostalCode "is higher than 12000". Postal codes are text, as week 36 argued. In SQLite, a TEXT column compared with a number compares as **text**, so `'9000' > 12000` is true: the character 9 sorts after 1. The query returns the wrong rows with no error. Either compare text with text, or convert explicitly with `CAST(postal AS INTEGER)`, knowing that this is only meaningful if every code is a pure number.

## Quotes

The lecture says SQL requires single quotes around text and that most systems also allow double quotes. In standard SQL, double quotes mean an **identifier**: a table or column name, such as `"Order"` from week 36. SQLite accepts `"Spain"` as a string only as a fallback, when no column has that name. If a column called Spain is ever added, the same query silently compares two columns. Use single quotes for text, always.

## Case and LIKE

`LIKE` in SQLite ignores case for ASCII letters: `country LIKE 'GERMANY'` matches 'germany'. The `=` operator does not. Other systems differ: PostgreSQL's LIKE is case-sensitive and offers ILIKE. The lecture's wildcard table notes that some characters work only in some systems; that is true of much of the lecture.

## Dialects

The lecture mentions a "not less than" operator, `!<`. It exists in SQL Server, not in standard SQL; SQLite rejects it as an unrecognized token. Write `NOT (a < b)` or `a >= b`. The slide also mixes up its examples. Under "NOT Less Than" it shows `WHERE NOT CustomerID > 50`, which is "not greater than", and then says `!<` "would give you the same result". It would not: `!<` keeps IDs of 50 and above, the example keeps IDs of 50 and below. Under "NOT Greater Than" the slide repeats the NOT IN example. Likewise, `CREATE DATABASE` and `ALTER DATABASE` appear in its command list, but SQLite has no such commands: a database is a file. When a tutorial's example fails, the first question is which DBMS it was written for.

## Summary

- Run the WHERE clause as a SELECT before an UPDATE or DELETE.
- Comparisons with NULL are unknown. Use IS NULL; beware NOT IN with NULLs.
- COUNT(col), SUM and AVG skip NULLs; SUM of nothing is NULL.
- Parenthesise OR next to AND.
- Compare text with text; single quotes for strings, double quotes for names.
