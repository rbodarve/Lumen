---
id: w54-03-sqlite-basics
title: "SQLite part 1: tables, CRUD, and the bugs hiding in the slides"
week: 54
order: 3
minutes: 40
objectives:
  - explain what makes SQLite different from a database server, and why Android ships it
  - write CREATE TABLE, INSERT, SELECT, UPDATE and DELETE statements that run
  - explain SQLite's type affinity, INTEGER PRIMARY KEY and STRICT tables
  - pass values as parameters, never by string concatenation, and guard UPDATE and DELETE with WHERE
sources:
  - {id: nu-ctapdevl, scope: "Week 11/My SQLite Database Part 1.pdf (44 slides, viewed as images: history; features and advantages; DDL, DML and DQL commands; storage classes; operators; expressions with the TEACHERS table; sqlite3 and .databases; CREATE TABLE TEACHERS; DROP TABLE; INSERT syntax and five rows; SELECT; UPDATE with and without WHERE; DELETE with and without WHERE)"}
verified: false
---
# SQLite part 1: tables, CRUD, and the bugs hiding in the slides

## What SQLite is

SQLite is a relational database in a library. D. Richard Hipp released it in August 2000. There is no server process: the app opens a single file and reads and writes it directly. There is nothing to install or configure, and the file works on any platform.

That is why Android includes it. Each app can keep a private database file in its own storage, and nothing else needs to run. The same engine sits inside Python (`import sqlite3`), browsers and many desktop programs. All examples below were run with Python's `sqlite3` module (SQLite 3.53) [ran].

The slides group SQL commands into three families:

| Family | Commands | Does |
|---|---|---|
| DDL (definition) | CREATE, ALTER, DROP | changes the structure |
| DML (manipulation) | INSERT, UPDATE, DELETE | changes the rows |
| DQL (query) | SELECT | reads rows |

Dot commands such as `.databases` and `.tables` belong to the `sqlite3` command-line shell, not to SQL. Running `sqlite3 example.db` creates the file if it does not exist.

## The slides' table, corrected

The slides create the TEACHERS table like this:

```sql
CREATE TABLE TEACHERS(
   ID INT PRIMARY KEY NOT NULL,
   NAME TEXT NOT NULL,
   SUBJECT TEXT NOT NULL,
);
```

It does not run. The comma after the last column gives `near ")": syntax error` [ran]. A better version:

```sql
CREATE TABLE teachers(
   id      INTEGER PRIMARY KEY,
   name    TEXT NOT NULL,
   subject TEXT NOT NULL
) STRICT;
```

Two changes beyond the comma need explaining.

**INTEGER, not INT.** Only a column declared exactly `INTEGER PRIMARY KEY` becomes the table's *rowid*: SQLite numbers new rows for you. With `INT PRIMARY KEY`, an insert without an id stores NULL as the key [ran], because SQLite allows NULL in other primary keys for historical reasons. The slides' `NOT NULL` hides this, but you then have to invent ids yourself.

**Type affinity, and STRICT.** The storage classes on the slides are NULL, INTEGER, REAL, TEXT and BLOB. A column's declared type is only a preference: SQLite stored the text `'abc'` in the slides' `ID INT` column without complaint, and turned the text `'7'` into the integer 7 [ran]. Adding `STRICT` at the end of CREATE TABLE makes SQLite reject wrong types: "cannot store TEXT value in INTEGER column" [ran].

The DROP TABLE slide says DROP also removes "permission specifications". SQLite has no users or permissions (no GRANT); the file's operating-system permissions decide who may open it. That sentence comes from a description of server databases.

## CRUD with the TEACHERS rows

The five rows from the slides: (1, Jim, English), (2, John, Geology), (3, Watson, French), (4, Holmes, Chemistry), (5, Tony, Physics).

```sql
INSERT INTO teachers (id, name, subject) VALUES (1, 'Jim', 'English');
SELECT name, subject FROM teachers WHERE id = 5;          -- Tony, Physics
SELECT COUNT(*) AS count_num FROM teachers;               -- 5
UPDATE teachers SET subject = 'Spanish' WHERE id = 3;     -- one row
DELETE FROM teachers WHERE id = 2;                        -- one row
```

Name the columns in INSERT, as in the slides' first syntax. The second syntax (values only, in table order) breaks silently when someone adds a column.

## UPDATE and DELETE without WHERE

Slide 39 shows:

```sql
UDATE TEACHERS
SET SUBJECT = 'Spanish'
```

"UDATE" is a syntax error [ran]. Spelled correctly, the statement has no WHERE, so it changes **every** row: all five teachers now teach Spanish (rowcount 5) [ran]. The slide's output table shows exactly that. `DELETE FROM TEACHERS;` on slide 43 likewise empties the table.

Habits that prevent this:

- Write the WHERE clause first, then the SET.
- Run the same WHERE as a SELECT and check the rows before you change them.
- In code, check the number of affected rows; if you expected one and got five, roll back the transaction.

## Values are parameters, not text

An app searches teachers by a name the user typed. Building the SQL by joining strings:

```python
sql = f"SELECT * FROM teachers WHERE name = '{name}'"
```

If the user types `x' OR '1'='1`, the query returns every row: all 5 rows of the TEACHERS table instead of 0 [ran]. This is SQL injection. With a parameter, the value is never read as SQL:

```python
conn.execute("SELECT * FROM teachers WHERE name = ?", (name,))   # 0 rows [ran]
```

On Android the same rule holds: `db.rawQuery("SELECT * FROM teachers WHERE name = ?", new String[]{name})`, or `db.insert(table, null, contentValues)`, which builds the parameters for you.

## SQLite inside an Android app

Part 2 of the course builds this, but the shape is worth knowing now:

```text
  SQLiteOpenHelper subclass
     onCreate(db)    runs once, when the file does not exist: CREATE TABLE ...
     onUpgrade(db)   runs when you raise the version number: migrate the tables
  getWritableDatabase() / getReadableDatabase()  open the file
  insert / query / update / delete               with ContentValues and selectionArgs
```

Database work can be slow, so do it off the main thread. Android's Room library wraps SQLite with compile-time-checked queries and is Google's recommended way today; it still uses the same SQL. Android Studio's App Inspection shows the live database of a running app, which helps when a query returns nothing.

## Summary

- SQLite is a serverless, single-file database; Android, Python and browsers embed it.
- The slides' CREATE TABLE fails on a trailing comma; use INTEGER PRIMARY KEY for automatic ids and STRICT to enforce types.
- An UPDATE or DELETE without WHERE changes every row; write WHERE first and check affected rows.
- Pass user values as parameters (`?` and selectionArgs) to prevent SQL injection.
- On Android: SQLiteOpenHelper with onCreate and onUpgrade, or Room; work off the main thread.
