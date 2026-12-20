---
id: w35-02-from-logical-to-physical-the-library-model
title: "From logical to physical: repairing the library model"
week: 35
order: 2
minutes: 40
objectives:
  - check that a logical model's attributes and keys can actually hold its stated relationships
  - resolve a many-to-many relationship with a junction table
  - write a physical model in SQLite with types, keys, foreign keys and only the indexes that help
  - avoid the SQLite foreign-key pitfall of a pragma set inside a transaction
sources:
  - {id: nu-ctinfmgl, scope: "02 - Database Models/CTINFMGL_Lecture02.pdf (degrees of data abstraction: conceptual university example, logical and physical library management examples with discussion points; data types, keys, indexes, normalization and storage considerations)"}
verified: false
---
# From logical to physical: repairing the library model

Lecture 02 ends with one example carried through two levels: a library system, first as a logical model and then as a physical one. The idea is right: the physical model adds data types, indexes and storage details to the logical one. But the example's tables cannot hold the relationships its own text describes, and the physical version copies those tables unchanged. Repairing it is a good exercise in checking a model against its rules.

## What the model says

The logical model has five entities:

- **Book**: ISBN (primary key), Title, Author, Genre, Publication Year;
- **Author**: AuthorID (primary key), AuthorName;
- **Publisher**: PublisherID (primary key), PublisherName;
- **LibraryMember**: MemberID (primary key), MemberName, Address, Email;
- **LibraryLoan**: LoanID (primary key), BookISBN (foreign key), MemberID (foreign key), LoanDate, DueDate.

Its relationships say that an author can write several books and a book can have one or more authors, that a book is published by a publisher, and that a member can borrow several books.

## Three problems

**1. A many-to-many with nowhere to live.** "A book is written by one or more authors" and "an author writes several books" make Author–Book many-to-many. But Book has a single `Author` attribute, and nothing links Book to the Author entity. A single column cannot hold two authors without breaking the rule that each value is atomic, and it duplicates the name already stored in Author. A many-to-many relationship needs a **junction table**: `BookAuthor(isbn, author_id)`, with the pair as its primary key and a foreign key to each side.

**2. A relationship without a foreign key.** "A book is published by a publisher" is one-to-many (one publisher, many books). Book has no `PublisherID`, so the relationship is drawn but not stored. Following last lesson's rule, the foreign key goes on the many side: `Book.publisher_id`.

**3. Copies of a book.** LibraryLoan refers to a book by ISBN. A library usually owns several copies of the same ISBN, and a loan is of one copy. Lecture 03 itself suggests (ISBN, CopyNumber) as a key. A `Copy` table, with a foreign key to Book, lets two members borrow the same title at once. Whether this is needed depends on the library, which is exactly the kind of business rule to confirm with stakeholders.

The physical model then repeats the five entities unchanged and says to "ensure that each table is in at least the third normal form". With an `Author` column beside an Author table, it is not. Normalisation comes later in the course, but the redundancy is visible now.

## Indexes that help, and one that does not

The physical model suggests an index on ISBN in the Book table. ISBN is already Book's primary key, and every DBMS indexes a primary key automatically. SQLite, for example, creates an automatic index for a text primary key. A second index on the same column costs space and slows every insert, and it speeds up nothing. The other suggestion is right: index the foreign keys (`LibraryLoan.copy_id`, `BookAuthor.author_id`), because joins and deletes look them up.

## A note on the text itself

The physical-model slide opens with "Certainly! Let's continue with the example of a library management system". That is how a chat assistant begins a reply. It suggests the passage was drafted with one and not fully edited. That is not wrong in itself. But it explains why the logical and physical models were never checked against each other. Generated drafts need the same review as any other source, and this lesson is an example of that review.

## The repaired physical model in SQLite

```python
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("PRAGMA foreign_keys = ON")     # must run outside a transaction
con.executescript("""
CREATE TABLE publisher (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE author    (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE book (
    isbn TEXT PRIMARY KEY CHECK (length(isbn) IN (10, 13)),
    title TEXT NOT NULL,
    genre TEXT,
    pub_year INTEGER CHECK (pub_year BETWEEN 1450 AND 2100),
    publisher_id INTEGER REFERENCES publisher(id));
CREATE TABLE book_author (
    isbn TEXT REFERENCES book(isbn),
    author_id INTEGER REFERENCES author(id),
    PRIMARY KEY (isbn, author_id));
CREATE INDEX book_author_by_author ON book_author(author_id);
""")
```

The composite primary key of `book_author` also serves lookups by ISBN, so only the author side needs its own index.

SQLite has one pitfall here. Foreign keys are enforced only when `PRAGMA foreign_keys = ON` has been run on that connection, and the pragma is silently ignored if a transaction is already open. Python's `sqlite3` opens a transaction implicitly before an INSERT. So the pragma belongs at the start, right after connecting. Set it after an INSERT and it does nothing, with no error.
