---
id: w36-06-eer-clustering-subtypes-and-eav
title: "EER: clustering, subtypes and EAV"
week: 36
order: 6
minutes: 35
objectives:
  - separate the three ideas Lecture 05 files under entity clustering
  - model a supertype with subtypes and name the disjoint, overlapping, total and partial constraints
  - weigh the entity-attribute-value (EAV) design against subtype tables and a JSON column
  - show in SQLite which rules an EAV table can no longer enforce
sources:
  - {id: nu-ctinfmgl, scope: "05 - Advanced Data Modeling/CTINFMGL_Lecture05.pdf (5.1 the extended ER model and advanced data modeling; 5.2 entity clustering: key points, objectives, techniques, challenges, applications; 5.4 design cases: e-commerce and CMS with EAV)"}
verified: false
---
# EER: clustering, subtypes and EAV

Lecture 05 is about the extended ER (EER) model and "flexible" design. Its longest section, on entity clustering, joins three different ideas under one name. Its design cases recommend one technique, entity-attribute-value, for both examples. This lesson separates the ideas and puts the technique next to its alternatives.

## Three ideas called "clustering"

**1. Entity clustering in EER.** In the EER model, an entity cluster is a drawing device. A large diagram replaces a group of related entities and relationships with one virtual box, so that readers can see the big picture. The cluster is not a table. It disappears when the design becomes tables. The lecture's first key points (abstraction, hierarchy, a cluster that takes part in relationships) describe this idea.

**2. Supertypes and subtypes.** The lecture also calls a cluster a "superclass" and says common attributes can be moved up to the cluster level. That is a different EER feature: specialisation, covered in the next section. A supertype is real data, not a drawing device.

**3. Entity resolution.** The lecture's objectives (duplicate detection, data integration, entity matching), techniques (Levenshtein distance, blocking, probabilistic and fuzzy matching) and applications (merging patient records) belong to a third field. It is usually called **entity resolution** or **record linkage**: deciding which records in messy data refer to the same real person or thing. It is a data-cleaning task done on rows, not a modelling construct drawn on a diagram.

All three are useful. They answer different questions: how do I simplify a diagram, how do I model kinds of a thing, and which of these rows are the same customer. When a source mixes them, a quiz about "entity clustering" has no single right answer.

## Supertypes and subtypes

A shop sells shoes, shirts and phones. All products have an ID, a name and a price. Shoes also have a size; phones have storage and a warranty. A **supertype** Product holds the shared attributes. Each **subtype** holds its own:

```text
Product(ProductID PK, Name, Price, Kind)
Shoe(ProductID PK FK, Size)
Phone(ProductID PK FK, StorageGB, WarrantyMonths)
```

The subtype's primary key is also a foreign key to the supertype: one product row, at most one row in each subtype. Kind is the **subtype discriminator**: it says which subtype table to look in.

Two constraints describe the hierarchy:

- **Disjoint or overlapping.** Can one product be in two subtypes? A shoe is never a phone, so disjoint. In a university, a person can be both a student and an employee, so overlapping.
- **Total or partial.** Must every product belong to some subtype? If the shop also sells gift cards with no subtype table, it is partial.

## EAV: the lecture's flexible design

For both design cases, the lecture recommends **entity-attribute-value**. Instead of a column per attribute, there is one row per fact:

```text
ProductAttribute(ProductID FK, Attribute, Value)
(1, 'size', '42')
(1, 'colour', 'red')
(2, 'storage_gb', '256')
```

New product kinds need no schema change, as the lecture says. The lecture also says to "carefully consider the trade-offs" but does not list them. They are large:

- **No types.** Value is text for every attribute. A size of `'abc'` goes in.
- **No spelling control.** `'sise'` and `'size'` are two different attributes. Nothing warns you.
- **No per-attribute rules.** You cannot say "every shoe must have a size" with NOT NULL, or "size between 30 and 50" with CHECK.
- **No foreign keys on values.** A brand stored as a value cannot reference a Brand table.
- **Awkward queries.** Showing products as normal rows needs one conditional aggregate per attribute (a pivot).

EAV moves the schema out of the database and into the application, where each program must enforce it again.

## The alternatives

| Design | New kind of product | Type checks and rules | Typical use |
|---|---|---|---|
| Subtype tables | new table | full | a few stable kinds |
| JSON column | none | only what you add | many kinds, few queries on attributes |
| EAV | none | none | very many sparse attributes, e.g. clinical data |

SQLite has JSON functions built in. A column `attrs TEXT CHECK (json_valid(attrs))` stores each product's extra attributes as one JSON object and rejects text that is not valid JSON. `json_extract(attrs, '$.size')` reads one attribute. Typing and spelling are still unchecked, but the facts for one product stay in one row.

The usual advice: model what you know with real columns or subtype tables. Use JSON or EAV only for the part that really varies.

## Summary

- EER entity clusters are a diagram device; supertypes are data; entity resolution is data cleaning.
- A subtype shares its primary key with the supertype, and a discriminator names the subtype.
- Disjoint or overlapping; total or partial.
- EAV avoids schema changes but gives up types, rules, foreign keys and simple queries.
- Prefer real columns for what is known; keep EAV or JSON for what truly varies.
