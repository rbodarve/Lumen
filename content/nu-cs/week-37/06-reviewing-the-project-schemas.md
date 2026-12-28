---
id: w37-06-reviewing-the-project-schemas
title: "Reviewing the project schemas"
week: 37
order: 6
minutes: 40
objectives:
  - make a hand-written CREATE TABLE script run, and explain each error SQLite reports
  - find derived columns, wrong types and too-narrow types in a project schema
  - list what a typed EAV design and a role hierarchy still fail to enforce, and add the constraints that can
  - map the final-project documentation outline and rubric to the lessons of this course
sources:
  - {id: nu-ctinfmgl, scope: "Week 9/Entity Attribute Value Project.pdf (a game store's CRUD plan and CREATE TABLE script)"}
  - {id: nu-ctinfmgl, scope: "Week 9/flexible-auth-schema.sql (users, typed EAV attributes, role hierarchy, permissions, audit log, indexes)"}
  - {id: nu-ctinfmgl, scope: "Week 5/DATA MODEL.pdf (conceptual, logical and physical model prompts)"}
  - {id: nu-ctinfmgl, scope: "Week 11/IFM-DocumentationFormat.pdf and IFM_FinalProjectRubrics.pdf; CTINFMGL_Course-OutlineUpdated.pdf (assessment)"}
verified: false
---
# Reviewing the project schemas

Weeks 5 to 11 of the course lead to a final project: a database with a working CRUD application and its documentation. Two schema files from week 9 show where such projects start. One is a student team's first CREATE TABLE script for a game store. The other is a larger sample schema for flexible user accounts and permissions. Reviewing both uses nearly every idea from weeks 35 to 37.

## Part 1: the game-store script does not run

The team's plan lists CRUD operations for users, games, transactions and sellers, then gives five CREATE TABLE statements. Fed to SQLite, the first statement already fails. SQLite stops at the first error in each statement. Fixing one error at a time, statement by statement, you meet these kinds:

1. **Missing commas.** Column definitions must be separated by commas. After the first column of Users, every definition in the script lacks one. For Users, SQLite reports `near "Email": syntax error`. The error points one column late: SQLite allows a type name of several words, so it reads `BOOLEAN Username VARCHAR(50)` as one long type for UserType, and only fails at Email.
2. **A type in parentheses.** Games declares `DatePublished (DateTime)`. SQLite reports `near "(": syntax error`. Write the type without parentheses: `DatePublished DATETIME`.
3. **A foreign key on a column that does not exist.** `FOREIGN KEY (GameID) REFERENCES Games(GameID)` appears in Playstore and SellerInfo, but neither table declares a GameID column. Transaction has the same flaw four times: UserID, GameID, SellerID and PlaystoreID are constrained but never declared. SQLite: `unknown column "GameID" in foreign key definition`. The column must be declared first, then constrained.
4. **Columns after a table constraint.** A FOREIGN KEY line is a table constraint, and all column definitions must come before the first one. Declare GameID in Playstore and SQLite still fails, now with `near "TotalGames": syntax error`. Transaction (Date, Amount) and SellerInfo (SellerName, ContactNo.) have the same order.
5. **A reserved word as a table name.** `CREATE TABLE Transaction` is a syntax error, because TRANSACTION is an SQL keyword. Name it `Transactions` or `Purchase`, or quote it.
6. **A period in a column name.** `ContactNo. DOUBLE` fails at the period.

One error does **not** stop SQLite, which is worse. `Game Name VARCHAR(50)` is accepted: SQLite reads a column called `Game` whose type is the text "Name VARCHAR(50)". The table is created, with the wrong column name, and no warning. Use `GameName` or `game_name`; never put spaces in names.

## Part 1b: the script runs but the design is wrong

Fixing syntax is the easy half. With the commas in place, the design still has problems that lessons in this course predict:

- **ContactNo as DOUBLE.** A phone number stored as a floating-point number loses its leading zero: '0123643' becomes 123643.0. Codes made of digits are text (week 36).
- **Price and Amount as FLOAT.** Binary floating point cannot store most decimal fractions exactly: in SQLite, `0.1 + 0.2 = 0.3` is false. Money is usually stored as an integer number of centavos, or as an exact DECIMAL type in DBMSs that have one.
- **UserType BOOLEAN.** Two kinds of user (admin and customer) fit a true/false flag today. A third kind, such as a seller who logs in, does not. A role column with a CHECK list, or a roles table, grows without a schema change. SQLite also does not enforce BOOLEAN: it stores 'maybe' in such a column without complaint.
- **Playstore.TotalGames and TotalRevenue.** These are derived values: they can be computed with COUNT and SUM. Stored, they go stale the first time a transaction is added without updating them. Compute them in a query or a view.
- **Playstore with one GameID.** A store with one game column holds one game, the same mistake as the Order with one ProductID in week 36.
- **INT PRIMARY KEY.** In SQLite this does not generate keys (lesson 04).

