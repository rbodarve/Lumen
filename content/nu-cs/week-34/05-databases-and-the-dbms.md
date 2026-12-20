---
id: w34-05-databases-and-the-dbms
title: "Databases and the DBMS: what the software adds over files"
week: 34
order: 5
minutes: 35
objectives:
  - explain what a DBMS adds over application programs that keep their own files
  - classify databases along separate axes (data model, location, workload) instead of one mixed list
  - describe a transaction and why atomicity matters, and see it in SQLite
  - judge the lecture's lists of DBMS advantages and disadvantages critically
sources:
  - {id: nu-ctinfmgl, scope: "01 - Data versus Information/CTINFMGL_Lecture01.pdf (1.2 introducing the database: definition, examples, types of databases, five components; 1.3 purpose of database systems: DBMS definition and examples, purpose, characteristics including ACID, advantages and disadvantages); Data versus Information.pdf (types of database: relational, NoSQL, cloud, with examples)"}
verified: false
---
# Databases and the DBMS: what the software adds over files

A database is a structured collection of data, organised so that it can be stored, retrieved and updated efficiently. A **database management system (DBMS)** is the software that does this for many programs and users at once: MySQL, PostgreSQL, Oracle, SQL Server, SQLite, MongoDB. The lecture's opening slide says databases evolved from file systems. The reason is the problems they solve.

## What goes wrong with files

Before DBMSs, each application kept its own files. The billing program had a customer file, and the delivery program had another. The problems followed directly:

- **redundancy and inconsistency**: the same customer's address in two files, updated in one and not the other;
- **program–data dependence**: change a file's layout, and every program that reads it must change;
- **no shared control**: two programs writing the same file at once can corrupt it, and there is no single place to grant or deny access;
- **no recovery**: a crash in the middle of an update leaves the file half-changed.

A DBMS addresses each one. It keeps one copy of each fact, it describes the data in a catalogue that programs query instead of hard-coding layouts, it controls concurrent access and permissions, and it recovers after failures.

## Transactions

The lecture lists "ACID features" among the characteristics of a DBMS. A **transaction** is a group of changes that must happen together. ACID names four guarantees:

- **atomicity**: all of the changes happen, or none do;
- **consistency**: the database moves from one valid state to another, so its rules (constraints) hold before and after;
- **isolation**: concurrent transactions do not see each other's half-finished work;
- **durability**: once committed, a change survives a crash.

Moving money between two accounts is the standard example: a debit without the matching credit must never be visible. Week 34 lesson 03 needed the same guarantee for stock and orders.

```python
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE acct (id TEXT PRIMARY KEY, bal INTEGER CHECK (bal >= 0))")
con.executemany("INSERT INTO acct VALUES (?, ?)", [("a", 100), ("b", 0)])
con.commit()                        # without this, the rollback below also undoes the inserts
try:
    with con:                       # one transaction: commit on success, roll back on error
        con.execute("UPDATE acct SET bal = bal + 150 WHERE id = 'b'")
        con.execute("UPDATE acct SET bal = bal - 150 WHERE id = 'a'")   # violates CHECK
except sqlite3.IntegrityError:
    pass
print(con.execute("SELECT * FROM acct ORDER BY id").fetchall())       # [('a', 100), ('b', 0)]
```

The credit to b ran first, but the failed debit rolled the whole transaction back. Without the transaction, b would have 150 pesos that came from nowhere.

## One list, several axes

The lecture lists twelve "types of databases": distributed, relational, object-oriented, centralized, open-source, cloud, data warehouse, NoSQL, graph, OLTP, personal and multimodal. The slide deck narrows this to relational, NoSQL and cloud. Both lists mix different questions:

| Axis | Values |
|---|---|
| data model | relational, document, key-value, graph, object-oriented, multi-model |
| location | centralized, distributed, cloud-hosted |
| workload | transaction processing (OLTP), analytics (data warehouse) |
| scale of use | personal, departmental, enterprise |
| licence | open-source, proprietary |

A single database has a value on every axis. PostgreSQL is relational (with object features), can be centralized or distributed, runs OLTP or analytics, and is open-source. So "open-source database" is not a type alongside "relational". The lecture's description of it ("stores information related to operations ... used in marketing, employee relations, customer service") actually describes an *operational* database, which is a workload. In the same way, "Amazon AWS" and "Google Cloud" on the cloud slide are platforms that host many kinds of database, not databases themselves.

One sentence on NoSQL has lost a word. As printed, it says big-data performance problems are "effectively handled by relational databases", which contradicts the point being made. The intended claim is that NoSQL systems handle some large, distributed workloads that relational systems handle less well.

## Advantages and disadvantages, read carefully

The lecture's lists are a fair starting point, but some items need qualifying:

- "saves all of the data in a single database file": true of SQLite, not of server DBMSs, which use many files. Redundancy is controlled by the design (a later lesson on normalisation covers this), not by the file count.
- "automatic data backups": a DBMS provides backup and recovery *tools*. Somebody still has to schedule backups and test restoring them.
- "a fast data processor and a lot of memory": true for large servers. SQLite runs on a phone, and this app uses it on an ordinary laptop.
- "failure has a greater impact ... the data might be lost permanently": that is the centralisation risk from week 33's architecture lesson, and backups plus replication are the answer.
