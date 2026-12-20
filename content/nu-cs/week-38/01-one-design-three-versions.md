---
id: w38-01-one-design-three-versions
title: "One design, three versions: the E-Games documentation"
week: 38
order: 1
minutes: 35
objectives:
  - trace how a design changed across the drafts of a project document
  - find where the ERD, the schema and the CRUD section of the final document disagree
  - explain why a document assembled from several drafts needs one source of truth
  - check a schema against its documentation automatically
sources:
  - {id: nu-ctinfmgl, scope: "Week 14/E-Games_Project_Documentation.pdf, project-documentation.md, et.pdf, Formatted and Final_Formatted E-Games documentation, Merged_E-Games_Documentation.pdf (earlier drafts: Customer, Seller, Game, Transaction)"}
  - {id: nu-ctinfmgl, scope: "Week 14/InfoMgtFinal.pdf and InfoMgtFinal_2025-03-04_0550.pdf (final deliverable: ERD, users, gamesinfo, playstoretransaction, sellerinfo)"}
  - {id: nu-ctinfmgl, scope: "Week 14/ERD Normalization Final.pdf, ERD Normalization_2025-02-22.pdf, Draft 1 Final Project InfoMgt_2025-02-14.pdf, IFM-DocumentationFormat_Converted.pdf"}
verified: false
---
# One design, three versions: the E-Games documentation

The Information Management final project asks a team to design a database, build a CRUD application on it, and document both. The week 14 folder holds eleven files for one such project, a digital game marketplace called E-Games. Read in date order, they show the design changing as the application was built. The final document then combines pieces from different stages. This lesson traces the versions and finds the seams.

## Version 1: the design on paper

The early drafts (the plain-text and markdown documentation, and the normalization worksheets) describe four tables that match the ERD:

```text
Customer(CustomerID PK, Username UNIQUE, Email UNIQUE, Password, FullName, Address)
Seller(SellerID PK, SellerName, ContactNum)
Game(GameID PK, GameName, SellerID FK, Category, Price, Developer, YearPublished)
Transaction(TransactionID PK, CustomerID FK, SellerID FK, Date, Game, Price)
```

Two problems stand out, both from week 36:

- **Transaction.Game is a name, not a key.** It stores the game's title as text, with no foreign key. Rename a game and its sales no longer match it. Two games with the same title cannot be told apart.
- **Transaction.SellerID is redundant.** Each game has one seller (Game.SellerID). Storing the seller again on each sale lets the two disagree. If a game can change sellers and the sale should record who sold it then, the column is a snapshot and can stay; the document never says which is meant.

Sellers in this version cannot log in: Seller has no username or password.

## Version 2: the schema that was built

The final deliverable's schema section shows four different tables, written in MySQL syntax:

```text
users(userID PK, username UNIQUE, passwordHash, email UNIQUE)
gamesinfo(GameID PK, GameTitle, GameDescription, Price, SellerID FK)
playstoretransaction(TransactionID PK, UserID FK, GameID FK, TransactionDate, AmountPaid)
sellerinfo(SellerID PK, SellerName, ContactInfo, Username UNIQUE, PasswordHash)
```

This is a better design in three ways:

- The transaction references the game by GameID. The redundant SellerID is gone.
- Passwords are stored as hashes (passwordHash), not as typed.
- AmountPaid records what was paid, a snapshot that survives price changes.

It also lost things: FullName, Address, Category, Developer and YearPublished no longer exist. The scenario description still promises that sellers list games "with details such as category".

## Version 3: the final document

The final document keeps version 1's ERD section (Customer with FullName and Address; Transaction with SellerID, Game and Price), then presents version 2's schema, then gives CRUD statements that match neither (lesson 02). Its conclusion names a fourth spelling, "PlayerTransaction".

The column-description table in section 3.2.1 shows the same kind of seam on a small scale. Its descriptions are shifted by one row: UserName is described as "defines if the user is Admin or Guest", Password as "the username for the account", and GameDescription as "category/genre of the game". Each description belongs to the row above or to a column that no longer exists.

## Why this happens, and the fix

The drafts' file names tell the story: Formatted, Final_Formatted, Merged, Final, Final with a timestamp. Each was edited separately, then sections were pasted together. Nobody re-read the result against the database.

The professional fix is a **single source of truth**. The schema lives in one SQL file that actually creates the database. The documentation's tables, and ideally its diagrams, are generated from that database's catalog (week 35 showed how SQLite's catalog lists tables and columns). When the schema changes, the documentation is regenerated, not edited. A cheaper version of the same idea: before submitting, run every SQL statement in the document against a fresh copy of the schema. Lesson 02 does exactly that.

The data model justification says the design "has been developed after being normalized into 3NF". Version 2 is close to 3NF. But the claim is attached to an ERD that describes version 1, whose Transaction table has a redundant SellerID. A claim about normal form is a claim about specific tables; it has to name them.

## Summary

- The drafts move from a paper design (Customer, Seller, Game, Transaction) to a built schema (users, gamesinfo, playstoretransaction, sellerinfo).
- The built schema fixes the game-name reference, the redundant seller and plain-text passwords.
- The final document mixes the old ERD, the new schema and CRUD statements matching neither.
- Generate documentation from the real schema, or at least run every statement in it before submitting.
