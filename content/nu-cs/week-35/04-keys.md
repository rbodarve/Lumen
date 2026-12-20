---
id: w35-04-keys
title: "Keys: super, candidate, primary, alternate, composite, unique and foreign"
week: 35
order: 4
minutes: 35
objectives:
  - define each kind of key and show how they nest
  - test whether a set of columns is a superkey of a given table, and what such a test can and cannot prove
  - choose a primary key among candidates, and say why emails and names make poor ones
  - state how NULLs behave in a UNIQUE column, and that it differs between DBMSs
sources:
  - {id: nu-ctinfmgl, scope: "03 - The Relational Database Model/CTINFMGL_Lecture03.pdf (3.1 logical view of data; 3.2 keys: primary, foreign, unique, super, candidate, alternate, composite, with two sets of examples)"}
verified: false
---
# Keys: super, candidate, primary, alternate, composite, unique and foreign

Lecture 03 lists seven kinds of key, then gives a second set of examples for the same terms. The definitions are mostly right. Three of the examples are not. Since keys hold the whole relational model together, it is worth getting the terms exact.

## How the keys nest

```text
superkey      any set of columns whose values identify each row
  candidate   a superkey with no unnecessary column (minimal)
    primary   the one candidate chosen to identify rows; never NULL
    alternate every other candidate (usually declared UNIQUE)
composite     any key made of two or more columns
foreign       a column (or set) whose values must match a key in another table
```

Take a `student` table with `id`, `email`, `name` and `dob`. {id} is a superkey, and so is {id, name, dob}. The lecture uses this second one as its superkey example. Only {id} is minimal, so it is a candidate. If emails are unique, {email} is also a candidate. Pick {id} as primary and {email} becomes an alternate key.

"Composite" describes a key's size, not its role. A composite key can be a candidate, a primary key or a foreign key. A junction table's primary key, such as `book_author(isbn, author_id)` from lesson 02, is composite. So is the lecture's library example (ISBN, CopyNumber).

## Three examples to correct

- **"In a Courses table, you might have a foreign key referencing StudentID."** A course has many students, so a single StudentID column in Courses cannot hold them. The lecture's own section on relationships puts the foreign keys in an Enrollment junction table. That is where they belong.
- **"Both the employee ID and the employee SSN could be alternate keys."** An alternate key is a candidate that was *not* chosen as primary. If both are candidates and one is the primary key, only the other is an alternate. The correct sentence is: both could be candidate keys; whichever is not chosen is the alternate key.
- **"(Email) is chosen as the primary key."** This is allowed, but it is a weak choice. People change emails, and a primary key is copied into every foreign key that refers to it, so one change ripples through many tables. Good primary keys are unique, never NULL, short and *stable*. A surrogate key, a generated integer with no meaning, meets all four. Keep email as an alternate key with a UNIQUE constraint.

## Unique keys and NULL

The lecture says a unique key "can allow one instance of a null value". That is how Microsoft SQL Server behaves. It is not the SQL standard, and it is not how most systems work. SQLite, PostgreSQL, MySQL and Oracle all accept *many* NULLs in a UNIQUE column, because NULL means "unknown", and two unknowns are not known to be equal. A quick test in SQLite inserts two rows with NULL email into a UNIQUE column, and both are stored. If "at most one missing email" is a real rule, it must be written explicitly, for example with a partial unique index. Do not assume the DBMS does it for you.

## What data can and cannot tell you

You can test a set of columns against the rows in a table: if two rows share the same values, the set is not a superkey. That test can only *refute* a key. Ten thousand rows with unique names do not make name a key; the next customer may share a name. Keys come from business rules ("the registrar never reuses a student number"), and the data can only show when a proposed key is wrong.

```python
from itertools import combinations

def is_superkey(rows, cols):
    seen = {tuple(r[c] for c in cols) for r in rows}
    return len(seen) == len(rows)

def candidate_keys(rows, attrs):
    found = []
    for k in range(1, len(attrs) + 1):
        for cols in combinations(attrs, k):
            if is_superkey(rows, cols) and not any(set(f) <= set(cols) for f in found):
                found.append(cols)
    return found
```

`candidate_keys` returns the minimal column sets that are unique *in this data*. Treat the result as a list of keys to confirm with the business, not as the answer.
