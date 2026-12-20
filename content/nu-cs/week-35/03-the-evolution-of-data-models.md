---
id: w35-03-the-evolution-of-data-models
title: "The evolution of data models: trees, networks, tables and beyond"
week: 35
order: 3
minutes: 35
objectives:
  - describe the hierarchical, network, relational, object-oriented, object-relational, NoSQL and graph models
  - explain why a many-to-many relationship is awkward in a hierarchy and natural in tables
  - tell a design notation (ER) and an analytics layout (dimensional) from a DBMS data model
  - read claims about data-model history and the cloud critically
sources:
  - {id: nu-ctinfmgl, scope: "02 - Database Models/CTINFMGL_Lecture02.pdf (3 primary types: relational, dimensional, E-R; 2.5 evolution of data models: hierarchical, network, relational, ER, object-oriented, object-relational, NoSQL, graph; what is next for data modelling); Data Models.pdf (types of data models)"}
verified: false
---
# The evolution of data models: trees, networks, tables and beyond

Each data model in the lecture's history answered a limit of the one before. Knowing why each appeared makes it easier to choose one today. It also explains why the relational model, from 1970, is still the default.

## Trees and networks

The **hierarchical model** (late 1960s, IBM's IMS) stores records as a tree: each child has exactly one parent. It is fast for the questions the tree was built for, such as "all orders of this customer". But a many-to-many relationship does not fit a tree. If a product appears in many orders, each order's subtree holds its own copy of the product. Changing the product's price means finding every copy.

The **network model** (late 1960s and 1970s, the CODASYL DBTG standard) lets a record have several parents, linked by pointers, so many-to-many relationships can be stored without copies. The cost is navigation: programs follow pointers record by record, so every query is written against the physical links. Change the links, and the programs break.

## Tables

E. F. Codd's **relational model** (1970) replaced pointers with values. Data live in relations (tables); rows are linked by matching key values, not by stored addresses. Queries say *what* is wanted, not *how* to walk the data, and the DBMS decides the access path. That is the program–data independence that lecture 01 named as a goal. The declarative language most systems use, SQL, came a few years later from IBM's System R project, not from Codd's paper. The lecture's summary runs the two together.

## ER and dimensional: not the same kind of thing

The lecture calls relational, dimensional and E-R "the three primary data model types". Two of these are different kinds of thing from the first:

- **Entity–relationship (ER)** modelling, introduced by Peter Chen in 1976, is a *design notation* for the conceptual level. No DBMS stores data "in ER". An ER diagram is translated into tables, documents or graphs. One slide even expands E-R as "Entity-Rich", which is a slip for Entity-Relationship.
- **Dimensional** modelling is a way of laying out *relational* tables for analytics: a central **fact** table of measurements (quantity, revenue) joined to **dimension** tables (product, date, store). The lecture puts the explanation of measures and dimensions under its relational heading. It also says dimensional models lack relationship links. In fact a star schema's fact table has a foreign key to every dimension.

## Objects, documents and graphs

- **Object-oriented** databases (late 1980s and 1990s) store objects with attributes and methods, matching object-oriented programs. The lecture says this model "extends the relational model"; it does not. OODBMSs were an alternative to relational systems.
- **Object-relational** systems (1990s on) are the extension: relational DBMSs with user-defined types, inheritance and complex values. PostgreSQL is the usual example.
- **NoSQL** (2000s on) is a family: document, key-value, wide-column and graph stores. They trade some of the relational model's guarantees and fixed schemas for flexibility and for horizontal scaling across many machines.
- **Graph** databases store nodes and edges directly. They suit questions about paths and connections, such as "friends of friends who bought this".

## Two claims to qualify

The lecture's outlook section says the cloud "is the only computing infrastructure big enough, scalable enough, and agile enough". That is an opinion, and an absolute one. Many large systems run on their own hardware for cost, legal or latency reasons, and many small ones need no cloud at all. It also says that modern ERP systems use in-memory, column-oriented storage. That is true of some major products. It is a storage design, not a new data model: the data are still relational tables.

## One fact, three shapes

```python
# hierarchical: each order holds a copy of the product
tree = {"c1": {"o1": [{"sku": "M1", "price": 900}], "o2": [{"sku": "M1", "price": 900}]}}

# relational: the product is stored once and referred to by key
product = {"M1": 900}
order_line = [("o1", "M1"), ("o2", "M1")]

# updating the price: one place, or every copy
product["M1"] = 850
for orders in tree.values():
    for lines in orders.values():
        for line in lines:
            if line["sku"] == "M1":
                line["price"] = 850
```

The relational update touches one value. The tree update must visit every order and finds every copy only if no code path was missed.
