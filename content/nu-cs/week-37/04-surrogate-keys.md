---
id: w37-04-surrogate-keys
title: "Surrogate keys: claims and facts"
week: 37
order: 4
minutes: 30
objectives:
  - define surrogate and natural keys and say when each fits
  - correct the lecture's claims that surrogate keys violate 3NF and identify a separate entity
  - explain why sequential IDs are not a security measure
  - use INTEGER PRIMARY KEY correctly in SQLite, and remap surrogate keys when merging two tables
sources:
  - {id: nu-ctinfmgl, scope: "06 - Normalization of Database Tables/CTINFMGL_Lecture06.pdf (6.4 surrogate key considerations: characteristics, surrogate vs natural key, pros and cons, the employee example, benefits)"}
verified: false
---
# Surrogate keys: claims and facts

Section 6.4 of Lecture 06 is a long list of claims about surrogate keys. Several are true. Several are false, and two pull against each other on joins. Week 36 already argued for the common pattern: a surrogate primary key plus a UNIQUE natural key. This lesson checks the lecture's specific claims.

## Definitions

A **surrogate key** is a value the database generates, with no business meaning: 1, 2, 3, or a random UUID. A **natural key** is made of business data that already identifies the thing: an ISBN, a student number, a country code.

The lecture's list of surrogate-key traits is mostly fine: unique, generated, not edited by users. Its claim that a surrogate key "only serves for data analysis" and "can be used only in CRUD operations" means nothing useful. A surrogate key's job is to be the stable target of foreign keys.

## Claims that are true

- **Stability.** Natural data changes: people change names, departments merge, emails move. A surrogate key never needs to, so foreign keys pointing at it never need updating.
- **Compactness.** An integer is smaller than most natural keys, so indexes and foreign-key columns are smaller.
- **A key where none exists.** Some tables have no good natural key. The lecture's example of novels by co-authors is one: a title plus a varying list of authors is an awkward key. Note, though, that the lecture's own table of these novels has an ISBN column, and the ISBN is a natural key for each row.

## Claims that are false

**"Surrogate keys violate the third normal form."** They do not. 3NF forbids a non-key attribute depending on another non-key attribute. A surrogate key is a candidate key. Every other attribute depends on it directly, which is exactly what 3NF asks. Adding a surrogate does not change the dependencies among the other columns either: if the table had a transitive dependency before, it still has it, and if it did not, it still does not.

**"The primary key identifies a row, and the surrogate key identifies a separate entity."** Both identify the same row. In most designs the surrogate **is** the primary key, and the natural key is declared UNIQUE as an alternate key. The lecture's comparison table also says a natural key "can include duplicate values". A column with duplicates is not a key at all.

**"The natural key serves as a foreign key."** In the surrogate pattern it is the other way round. Foreign keys reference the surrogate, because it is the stable one. The natural key stays in its own table, protected by UNIQUE.

**"If you migrate data, there won't be any duplicate keys."** Merging two databases is where surrogate keys collide most. Both shops have a customer 1. Each side's sequence is unique only within its own database. The lecture adds that "the system will generate new, unique keys for your inserted data". That is only half of the job. A merge must give the incoming rows new IDs and also rewrite every foreign key that pointed at the old ones. The exercises practise this.

**"Auto-incrementing integers can be more secure than using business-related information."** This is half true. A surrogate in a URL does not expose business data, as a national ID number in a URL would. But sequential IDs are easy to guess. If `/orders/1041` is your order, `/orders/1042` is someone else's. When an application forgets to check that the order belongs to the user who asks, anyone can read every order by counting. This flaw is common enough to have a name: **insecure direct object reference** (IDOR). The key type is not the fix. The fix is an authorization check on every request. Random UUIDs make guessing harder, but they do not replace the check.

The lecture's list of disadvantages also says surrogate keys "require more joins". That is the true cost: to show a customer's email on an order, you join Order to Customer, because the order stores only the surrogate. It is usually a cheap join on an indexed integer. The list of benefits says the opposite, that surrogate keys "simplify joins". Both can be true at once: each join is cheaper, but you need more of them.

## SQLite detail: INT is not INTEGER

The course's project scripts declare keys as `UserID INT PRIMARY KEY`. In SQLite, only the exact type name `INTEGER PRIMARY KEY` makes the column an alias for the internal row ID, which is generated automatically. `INT PRIMARY KEY` is an ordinary column. Insert a row without a UserID and SQLite stores NULL there, with no error, because of the same NULL-in-primary-key quirk seen in week 36:

```sql
CREATE TABLE u(UserID INT PRIMARY KEY, name TEXT);
INSERT INTO u(name) VALUES ('a'), ('b');
SELECT * FROM u;    -- (NULL, 'a'), (NULL, 'b')
```

With `INTEGER PRIMARY KEY` the same inserts get 1 and 2.

The lecture's own surrogate-key example has this flaw. It calls `EmployeeID` "auto-incrementing" but declares it `EmployeeID INT PRIMARY KEY`, then inserts three employees without an EmployeeID. In SQLite all three rows get NULL. A DBMS that enforces NOT NULL on primary keys, such as PostgreSQL, rejects the insert. Other DBMSs spell the same idea `SERIAL`, `IDENTITY` or `AUTO_INCREMENT`. Each DBMS needs its own syntax. This disadvantage in the lecture's list is plainly true, like the extra column and index.

## Choosing

| Situation | Key choice |
|---|---|
| Natural identifier is stable, short and always present (ISO country code) | natural key is fine |
| Natural identifier can change (email, name) | surrogate PK, natural UNIQUE |
| No natural identifier | surrogate PK |
| Rows from several sources will be merged | surrogate PK, or UUIDs generated at the source |

## Summary

- A surrogate key is generated and meaningless; a natural key is business data.
- Surrogates do not break 3NF and do not identify "a separate entity".
- Foreign keys reference the surrogate; the natural key stays UNIQUE.
- Merging databases needs key remapping. Sequential IDs need authorization checks.
- In SQLite, write INTEGER PRIMARY KEY, not INT PRIMARY KEY.
