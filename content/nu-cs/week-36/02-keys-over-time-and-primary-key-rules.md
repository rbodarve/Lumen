---
id: w36-02-keys-over-time-and-primary-key-rules
title: "Keys over time and the primary-key rules"
week: 36
order: 2
minutes: 35
objectives:
  - work through the deck's StudentsEnrolled example and say which key claims depend on the business rules
  - explain why a key must hold for all future rows, not only for the sample
  - apply the three primary-key rules (unique, stable, not null) and the entity integrity rule
  - correct the claim that email addresses are unique because they are primary keys
sources:
  - {id: nu-ctinfmgl, scope: "03 - The Relational Database Model/The Relational Model.pdf (keys, candidate keys, the StudentsEnrolled walk-through, primary and foreign keys, constraints, null values)"}
  - {id: nu-ctinfmgl, scope: "04 - Entity Relationship Modeling/Entity Relationship Diagram.pdf (primary key rules, foreign key rules)"}
  - {id: nu-ctinfmgl, scope: "05 - Advanced Data Modeling/CTINFMGL_Lecture05.pdf (5.3 entity integrity: selecting primary keys)"}
verified: false
---
# Keys over time and the primary-key rules

Three of this week's sources discuss keys. The Relational Model deck works through one table step by step. The ERD deck gives three primary-key rules. Lecture 05 gives a longer list of considerations. Together they are mostly right. The places where they go wrong all have the same cause: they reason from the rows on the slide instead of from the rules of the business.

## The StudentsEnrolled walk-through

The deck's table has three columns: StudentID, SubjectID and Room. Each row says that a student is enrolled in a subject that meets in a room. The deck asks of three column sets: is it a key, and is it a candidate key?

| Columns | Key? | Candidate key? | Why |
|---|---|---|---|
| StudentID | no | no | One student takes several subjects. |
| StudentID, SubjectID | yes | yes | Neither column can be dropped. |
| StudentID, SubjectID, Room | yes | no | Room can be dropped and it is still a key. |

The reasoning about minimality is correct and worth copying. A **key** (a superkey) identifies each row. A **candidate key** is a key with nothing extra. Adding a column to a key always gives another key, never a candidate key.

## Where the sample misleads

In the deck's five rows, every SubjectID is different. A check that only looks at the data would say SubjectID alone is a key. It is not. The next student who enrolls in an existing subject repeats it. The sample is too small to show this.

This is the general lesson from the keys lesson last week, seen again: data can prove that a column set is **not** a key, by showing two rows that share it. Data can never prove that a column set **is** a key. Only a business rule can.

The deck's own candidate key has the same weakness. Is (StudentID, SubjectID) unique forever? Only if no student ever takes the same subject twice. A student who fails and retakes a subject breaks it. If the table keeps history, the key needs a term column: (StudentID, SubjectID, Term). If the table holds only the current term, the deck's key is fine. The right key depends on a question the deck never asks: what time span does one table cover?

Room raises a different question. If every subject meets in one room, Room depends on SubjectID alone, and storing it once per enrolled student repeats it. That is a redundancy problem, and the normalisation lessons later in the course deal with it.

## The primary-key rules

The ERD deck gives three rules for a primary key:

1. It is unique.
2. It never changes.
3. It is never null.

Rule 3 is the **entity integrity** rule that Lecture 05 names: no part of a primary key may be null, because a null cannot identify anything. The relational model requires it. SQLite enforces it fully only for an INTEGER PRIMARY KEY. For a TEXT primary key, a long-standing SQLite quirk accepts NULLs unless you add NOT NULL yourself.

Rules 1 and 2 are the reason names, addresses and phone numbers fail. The deck says this well: people share names and addresses (rule 1), move house and change numbers (rule 2).

Lecture 05 adds "simplicity" and "irreducibility". Irreducibility is just the candidate-key condition again. It also lists **applicability** (prefer a natural, business identifier) next to a recommendation to use auto-incrementing surrogate keys. These pull in opposite directions. The usual answer is to use both: an INTEGER surrogate as the primary key that other tables reference, plus a UNIQUE constraint on the natural identifier, so that duplicates are still caught.

## Two claims to correct

**"You cannot register twice with one email because the email is the primary key."** The ERD deck says this. The behaviour is real, but the cause is wrong. Any UNIQUE constraint produces it. Most systems keep the email UNIQUE and give the account an integer primary key. That way a user can change their email without every order, post and login record that references the account having to change. Using the email as primary key would break rule 2 from the same deck.

**"An auto-incremented ID will never be repeated."** The generator never hands out the same number twice in normal use. But nothing stops a program from inserting an explicit ID that already exists. What prevents the duplicate is the primary-key constraint, which rejects the row. The counter is a convenience; the constraint is the guarantee.

## Foreign keys and nulls

The deck's foreign-key rules are correct. A foreign key does not have to be unique: one customer appears on many orders. A table may have several foreign keys. A foreign key may be null: the Relational Model deck shows a Nike Air Force 1 row with a null CategoryID, a product that is in no category. Whether that null is allowed is a business decision. If every product must have a category, declare the column NOT NULL.

## Summary

- Adding a column to a key gives a key, never a candidate key.
- Sample rows can disprove a key, never prove one.
- Whether a key needs a time column depends on how much history the table keeps.
- Unique, stable, not null. Entity integrity is the not-null rule.
- UNIQUE, not the primary key, is what stops duplicate emails.
