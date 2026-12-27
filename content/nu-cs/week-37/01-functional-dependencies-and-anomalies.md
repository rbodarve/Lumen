---
id: w37-01-functional-dependencies-and-anomalies
title: "Functional dependencies and anomalies"
week: 37
order: 1
minutes: 35
objectives:
  - define a functional dependency and read it from business rules, not from sample rows
  - show the insertion, update and deletion anomalies in one badly designed table
  - compute the closure of a set of attributes and use it to test for a superkey
  - explain why every normal form is a statement about functional dependencies
sources:
  - {id: nu-ctinfmgl, scope: "06 - Normalization of Database Tables/CTINFMGL_Lecture06.pdf (6.1 database tables and normalization; 6.2 the need for normalization; 6.3 the process: anomalies, benefits)"}
verified: false
---
# Functional dependencies and anomalies

Lecture 06 opens with a definition: normalization reduces redundancy and removes insertion, update and deletion anomalies. It then lists the normal forms from 1NF to 6NF. Its rules use the words "functionally dependent" and "transitive dependency", but it never defines the idea that all of them are built on: the **functional dependency**. Without it, the rules for 2NF and 3NF read like a list of slogans. This lesson supplies the missing idea first.

## Functional dependencies

A **functional dependency** X → Y says: any two rows that agree on X must agree on Y. X determines Y.

Examples from a course enrolment table:

- StudentID → StudentName. One ID, one name.
- CourseID → CourseTitle, Instructor. If each course has one instructor.
- StudentID, CourseID → Grade. A grade belongs to a student in a course.

The word "if" in the second example matters. A dependency is a **business rule**. If the school starts running two sections of a course with different instructors, CourseID → Instructor stops being true, and the design must change. As with keys in week 36, sample rows can show that a dependency is false (two rows with the same X and different Y). They can never prove that it is true.

## Anomalies in one table

Put everything in one table:

```text
Enrolment(StudentID, StudentName, CourseID, CourseTitle, Instructor, Grade)
```

The key is (StudentID, CourseID). Three things go wrong:

- **Update anomaly.** A course's title is stored once for every student in it. Rename the course and you must change every one of those rows. Miss one and the database holds two titles for one course.
- **Insertion anomaly.** A new course with no students yet cannot be stored. Its row would need a StudentID, which is part of the key and cannot be null.
- **Deletion anomaly.** When the last student drops a course, deleting that row also deletes the only record of the course's title and instructor.

All three have the same cause. The table stores facts about courses (title, instructor) under a key that is about enrolments. Facts that depend on CourseID alone are stored once per enrolment. Normalization is the process of giving each fact a table whose key is exactly what the fact depends on.

## Closure: what a set of attributes determines

Given a set of dependencies, the **closure** of a set of attributes X, written X⁺, is everything X determines, directly or through a chain. The algorithm is short:

1. Start with X⁺ = X.
2. For each dependency A → B: if all of A is in X⁺, add B to X⁺.
3. Repeat step 2 until nothing changes.

With the three dependencies above:

- {StudentID}⁺ = {StudentID, StudentName}.
- {StudentID, CourseID}⁺ = all six attributes.

A set of attributes is a **superkey** when its closure is the whole table. So (StudentID, CourseID) is a superkey, and since neither part alone is one, it is a candidate key. This is how you find keys from rules instead of guessing from data.

## Normal forms in one sentence each

Every normal form forbids a kind of dependency:

| Normal form | Forbids |
|---|---|
| 1NF | cells with more than one value |
| 2NF | a non-key attribute depending on part of a candidate key |
| 3NF | a non-key attribute depending on another non-key attribute |
| BCNF | any dependency whose left side is not a superkey |

"Non-key attribute" here means an attribute that is in no candidate key. In the Enrolment table, StudentName depends on StudentID, which is part of the key. That breaks 2NF, and it is exactly the cause of the anomalies above. Lessons 02 and 03 go through the forms one by one, with the lecture's examples.

## What the lecture gets wrong in its opening

Two smaller points:

- It says normalization works "by examining new data types used in the table". Data types play no part. Normalization looks only at dependencies.
- It lists "you cannot start building the database before knowing what the user needs" as a disadvantage of normalization. That is true of any design method. It is not a cost of normalization.

The lecture's performance point is fair: it says performance degrades at the higher normal forms. The reason is joins. A more normalized design splits data over more tables, and every read that needs them together pays for a join. Some systems deliberately store derived or repeated data for speed. That is called **denormalization**, and it is a decision taken after normalizing, not instead of it.

## Summary

- X → Y: rows that agree on X agree on Y. It is a business rule.
- Anomalies come from storing a fact under a key it does not depend on.
- The closure X⁺ is everything X determines. X is a superkey if X⁺ is the whole table.
- Each normal form forbids one kind of dependency.
