---
id: w37-02-first-to-third-normal-form
title: "1NF to 3NF, and what a lookup table is not"
week: 37
order: 2
minutes: 40
objectives:
  - state 1NF, 2NF and 3NF correctly in terms of functional dependencies
  - repair the lecture's garbled 2NF rule
  - explain why moving a value into a lookup table is not, by itself, a 3NF step
  - review the course's normalization exercises and find real and imagined dependencies
sources:
  - {id: nu-ctinfmgl, scope: "06 - Normalization of Database Tables/CTINFMGL_Lecture06.pdf (6.2 the video library example: 1NF, 2NF, 3NF; 6.3 the process and the StudentCourses, EmployeeSkills and CustomerProducts exercises)"}
  - {id: nu-ctinfmgl, scope: "Week 10/Exercise.pdf, Exercise Final.pdf and Normalization.pdf (employee skills and customer purchases in 2NF and 3NF)"}
  - {id: nu-ctinfmgl, scope: "Week 13/ERD Normalization.pdf (a game store's customers, transactions, sellers and games from unnormalized to 3NF)"}
verified: false
---
# 1NF to 3NF, and what a lookup table is not

Lecture 06 walks a video library's rental table through 1NF, 2NF and 3NF. The course then sets exercises: employees and skills, customers and products, and a game store. The steps that reach 2NF are mostly sound. The steps called "3NF" share one mistake, made in the lecture and repeated in every exercise. This lesson states the forms precisely, then finds that mistake.

## The three forms, precisely

Using the dependencies from lesson 01:

- **1NF.** Every cell holds one value, and the table has a key. The lecture's two rules (one value per cell, unique records) say the same.
- **2NF.** 1NF, and no non-key attribute depends on **part** of a candidate key. Such a dependency is a **partial dependency**.
- **3NF.** 2NF, and no non-key attribute depends on another non-key attribute. Such a dependency, key → A → B, is a **transitive dependency**.

A "non-key attribute" is one that belongs to no candidate key.

## The lecture's 2NF rule

The lecture's second rule for 2NF reads, roughly, "single column primary key that does not functionally depend on any subset of candidate key relation". The words are close to the real rule but the meaning is lost. The rule is about **non-key attributes**, and it forbids them depending on a **part** of a key.

One useful consequence hides in the garble. If every candidate key has a single column, the key has no proper part, so no partial dependency is possible. Such a table in 1NF is automatically in 2NF. 2NF only has work to do when a key is composite.

## Repairing a table: 2NF

The lecture's StudentCourses exercise splits one table into Students, Courses and Enrollment for 2NF, then adds Instructors for 3NF. Here is that standard case written out. With key (StudentID, CourseID):

- StudentID → StudentName is partial. Move it to Students(StudentID, StudentName).
- CourseID → CourseName, Instructor is partial. Move it to Courses(CourseID, CourseName, Instructor).
- What depends on the whole key stays: Enrollment(StudentID, CourseID).

Each new table's key is exactly the left side of the dependency it holds. That is the whole method.

## Repairing a table: 3NF

Suppose the instructor's office is also stored: Courses(CourseID, CourseName, Instructor, Office). If each instructor has one office, then CourseID → Instructor → Office. Office depends on the key only through Instructor. An instructor who teaches three courses has their office stored three times. Move it: Instructors(Instructor, Office). This is a real 3NF step.

## What a lookup table is not

The lecture's 3NF step for the video library creates a Salutations table (Mr., Ms., Dr.) and replaces each member's salutation with a SalutationID. It says that removes a transitive dependency. It does not. A salutation describes the member directly: MemberID → Salutation. There is no other non-key attribute in between. The table was already in 3NF.

The course exercises repeat the pattern:

- The employee-skills exercise reaches 3NF by moving Department names into a Department table and SkillCategory names into a SkillCategory table. Department depends on the employee and SkillCategory on the skill, directly. Nothing else depends on the department name.
- The game-store exercise reaches 3NF by moving each customer's street and city into an Address table, with one address row per customer. That is a one-to-one split. It removes no dependency.

A **lookup table** can be good design for other reasons. It controls the domain: the list of departments is fixed, and a typo cannot create a new one (the week 36 lesson on domains made this point). It also gives a place for future facts about the department, such as a manager. Once Department has a manager column, Employee → Department → Manager is a real transitive dependency, and the split is required.

The test is always the same question: **is there a non-key attribute that depends on this one?** If not, the split may be useful, but it is not normalization.

## Other findings in the game-store exercise

The game-store tables are a useful audit exercise beyond normal forms:

- **IDs with leading zeros.** Game 097, seller 004 and transaction 078 lose their zeros in an integer column. Either store them as text or treat them as plain numbers from the start (97, 4, 78).
- **Passwords in plain text.** The Customer table stores passwords as typed. A real system stores only a salted hash, computed by a password-hashing function such as bcrypt or Argon2.
- **SellerInfo with a GameID.** In the unnormalized and 1NF versions, each seller row holds one game, so a seller can sell only one game. The 2NF version adds a GamesSeller junction table, which fixes this. That is a relationship repair, not a normal-form step, but it is the most valuable change in the exercise.
- **Transaction.Amount equal to Game.Price.** This looks redundant. It is a snapshot of the price paid, as week 36 explained for order lines, so it should stay.
- **The Date column holds only a year.** A transaction table needs a full date and time.

## Summary

- 2NF removes partial dependencies; it matters only for composite keys.
- 3NF removes transitive dependencies: key → A → B.
- Each new table's key is the left side of the dependency it holds.
- A lookup table with no dependent attribute is domain control, not 3NF.
