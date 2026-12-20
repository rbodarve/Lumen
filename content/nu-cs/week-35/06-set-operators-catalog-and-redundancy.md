---
id: w35-06-set-operators-catalog-and-redundancy
title: "Set operators, the system catalog, and when duplication is not redundancy"
week: 35
order: 6
minutes: 35
objectives:
  - use UNION, UNION ALL, INTERSECT and EXCEPT and predict their results, including the direction of EXCEPT
  - read a table's structure from the system catalog
  - tell harmful design redundancy from deliberate copies such as backups
  - recognise data that only looks redundant, such as an order's delivery address
sources:
  - {id: nu-ctinfmgl, scope: "03 - The Relational Database Model/CTINFMGL_Lecture03.pdf (3.4 relational set operators: UNION, UNION ALL, INTERSECT, MINUS/EXCEPT; 3.5 data dictionary and system catalog; 3.7 data redundancy: definition, how it happens, customer and order address example, positive and wasteful redundancy)"}
verified: false
---
# Set operators, the system catalog, and when duplication is not redundancy

The last part of lecture 03 covers three topics: set operators, the catalog the DBMS keeps about itself, and redundancy. The first two are mechanical. The third holds the most interesting mistake in the lecture.

## Set operators

Set operators combine the results of two queries that have the same number of columns, with compatible types ("union compatible"). Given A = {1, 2, 2, 3} and B = {2, 4}, SQLite returns:

| Operator | Result | Meaning |
|---|---|---|
| `A UNION B` | 1, 2, 3, 4 | rows in either, duplicates removed |
| `A UNION ALL B` | 1, 2, 2, 2, 3, 4 | rows in either, all kept |
| `A INTERSECT B` | 2 | rows in both |
| `A EXCEPT B` | 1, 3 | rows in A that are not in B |
| `B EXCEPT A` | 4 | rows in B that are not in A |

UNION ALL is faster than UNION because it skips removing duplicates. Use it when duplicates are impossible or wanted.

EXCEPT (called MINUS in Oracle) depends on order. The lecture states this correctly ("rows in the first result set but not in the second"). Two lines later it says the operator "subtracts the first query results from the second". That is backwards. `A EXCEPT B` is A minus B. The table above shows the difference: 1, 3 one way, 4 the other.

## The catalog

Every relational DBMS describes its own tables in a **system catalog**: table names, columns, types, constraints, indexes, views, users and permissions. The DBMS reads the catalog on every query, and you can read it too. The lecture separates the catalog from a **data dictionary**, a broader repository that adds business definitions, rules and lineage. It notes that people often use the two terms for the same thing.

In SQLite, the catalog is the `sqlite_schema` table (older name `sqlite_master`), plus pragmas such as `PRAGMA table_info(t)`, `PRAGMA foreign_key_list(t)` and `PRAGMA index_list(t)`. PostgreSQL and MySQL expose `information_schema`. A data dictionary for a project can be generated from the catalog and then annotated with meanings: what "status" means, who may change it, and which values are allowed.

## Two meanings of redundancy

The lecture uses "redundancy" in two senses, sometimes on the same slide:

- **design redundancy**: the same fact stored in several places in a database, so updates can leave copies that disagree. Normalisation removes it.
- **deliberate copies**: backups, replicas and RAID, which keep extra copies so data survive a failure. The lecture calls this "positive" redundancy.

The two are opposites in intent. The first is a design flaw; the second is a safety measure. Keep the words apart: say "duplicated facts" for the first and "replication" or "backup" for the second.

## The address that is not redundant

The lecture's example of harmful redundancy is a customer table with a home address and an order table that also has an address column. If the customer changes their address, it says, "the system may only register the change on one table", leaving one address incorrect.

But the address on an order is the **delivery address for that order**. It is a fact about the order, recorded when the order was placed. If the customer moves next year, last year's order was still delivered to the old address. Overwriting it would falsify history, and the shop's records of where it sent goods would be wrong. Many shops also let a customer send an order to a different address, such as a gift. The two columns *look* like duplicates, but they hold different facts that happen to be equal at the moment of ordering.

The test is: if one copy changes, *must* the other change too? A customer's name repeated in every order row, yes: it is one fact, and it should be stored once and joined. An order's delivery address, no: it is a snapshot, and storing it on the order is correct. The same test applies to prices. An order line should keep the price paid, not look up today's product price.

```sql
SELECT student_id FROM enrolled_2024
EXCEPT
SELECT student_id FROM enrolled_2025;   -- students who did not return
```
