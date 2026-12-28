---
id: w38-02-running-the-crud-section
title: "Running the CRUD section against the schema"
week: 38
order: 2
minutes: 35
objectives:
  - test every documented SQL statement against the documented schema and classify each failure
  - explain why writing a plain password into a passwordHash column defeats the column
  - decide whether a user who sells is one row in one table or two rows in two tables
  - port a MySQL schema to SQLite and note what changes
sources:
  - {id: nu-ctinfmgl, scope: "Week 14/InfoMgtFinal_2025-03-04_0550.pdf (3.1 schema definition; 4 CRUD operations; 5 joins, subqueries, aggregates, reporting)"}
verified: false
---
# Running the CRUD section against the schema

Lesson 01 suggested one check before submitting a database document: run every SQL statement in it against the schema it describes. This lesson does that for the E-Games final document. The schema is section 3.1. The statements are sections 4 and 5.

## Porting the schema first

Section 3.1 is MySQL: backticks around names, `AUTO_INCREMENT`, `UNIQUE KEY name (col)`, `KEY name (col)`. To run it in SQLite:

| MySQL | SQLite |
|---|---|
| `` `users` `` | `users` (or `"users"`) |
| `int NOT NULL AUTO_INCREMENT ... PRIMARY KEY (userID)` | `userID INTEGER PRIMARY KEY` |
| `UNIQUE KEY email (email)` | `UNIQUE (email)` |
| `KEY sellerID (sellerID)` | `CREATE INDEX ... ON gamesinfo(sellerID)` |
| `decimal(10,2)` | accepted, stored as a number |

The port turns up three errors in the schema itself, before any CRUD runs:

- sellerinfo declares `UNIQUE KEY contactNumber (contactNumber)`, but its column is called ContactInfo. MySQL rejects this as an unknown column. Section 3.2.1 calls the column ContactNumber, VARCHAR(15), so the table and its description disagree too.
- sellerinfo's column lines have stray closing backticks (`` SellerID` int ``), which MySQL also rejects. This may be a copy-and-paste error from the PDF; it is still what the document says.
- gamesinfo's foreign key line ends with leftover text from an older version: ``ON DELETE CASCADE`sellerinfo` (`SellerID`)``. MySQL rejects the extra tokens as a syntax error.

## The statements, one by one

With the schema repaired, here is what happens to the statements in section 4:

| Statement | Result | Why |
|---|---|---|
| the two `INSERT INTO users (UserType, Username, Email, Password) ...` (admin and guest) | fail | users has no UserType and no Password column |
| `INSERT INTO gamesinfo (GameName, Genre, Price, SellerID) ...` | fails | the columns are GameTitle and GameDescription |
| `INSERT INTO playstoretransaction (UserID, GameID, PurchaseDate, TotalAmount) ...` | fails | the columns are TransactionDate and AmountPaid; also, CURDATE() is MySQL only |
| `SELECT * FROM users WHERE UserType = 'Admin'` | fails | no UserType column |
| `UPDATE users SET Password = 'newpassword' ...` | fails | no Password column |
| simple SELECTs, the DELETEs, `UPDATE gamesinfo SET Price ...` | run | |
| the joins, subqueries and aggregates in section 5 | run | they use the version 2 names |

Six of the CRUD statements fail. Every failing column (UserType, Password, GameName, Genre, PurchaseDate, TotalAmount) belongs to the in-between schema in the other final file, `InfoMgtFinal.pdf` (lesson 01). Section 5 uses the revised names and works. That file's own section 5 also uses the revised names, so neither file's statements match its own schema. The pattern is lesson 01's version drift, now measurable.

## Passwords and hashes

The schema has a `passwordHash` column. The INSERT examples put `'securepassword'` into a column called Password. Suppose the column names were fixed and the value went into passwordHash: the database would then hold a plain password in a column whose name promises a hash. Anyone who reads the table, or a backup of it, learns every password.

A hash column only protects anyone if the application computes the hash before the INSERT, with a slow password-hashing function such as bcrypt or Argon2 and a per-user salt, and the database never sees the password itself. The documentation should show this, for example: `INSERT INTO users (username, passwordHash, email) VALUES (?, ?, ?)`, with the hash computed in the application. The UPDATE that "changes the password" has the same problem.

## One kind of user or two?

The CRUD section inserts a seller into users ("Insert a new Admin (Seller) into users"), with UserType 'Admin'. The schema has no UserType column, and it keeps sellers in a separate sellerinfo table with its own Username and PasswordHash. The document therefore describes two different designs for sellers:

1. **One users table with a role.** Every login is a row in users, with a role column ('customer', 'seller', 'admin'). Seller-only facts (shop name, contact) go in a sellers table whose key is also a foreign key to users: the supertype and subtype pattern from week 36.
2. **Two separate login tables.** users for customers, sellerinfo for sellers, each with its own username and password.

Design 2 has real costs. The same username can exist in both tables. Login code must search two places. A person who both buys and sells needs two accounts. Calling sellers "Admin" adds a third meaning: in most systems, an admin manages the platform, not a shop. Design 1 avoids all of this, and it is what the CRUD section seems to have been written for.

## What the reporting queries get right

Section 5's queries are worth keeping. The top-selling query groups transactions by game and counts them. The "most expensive game" query compares each price with `(SELECT MAX(price) FROM gamesinfo)`, which correctly returns every game tied at the maximum, not just one. The "users who made at least one transaction" query uses `IN (SELECT DISTINCT userID ...)`; it is safe here because userID in transactions is NOT NULL, so the NOT IN trap from week 37 lesson 05 cannot arise (and IN, unlike NOT IN, is not affected by NULLs anyway).

The outline asks for a RIGHT JOIN example. The document shows INNER and LEFT joins only.

## Summary

- Port the schema, then run every documented statement; classify each failure.
- Six CRUD statements fail because they use names from an earlier design.
- A passwordHash column only helps if the application hashes before inserting.
- One users table with roles beats separate login tables for customers and sellers.
