---
id: w34-06-database-architecture-tiers
title: "Database architecture: one, two and three tiers"
week: 34
order: 6
minutes: 30
objectives:
  - describe one-tier, two-tier and three-tier database architectures and give an example of each
  - explain what the application tier adds for security, rules and program-data independence
  - place a real project in the right tier model from its technology list
  - name the five components of a database system and say which ones a small app still needs
sources:
  - {id: nu-ctinfmgl, scope: "01 - Data versus Information/CTINFMGL_Lecture01.pdf (database components; 1.4 database architecture: one-tier, two-tier and three-tier, goals of three-tier); Data versus Information.pdf (database architecture outline)"}
  - {id: nu-ccsfen2l, scope: "Week 14/Loop-Project-Documentation-Soft-Eng-2.pdf (tools and technologies, system workflow) as a worked example"}
verified: false
---
# Database architecture: one, two and three tiers

The last part of the first lecture asks where the database sits relative to its users. It describes three arrangements, from the simplest to the most common in production. Each tier is a separate place where code runs; the more tiers, the more the parts can change independently, and the more there is to deploy.

## Five components first

The lecture lists five components of a database system:

1. **hardware**: computers and storage;
2. **software**: the DBMS itself, the operating system, network software and the application programs;
3. **data**;
4. **procedures**: documented rules for using and running the database (backups, access requests, recovery);
5. **a database access language**, usually SQL.

Even the smallest system has all five, although some are tiny. This study app, for example, keeps your progress in SQLite. Its "procedures" are mostly decisions in code: where the file lives and when it is written.

## One tier

In a **one-tier** architecture, the user interface, the application logic and the database run on the same machine, often in the same process. The lecture's example is installing a database on your own computer to practise SQL. A desktop app with an embedded SQLite file is the same arrangement. The lecture says this is rarely used in production. That holds for shared business systems. It does not hold for single-user software. Many desktop and mobile apps ship exactly this way, because there is nothing to share and no network to depend on.

## Two tiers

In a **two-tier** architecture, the client runs the user interface and the application logic, and it talks directly to a database server. A classic example is a desktop accounting program in an office that connects to one shared SQL Server.

It is simple and fast, but every client holds database credentials and business rules. Changing a rule means updating every client. A client that is taken apart can reveal the credentials. The lecture's claim that two-tier "provides added security as it is not exposed to the end-user directly" is true only compared with one-tier on a shared machine. In a two-tier system, the database is exposed to every client program.

## Three tiers

A **three-tier** architecture puts an application server between the clients and the database:

```text
presentation tier      browser, phone app, desktop client
        | requests (HTTP, JSON)
application tier       business rules, validation, access control
        | queries (SQL or a driver)
database tier          DBMS and stored data
```

Only the application tier holds database credentials. Clients cannot run arbitrary queries; they can only call the operations the application offers. Rules live in one place. The lecture's goals for three-tier follow from this: separate user applications from the physical database, support **program–data independence** (the database can change its storage without the clients knowing), and support **multiple views** of the same data for different users.

## A worked example

The e-commerce project from lessons 01–03 lists its technologies: Next.js pages in the browser, Next.js API routes on Node.js, Mongoose, and MongoDB Atlas. Its system workflow says the front end sends requests with Axios, the API routes process them, Mongoose queries the database, and the response returns to the front end.

That is a three-tier architecture: presentation (browser), application (API routes), database (Atlas). It explains lesson 03's advice: checks on prices, stock and order ownership belong in the API routes, the only tier the shop controls. The browser tier can be edited by anyone.

## Choosing

| Question | Points toward |
|---|---|
| one user, works offline? | one tier |
| a few trusted clients on one office network? | two tiers |
| many users, untrusted clients, rules that change? | three tiers |

The choice is a trade-off. Each extra tier adds deployment work and a network hop, and each removes a class of problems.