## Part 2: the flexible-auth sample schema

The second file is well-formed SQL. It has users, a **typed EAV** table for extra user attributes, roles with a parent role, permissions on resources, and an audit log. It is a good design to study, because it shows how much a careful schema still leaves to the application.

**Typed EAV.** Each attribute value row has four value columns: StringValue, NumberValue, DateValue and BooleanValue. A definitions table records each attribute's DataType and IsRequired flag. Nothing connects them. A row can set all four value columns, or none, and IsRequired is never checked. One constraint the database can enforce is "exactly one value column is set":

```sql
CHECK ((StringValue IS NOT NULL) + (NumberValue IS NOT NULL)
     + (DateValue IS NOT NULL) + (BooleanValue IS NOT NULL) = 1)
```

In SQLite, each `IS NOT NULL` test gives 1 or 0, so the sum counts the filled columns. That the filled column matches the DataType, and that required attributes exist, still needs application code or triggers.

**UpdatedAt.** `DEFAULT CURRENT_TIMESTAMP` fills the column on insert only. After an UPDATE, UpdatedAt keeps its old value. Keeping it current needs a trigger or the application.

**Expiring roles.** UserRoles has an ExpiresAt column and the primary key (UserID, RoleID). When a role expires, it cannot be granted again: the old row still holds the key. This is the library-loan problem from week 36 in a new place. Either delete expired rows (and lose history), or give each grant its own ID. RolePermissions has the same shape: ExpiresAt with the key (RoleID, PermissionID).

**Role cycles.** ParentRoleID references Roles, so roles form a tree. Nothing stops role 1 having parent 2 while role 2 has parent 1. Code that walks up the hierarchy then loops forever. A recursive query with a depth limit, or a check on every update, is needed. Resources have the same risk through ParentResourceID.

**Redundant indexes.** The script creates an index on UserAttributeValues(UserID, AttributeID), which is already the primary key, so SQLite already has that index. The index on RoleAttributeValues(RoleID, AttributeID) repeats its primary key in the same way. It also indexes UserRoles(UserID) and RolePermissions(RoleID). Each is the first column of a composite primary key. SQLite can already search the key's index by its first column, so these indexes cost writes and space for no gain. Week 35's library model had the same redundant ISBN index.

## Part 3: the documentation and the rubric

The final-project documentation outline has eight sections. The lessons map to them directly:

| Outline section | Lessons |
|---|---|
| 2 Data modeling: scenario, ERD, entities, relationships and cardinalities | week 35 data models; week 36 lessons 03–05 |
| 3 Schema design: SQL scripts, types and constraints, keys | week 36 lessons 01–02; week 37 lessons 04 and 06 |
| 4 CRUD operations | week 37 lesson 05 |
| 5 Joins, subqueries, aggregates | week 37 lesson 05; week 35 set operators |

The outline lists RIGHT JOIN among the joins to show. SQLite has supported RIGHT and FULL OUTER JOIN since version 3.39 (2022); older tutorials say it does not.

The rubric weights functionality at 30%, user interface at 20%, database design at 30% and documentation at 20%. Database design and documentation together are half the grade. Database design is all about the schema, and so are sections 2 and 3 of the documentation. The week 5 data-model prompts ask the same questions in their physical-model part: data types, indexes, constraints and normalization. A schema reviewed as in parts 1 and 2 answers all of them.

One week 5 prompt is worth questioning: "a course must have at least one enrolled student". As a mandatory participation, it means a new course cannot be created until a student enrols, and a student cannot enrol in a course that does not exist yet. Most real systems make that end optional.

## Summary

- Fix syntax in the order SQLite reports it; watch for errors it silently accepts, such as a space in a name.
- Phone numbers as text, money as integer centavos or exact decimals, derived totals in queries.
- Typed EAV can enforce "exactly one value"; types and required attributes need code.
- A composite key with an expiry date blocks re-granting; give each grant an ID.
- Indexes on a primary key's leading column are redundant.
