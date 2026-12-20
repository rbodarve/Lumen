---
id: w35-05-integrity-rules-and-relationships
title: "Integrity rules and relationships: what the DBMS guarantees and how tables connect"
week: 35
order: 5
minutes: 35
objectives:
  - state entity, referential, domain, check, default and unique integrity and the constraint for each
  - implement one-to-one, one-to-many and many-to-many relationships with the right keys
  - explain what "relation" means in the relational model, and why it is not "relationship"
  - find orphan rows that break referential integrity
sources:
  - {id: nu-ctinfmgl, scope: "03 - The Relational Database Model/CTINFMGL_Lecture03.pdf (3.3 integrity rules: entity, referential, domain, check, default, unique; integrity rule constraints and business rules; 3.6 relationships: basic terminology, one-to-one Person/Passport, one-to-many Department/Employee, many-to-many Student/Course via Enrollment, bookstore examples)"}
verified: false
---
# Integrity rules and relationships: what the DBMS guarantees and how tables connect

Integrity rules are the guarantees a relational DBMS enforces on every change. Relationships are what those guarantees protect. Lecture 03 covers both; this lesson adds the constraint behind each rule and corrects one widespread misunderstanding about the word "relation".

## Integrity rules

| Rule | Guarantee | Constraint |
|---|---|---|
| entity integrity | every row has a primary key value, and no two are equal | `PRIMARY KEY` (implies unique, not NULL) |
| referential integrity | every foreign key value matches an existing key, or is NULL | `REFERENCES parent(key)` |
| domain integrity | each value has the column's type and allowed range | data type, `NOT NULL`, `CHECK` |
| check | a condition holds on each row | `CHECK (expression)` |
| default | a missing value gets a set value | `DEFAULT value` |
| unique | no duplicates in a column or column set | `UNIQUE` |

Referential integrity also decides what happens when a parent row is deleted or its key changes. The lecture says the rule makes such deletes "impossible". That is one choice, `ON DELETE RESTRICT` (or NO ACTION). Others exist: `CASCADE` deletes the children too (deleting an order deletes its lines), and `SET NULL` keeps the children but clears the link. The right choice is a business rule. Deleting a customer should probably not delete their order history.

## "Relation" is not "relationship"

The lecture says the term relation "is more often used to describe the relationships that exist between the tables". In the relational model it is the other way round. Codd's word **relation** means a table: a set of tuples (rows) over a fixed set of attributes (columns). The "relational" in "relational database" refers to these tables, not to links between them. The links are **relationships**, stored as matching key values. The mix-up is common, which is why it is worth fixing early. A database with a single table and no relationships at all is still relational.

## Three cardinalities, three implementations

**One-to-many**: put a foreign key on the many side. Each Employee has `department_id`, and a department has many employees.

**Many-to-many**: add a junction table with two foreign keys, whose pair is the primary key. Student–Course becomes `enrollment(student_id, course_id)`. Lesson 02 did the same for books and authors. A junction table often gathers attributes of its own, such as an enrollment's grade or an order line's quantity.

**One-to-one**: put a foreign key on one side *and make it UNIQUE*. Without UNIQUE, a `passport.person_id` column allows one person to have many passports, which is one-to-many. The lecture's example also claims that "each person has exactly one passport". Many people have none, and some citizens of two countries have two. So the real rule is "each passport belongs to one person", plus perhaps "at most one passport per person *per country*". The latter is `UNIQUE (person_id, country)`. Ask both directions, and ask about zero.

The lecture's bookstore example of many-to-many is customers and orders, "in case of joint orders". It is valid if joint orders are real, but it is an unusual rule. It would change every query that asks "whose order is this?". A clearer many-to-many in a bookstore is books and authors, or orders and products through order lines.

## Finding orphans

An **orphan** is a child row whose foreign key matches no parent. It happens when constraints are missing or switched off, for example in SQLite without `PRAGMA foreign_keys = ON` (lesson 02), or after importing data from files. Before turning constraints on for an existing database, find the orphans first:

```sql
SELECT e.* FROM enrollment e
LEFT JOIN student s ON s.id = e.student_id
WHERE s.id IS NULL;
```

The left join keeps every enrollment. Where no student matches, the student columns are NULL, and those are the orphans.
