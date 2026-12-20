---
id: w38-03-cascading-deletes-and-history
title: "Cascading deletes and keeping history"
week: 38
order: 3
minutes: 30
objectives:
  - trace what one DELETE removes when foreign keys cascade through several tables
  - choose between CASCADE, RESTRICT, SET NULL and soft deletion for each relationship
  - explain why sales records must outlive the users and products they mention
  - implement soft deletion and a restricting foreign key in SQLite
sources:
  - {id: nu-ctinfmgl, scope: "Week 14/InfoMgtFinal_2025-03-04_0550.pdf (3.1 schema definition: ON DELETE CASCADE on gamesinfo and playstoretransaction; 4.4 delete operations; 5.1.3 total revenue)"}
verified: false
---
# Cascading deletes and keeping history

Every foreign key in the E-Games final schema ends with `ON DELETE CASCADE`. Section 4.4 of the document then shows three DELETE statements: a game, a user and a transaction. Each looks harmless alone. Together with the cascades, they quietly rewrite the shop's financial history. This lesson traces exactly what is lost and what to do instead.

## What the cascades do

The schema has three cascading foreign keys:

```text
gamesinfo.SellerID            -> sellerinfo   ON DELETE CASCADE
playstoretransaction.UserID   -> users        ON DELETE CASCADE
playstoretransaction.GameID   -> gamesinfo    ON DELETE CASCADE
```

`ON DELETE CASCADE` means: when the referenced row is deleted, delete every row that references it. Follow the chains:

- `DELETE FROM users WHERE UserID = 2` deletes user 2 **and every purchase they ever made**.
- `DELETE FROM gamesinfo WHERE GameID = 1` deletes the game **and every sale of it**, by every customer.
- Deleting a seller deletes their games, which deletes every sale of those games. One statement can remove a large share of all transactions.

After any of these, section 5's `SELECT SUM(amountPaid) AS totalRevenue` reports a smaller number for months that are already closed. Nothing logs what was removed.

## Why sales must outlive users and games

A sale is a record of something that happened: money changed hands at a price on a date. Removing the game from the catalogue, or closing a customer's account, does not undo the sale. Businesses must keep sales records for tax and audit; in the Philippines, as in most countries, the tax authority requires books and receipts to be kept for several years. Customers also expect to see their purchase history.

So the question for each foreign key is not "what should happen to the children?" in general. It is: **is the child a part of the parent, or a record that mentions it?**

| Child | Relationship to parent | Sensible rule |
|---|---|---|
| order lines of an order | part of it | CASCADE |
| a sale that mentions a user or game | a record that mentions it | RESTRICT, or soft delete the parent |
| a game listed by a seller | owned, but has sales | RESTRICT while sales exist |
| an optional link, such as a product's category | optional | SET NULL |

## The four options

- **CASCADE**: delete the children too. Right for parts of a whole.
- **RESTRICT** (or the default, **NO ACTION**): refuse to delete a parent that still has children. The DELETE fails with a foreign key error. This forces the application to decide what to do.
- **SET NULL**: keep the children and clear their foreign key. Right only when the link is optional, and wrong for a sale, which would then belong to nobody.
- **Soft delete**: never delete the parent row. Mark it instead, with a column such as `is_active` or `deleted_at`. The catalogue and login queries filter on it; history queries do not.

For E-Games, a reasonable design: users and games get a `deleted_at` column; sales reference them with RESTRICT; "delete my account" sets deleted_at and stops the login; "remove a game" sets deleted_at and hides it from the store. Total revenue for last March stays the same forever.

## Soft deletion and privacy

Soft deletion keeps personal data, which raises a fair question: what if a user asks for their data to be erased? Data-protection laws, including the Philippines' Data Privacy Act of 2012, give people rights over their personal data. Erasing a person does not require erasing the sales. The usual approach is to **anonymise** the user row: replace the username, email and other personal fields with placeholders, and keep the row and its ID so that the sales still add up. The financial record stays; the person is no longer identifiable from it.

## Two smaller points in the same table

- `TransactionDate timestamp NULL DEFAULT CURRENT_TIMESTAMP` allows a sale with no date. A sale always has a date; the column should be NOT NULL.
- Section 4.4 also deletes a transaction directly. Correcting a sale by deleting it destroys the audit trail. Accounting systems record a **reversal**: a new row with a negative amount, which keeps both events visible.

## In SQLite

SQLite supports all four rules, but only when foreign keys are switched on with `PRAGMA foreign_keys = ON` for each connection (week 35). Without that pragma, no rule runs at all: neither the cascade nor the restriction.

```sql
CREATE TABLE sale (
  sale_id  INTEGER PRIMARY KEY,
  user_id  INTEGER NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
  game_id  INTEGER NOT NULL REFERENCES games(game_id) ON DELETE RESTRICT,
  sold_at  TEXT NOT NULL,
  amount_centavos INTEGER NOT NULL
);
```

## Summary

- ON DELETE CASCADE on a record that mentions a parent deletes history.
- Ask whether the child is part of the parent (cascade) or a record about it (restrict).
- Soft delete parents that have history; anonymise them for erasure requests.
- Correct a sale with a reversal row, not a DELETE.
