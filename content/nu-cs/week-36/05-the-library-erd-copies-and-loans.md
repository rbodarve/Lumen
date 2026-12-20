---
id: w36-05-the-library-erd-copies-and-loans
title: "The library ERD: copies and loans"
week: 36
order: 5
minutes: 35
objectives:
  - find what the lecture's library exercise cannot record, by testing it against ordinary events
  - separate a title (identified by ISBN) from a physical copy
  - model borrowing as a Loan entity with its own key, so that the same book can be borrowed again
  - enforce "a copy is out to at most one borrower" with a partial unique index in SQLite
sources:
  - {id: nu-ctinfmgl, scope: "04 - Entity Relationship Modeling/CTINFMGL_Lecture04.pdf (4.2 developing an ER diagram: the library system exercise, its entities, relationships, instructions and tips)"}
verified: false
---
# The library ERD: copies and loans

Lecture 04 ends with an exercise: draw an ERD for a small library. It gives four entities (Book, Author, Publisher, Borrower) and three relationships. Author writes Book is many-to-many. Book published by Publisher is many-to-one. Borrower borrows Book is many-to-many, with BorrowDate and ReturnDate on the relationship. The lecture's answer uses two junction tables, AuthorBook and BorrowerBook.

The week 35 lessons already repaired a library model's authors and publishers. This lesson tests the borrowing part. The method is simple: take ordinary events in a library and ask whether the design can record them.

## Test 1: the library owns three copies

Book's primary key is the ISBN. An ISBN identifies a **title** in one edition, not a physical object. A library that owns three copies of a popular textbook has three objects on the shelf and one ISBN.

With BorrowerBook(BorrowerID, ISBN, BorrowDate, ReturnDate), two students who borrow the same textbook at once produce two rows with the same ISBN. Nothing says which copy each one has. When one copy comes back damaged, the library cannot tell whose it was.

The fix is a second entity:

```text
Book(ISBN PK, Title, Genre, PublishedDate, PublisherID FK)
Copy(CopyID PK, ISBN FK, Barcode UNIQUE, Shelf, Condition)
```

Book to Copy is one-to-many. Borrowing links a borrower to a **copy**, not to a book. This title-versus-item split appears in almost every inventory: a product and the units in stock, a flight and its seats, a course and its sections.

## Test 2: the same student borrows the same book again

A junction table's usual primary key is its two foreign keys. For BorrowerBook that is (BorrowerID, ISBN). In SQLite:

```sql
CREATE TABLE borrower_book (
  borrower_id INTEGER, isbn TEXT, borrow_date TEXT,
  PRIMARY KEY (borrower_id, isbn)
);
```

The first loan goes in. When the same student borrows the same book next term, the second row has the same key and is rejected. The design can only remember one loan per student per book, ever.

Adding BorrowDate to the key would work, but it makes the key clumsy, and every reference to a loan (for example, a fine) needs three columns. The cleaner answer is to admit that a loan is an **event** with a life of its own. Give it its own entity and its own key:

```text
Loan(LoanID PK, CopyID FK, BorrowerID FK, BorrowDate, DueDate, ReturnDate)
```

Many-to-many relationships that carry dates are often like this. Each occurrence is a thing the business talks about: "loan 4182 is overdue". Such a thing deserves an ID.

## Test 3: the book is still out

ReturnDate is unknown while the copy is out. Here a NULL is the right value: it means "not returned yet". The open loans are then `WHERE ReturnDate IS NULL`, and an overdue list adds `AND DueDate < date('now')`.

## Test 4: two people cannot hold one copy

A copy can be on many loans over time, but on at most one **open** loan. A plain UNIQUE on CopyID would forbid history. SQLite supports a **partial index**, which applies only to the rows that match a WHERE clause:

```sql
CREATE UNIQUE INDEX one_open_loan_per_copy
ON loan(copy_id) WHERE return_date IS NULL;
```

Returned loans are outside the index, so a copy can have any number of them. A second open loan on the same copy breaks the index and is rejected. The rule now lives in the database, not only in the application code.

## Test 5: the published date

The lecture puts PublishedDate on Book and also on the Author-writes-Book relationship, described as when the book was published by the author. A book has one publication date per edition, and the publisher publishes it, not the author. Storing it twice lets the copies disagree. Keep it on Book. If co-authors need an order on the cover, the junction table can hold an AuthorOrder column instead: that is a fact about this author on this book.

## The repaired design

```text
Author(AuthorID PK, FirstName, LastName, BirthDate)
Publisher(PublisherID PK, Name, Address, Phone)
Book(ISBN PK, Title, Genre, PublishedDate, PublisherID FK)
BookAuthor(ISBN FK, AuthorID FK, AuthorOrder)   PK (ISBN, AuthorID)
Copy(CopyID PK, ISBN FK, Barcode UNIQUE, Shelf, Condition)
Borrower(BorrowerID PK, FirstName, LastName, Email UNIQUE)
Loan(LoanID PK, CopyID FK, BorrowerID FK, BorrowDate, DueDate, ReturnDate)
```

## Summary

- Test a design against ordinary events before drawing it neatly.
- An ISBN identifies a title; a Copy table identifies the objects.
- A repeated event with dates becomes its own entity with its own key.
- A NULL ReturnDate means "still out".
- A partial unique index allows many past loans but one open loan per copy.
