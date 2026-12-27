---
id: w37-03-bcnf-and-higher-normal-forms
title: "BCNF and the higher normal forms"
week: 37
order: 3
minutes: 35
objectives:
  - test a table for BCNF with attribute closures
  - give a table that is in 3NF but not in BCNF, and decompose it
  - correct the lecture's BCNF and 4NF examples
  - describe 4NF, 5NF and 6NF in one sentence each, and test a decomposition for loss
sources:
  - {id: nu-ctinfmgl, scope: "06 - Normalization of Database Tables/CTINFMGL_Lecture06.pdf (6.2 BCNF, 4NF, 5NF, 6NF; 6.5 higher-level normal forms: BCNF and 4NF definitions and examples)"}
verified: false
---
# BCNF and the higher normal forms

Lecture 06 treats the forms beyond 3NF twice: once briefly in 6.2, and again with definitions and examples in 6.5. The definitions in 6.5 are correct. Its BCNF example reaches the wrong verdict, its 4NF example is trivial and illustrates nothing, and one of its key points says the opposite of the truth. This lesson uses the closure tool from lesson 01 to check every claim.

## BCNF

A table is in **Boyce-Codd normal form** when, for every non-trivial dependency X → Y, X is a superkey. ("Non-trivial" means Y is not already part of X.) That is the lecture's definition, and it is right.

BCNF is simpler than 3NF: it has no exception for key attributes. Every determinant must be a superkey, full stop.

## A table in 3NF but not in BCNF

The classic case has three columns:

```text
Teaching(Student, Course, Instructor)
Instructor → Course            (each instructor teaches one course)
Student, Course → Instructor   (a student has one instructor per course)
```

The candidate keys are (Student, Course) and (Student, Instructor). Every attribute is in some key, so there are no non-key attributes and 3NF holds trivially. But Instructor → Course has a determinant that is not a superkey: {Instructor}⁺ = {Instructor, Course}. So BCNF fails. The anomaly is real: if an instructor switches course, every row of theirs must change.

The BCNF decomposition is Teaches(Instructor, Course) and Takes(Student, Instructor). It loses nothing, but it can no longer enforce "one instructor per student per course" with a key. This is the known cost of BCNF: a decomposition to BCNF may lose a dependency. 3NF never has to.

## The lecture's BCNF example

The lecture takes {StudentID, CourseID, Instructor} with {StudentID, CourseID} → Instructor and {CourseID} → Instructor. It concludes the table is in BCNF because {StudentID, CourseID} is a superkey.

The second dependency decides the case. {CourseID}⁺ = {CourseID, Instructor}, which is not the whole table. CourseID is not a superkey, so BCNF fails. In fact the table fails 2NF: Instructor is a non-key attribute that depends on part of the key. The lecture checked only the dependency that passes.

## Two more key points to correct

- The lecture says BCNF "addresses certain anomalies involving non-prime attributes". It is the other way round. 3NF already handles non-prime attributes. BCNF adds the case 3NF lets through: a dependency whose right side is a **prime** attribute, as with Course above.
- The lecture says a table with one candidate key is automatically in BCNF. That needs a condition: a table **in 3NF** with one candidate key is in BCNF. The lecture's own example has one candidate key and is not even in 2NF.

## 4NF

A **multivalued dependency** X ↠ Y says: for one X, the set of Y values is independent of everything else in the row. The textbook case:

```text
EmployeeSkillLanguage(Employee, Skill, Language)
```

If an employee's skills have nothing to do with their languages, every skill must be paired with every language. An employee with 3 skills and 2 languages needs 6 rows, and adding one language means adding 3 rows. The table is in BCNF (its only key is all three columns), yet full of redundancy. **4NF** forbids non-trivial multivalued dependencies whose left side is not a superkey. The fix: EmployeeSkill(Employee, Skill) and EmployeeLanguage(Employee, Language).

The lecture's 4NF example is {EmployeeID, ProjectID} ↠ {Task, HoursWorked} in a table of exactly those four columns. A multivalued dependency whose two sides together cover the whole table is **trivial**: it always holds and says nothing. The example shows no independent facts at all, so it cannot illustrate 4NF. (The source also prints a raw LaTeX command, `\twoheadrightarrow`, in place of the arrow.)

## 5NF and 6NF

The lecture's 5NF rule says a table is in 5NF if it "cannot be decomposed into any number of smaller tables without loss of data". Taken literally, that is nearly backwards. Most 5NF tables can be split without loss; a table with a key and two other columns can always be split along its key. The real rule: a table is in **5NF** when every lossless split into smaller tables is one that its candidate keys already imply. 5NF cases are rare; they need a three-way business rule such as "if an agent sells a product type, and represents a company that makes it, then the agent sells that company's product".

The lecture calls 6NF "not standardized yet". 6NF has had a definition since Date, Darwen and Lorentzos published one in their work on temporal data in the early 2000s. A table in **6NF** has a key and at most one other column. It is used in temporal databases and in data-warehouse styles such as anchor modelling, where every attribute changes on its own timeline.

## Testing a split for loss

A decomposition is **lossless** when joining the parts gives back exactly the original rows: no row missing, no extra row. For a split into two parts R1 and R2, there is a quick test: the shared columns must be a superkey of R1 or of R2. In Teaching, the shared column is Instructor, and Instructor → Course makes it a key of Teaches(Instructor, Course). So the split is lossless.

## Summary

- BCNF: every determinant of a non-trivial dependency is a superkey.
- 3NF but not BCNF happens when a non-superkey determines a prime attribute.
- The lecture's BCNF example fails even 2NF; its 4NF example is trivial.
- 4NF removes independent multivalued facts. 5NF concerns rare three-way rules. 6NF: a key plus at most one column.
- A two-part split is lossless when the shared columns are a key of one part.
