---
id: w36-03-er-components-and-cardinality
title: "ER components and cardinality"
week: 36
order: 3
minutes: 35
objectives:
  - name the parts of an ER diagram in Chen and crow's foot notation
  - distinguish an entity instance, an entity type and an entity set
  - read a relationship's minimum and maximum at each end, and name the relationship type from the maxima
  - find the cardinality of a relationship by asking the two questions in both directions
sources:
  - {id: nu-ctinfmgl, scope: "04 - Entity Relationship Modeling/CTINFMGL_Lecture04.pdf (4.1 the ER model: components, how to read an ERD, cardinal relationships, steps; 4.3 advantages and disadvantages)"}
  - {id: nu-ctinfmgl, scope: "04 - Entity Relationship Modeling/Entity Relationship Diagram.pdf (entities, attributes, relationships, cardinalities: the customer, order and product walk-through)"}
verified: false
---
# ER components and cardinality

An entity-relationship (ER) diagram describes what a database stores before anyone writes a table. Peter Chen introduced the model in 1976. Lecture 04 and the ERD deck teach it from two sides: the lecture lists the parts, and the deck builds one diagram step by step. Both are useful. Both also mix up a few terms that are worth keeping apart.

## The parts

| Part | Meaning | Chen notation | Crow's foot notation |
|---|---|---|---|
| Entity type | A kind of thing with data to store | Rectangle | Box with a title |
| Attribute | One fact about an entity | Oval joined to the rectangle | A line inside the box |
| Relationship | How two entity types are linked | Diamond on the line | A labelled line |
| Cardinality | How many on each end | Numbers or letters on the line | Symbols at the line ends |
| Weak entity | Identified only through its owner | Double rectangle | Varies by tool |

Lecture 04 teaches Chen's shapes (rectangles, ovals, diamonds). The ERD deck draws crow's foot ends. Both are standard. Crow's foot is more common in database tools, because attributes fit inside the boxes. The lecture mentions this switch when it talks about "collapsing your attributes under each entity".

## Instance, type and set

Lecture 04 says a single customer is an entity and "customers" is an entity type. In careful use, the single customer is an entity **instance**, and Customer is the entity **type**. In a table, the type becomes the table and each instance becomes a row.

The lecture then says an entity set is like a type with "an element of time", such as customers who came in last week. That is not the usual meaning. An **entity set** is the collection of all instances of a type stored at one moment: all the rows of the table now. "Customers who came in last week" is a subset, picked out by a query. It is not a separate thing to draw on the diagram.

## Cardinality is about entities, not attributes

Lecture 04 says the line types tell "whether the connection between an entity and attribute can have zero, one, or many points of data". Cardinality describes the line between two **entities**. It answers: for one instance at this end, how many instances can there be at the other end?

An attribute that can hold many values (for example, several phone numbers) is a **multivalued attribute**. In a relational design it becomes its own table with a one-to-many relationship. So the lecture's phone example is real, but it is a relationship between Adult and a new PhoneNumber entity, not between an entity and an attribute.

## Minimum and maximum

Each end of a line carries two numbers. The **minimum** says whether participation is optional (0) or mandatory (1). Lecture 04 calls the minimum **modality**. The **maximum** says one or many.

The ERD deck finds them with two questions, asked in both directions. For Customer and Order:

- What is the fewest orders one customer can have? Zero: a customer can register and not buy.
- What is the most? Many.
- What is the fewest customers one order can have? One.
- What is the most? One.

So the line reads "zero or many orders per customer" and "exactly one customer per order". This method is the best part of the deck, and it works for any pair of entities.

## Relationship type comes from the two maxima

The **relationship type** looks only at the maxima of both ends:

| Max at one end | Max at the other end | Type |
|---|---|---|
| 1 | 1 | one-to-one |
| 1 | many | one-to-many |
| many | many | many-to-many |

The ERD deck calls the "exactly one" end symbol a "one-to-one sign". That mixes two levels. The symbol describes one end of the line. Customer to Order has "exactly one" at the Customer end and "zero or many" at the Order end. The relationship is one-to-many, even though one of its ends shows the "one and only one" symbol.

Order to Product in the same deck has "one or many" products per order and "zero or many" orders per product. Both maxima are many, so it is many-to-many. Lesson 04 shows what that means for the tables.

## Cardinality and time

Lecture 04's phone-company example says "the customer pays one bill". In one month, yes. Over the life of the account, the customer pays a new bill every month, so the database stores many bills per customer. A cardinality must hold for everything the database keeps. If the database keeps history, ask the questions over the whole history, not one moment.

## The method in order

Lecture 04 lists five steps:

1. Identify entities.
2. Identify relationships.
3. Define attributes.
4. Choose primary keys.
5. Draw, with cardinalities.

The lecture's best tip comes after the steps: ask someone else to read your diagram aloud. If their story differs from yours, the diagram is ambiguous.

## Summary

- Instance is a row, type is a table, set is all current rows.
- Cardinality links two entities. A many-valued attribute becomes its own entity.
- Each end has a minimum (optional or mandatory) and a maximum (one or many).
- The relationship type comes from the two maxima only.
- Ask the cardinality questions over all the history the database keeps.
