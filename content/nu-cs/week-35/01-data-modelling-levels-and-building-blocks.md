---
id: w35-01-data-modelling-levels-and-building-blocks
title: "Data modelling: three levels, six building blocks, and rules that become constraints"
week: 35
order: 1
minutes: 35
objectives:
  - describe the conceptual, logical and physical levels of a data model and who each is for
  - name the building blocks of a data model and read a relationship's cardinality correctly
  - turn written business rules into database constraints
  - spot derived and inconsistent attributes, such as storing both age and date of birth
sources:
  - {id: nu-ctinfmgl, scope: "02 - Database Models/CTINFMGL_Lecture02.pdf (2.1 data modelling and key concepts; types of data models: conceptual, representational, physical; advantages and disadvantages; hotel chain example; eight steps to model data including keys; building blocks; business rules; degrees of abstraction); Data Models.pdf (entities, attributes and relationships in an online store; stages of data modelling; relational model table with Age and Date of Birth)"}
verified: false
---
# Data modelling: three levels, six building blocks, and rules that become constraints

Lecture 02 and its slide deck move from "what is a database" to "how do you design one". Data modelling is the process of turning a business's requirements into a database design. This lesson covers the three levels of a model, its building blocks, and how business rules become constraints. It also corrects a few places where the lecture says something different from what it means.

## Three levels

A model is drawn at three levels of detail, each for a different reader:

| Level | Shows | Reader | Independent of |
|---|---|---|---|
| conceptual | main entities and relationships | business stakeholders | DBMS, storage, even tables |
| logical | all entities, attributes, keys, relationships, constraints | analysts and designers | the specific DBMS product |
| physical | tables, exact data types, indexes, storage | DBAs and developers | nothing: written for one DBMS |

The slide deck adds requirements gathering before the conceptual design and implementation after the physical one. That gives five stages in total.

Two naming problems in the lecture make this harder to follow than it is. The heading over the three levels says "Types of Relational Models". The levels are levels of *any* data model, and the conceptual level is not relational at all. The lecture also calls the middle level "representational" in one place and "logical" in its conclusion. Both names are used in textbooks, but they mean the same level. This lesson uses "logical". The deck has a copy-paste slip too: its "Logical Design" slide repeats the text of the conceptual one. The logical example that follows (foreign keys from Appointment to Patient and Doctor) is the real logical content.

## Building blocks

A data model is built from:

- **entities**: things the business keeps data about (Customer, Product, Order);
- **attributes**: their properties (name, price, order date);
- **relationships**: how entities connect, with a **cardinality**: one-to-one, one-to-many or many-to-many;
- **keys**: attributes that identify a *row* (record), not a field;
- **attribute and data types**: text, number, date, Boolean;
- **constraints**: primary key, foreign key, unique, check and default.

Cardinality is where the lecture slips most often. It says a Student has a one-to-many relationship with Course, "indicating that a student can enroll in multiple courses". But a course also has many students, so the relationship is **many-to-many**. Its own later example says so: "a student can enroll in multiple courses, and a course can have multiple enrolled students". Always ask the question in both directions: how many courses per student, *and* how many students per course?

The key-assignment step has a similar slip. To link customers with addresses, it puts the address table's primary key into the customer table as a foreign key. A few lines earlier, the same lecture says a customer has "potentially multiple addresses". A single foreign key column in Customer can point to only one address. For one customer with many addresses, the foreign key goes the other way: `Address.customer_id` refers to `Customer.id`. The general rule is that, in a one-to-many relationship, the foreign key goes on the "many" side.

## Derived and inconsistent attributes

The deck's example User table stores both **Age** and **Date of Birth**. Age is a **derived attribute**: it can be computed from the date of birth and today's date, and it changes every year without anyone editing the row. Storing it invites inconsistency, and the example shows exactly that. Three users born on 1 January, 1 February and 1 March 2000 are listed as 22, 23 and 24 years old. People born a month apart cannot be two years apart in age. Store the date of birth and compute age when it is needed.

The deck also gives the date format as mm-dd-yyyy. That is ambiguous next to dd-mm-yyyy (is 01-02-2000 January or February?). Store dates in a DATE type, or as ISO 8601 text (2000-02-01), and format them only for display.

## Business rules become constraints

A **business rule** is a short, precise statement of a policy or fact about the business, for example "every order belongs to exactly one customer" or "a product's price is never negative". The lecture's steps are to find rules with stakeholders, write them down, attach each to entities and attributes, and enforce as many as possible with constraints:

| Rule | Constraint |
|---|---|
| every order belongs to one existing customer | `customer_id NOT NULL REFERENCES customer(id)` |
| no two customers share an email | `email UNIQUE` |
| price is never negative | `CHECK (price >= 0)` |
| new orders start as "To Approve" | `DEFAULT 'To Approve'` |

Rules that a constraint cannot express, such as "a customer may cancel only before shipping", go in the application layer (week 34, lesson 03). They still belong in the written list.

## Advantages and disadvantages, read carefully

The lecture's conclusion calls this its biggest drawback: "even smaller change made in structure require modification in the entire application". That contradicts its own list of benefits, which says a good model "facilitates change management". Data independence, a goal from lecture 01, exists precisely so that structural changes do *not* ripple through every program. The fair version is that a model takes time to build and needs stakeholders' time, which is the lecture's other point. It also says that for very small data needs it may be more than is required.
