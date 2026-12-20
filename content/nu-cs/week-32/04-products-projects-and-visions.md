---
id: w32-04-products-projects-and-visions
title: "Products, projects and visions: how Software Engineering 2 frames the work"
week: 32
order: 4
minutes: 35
objectives:
  - tell project-based from product software engineering by who owns the requirements
  - name the three execution models and place a given product in one of them
  - write a product vision with Moore's template and check it against the three vision questions
  - read the course syllabus for what is graded and which outcome each part serves
sources:
  - {id: nu-ccsfen2l, scope: "Software Engineering 2 syllabus (course description, course outcomes 1-4, grading system, course contents weeks 1-13.5); Week 2/Software Products.pdf (project-based and product engineering, product lines and platforms, execution models, comparable development, product vision, Moore's template, iLearn vision, product management, prototyping)"}
verified: false
---
# Products, projects and visions: how Software Engineering 2 frames the work

Software Engineering 2 starts where Software Engineering 1 stopped: a team has a proposal and some design diagrams, and now has to build, test and deliver working software. The first slides come from Sommerville's *Engineering Software Products*. They set one question that runs through the whole course: who decides what the software should do?

## Two ways to start

**Project-based engineering** starts with requirements that belong to an external client. A contractor builds a system to meet them. The client changes the requirements when the business changes, and the contractor follows. Custom systems often live ten years or more.

**Product engineering** starts with an opportunity that a company sees. The company decides the features, the timescale and when the product changes, and then sells it to many customers. Fast delivery matters, because the first good product often takes the market.

Between the two sit **product lines** (one common core, adapted for each customer) and **platforms** (products that others build applications on).

The deck adds a point that matters for this course. Student projects, research software and internal tools are "comparable" to products: nobody outside the team writes the requirements or pays. The syllabus, however, says that teams "carry out projects for real clients". The two framings lead to different work:

- With a real client, requirements engineering (weeks 4–5 of the syllabus) means consultation, and the client accepts or rejects each delivery.
- With no client, the team must invent its users, and nothing checks the vision except the team itself.

A team should say early which case it is in. If it redesigns a real company's website without that company's involvement, it is building a product-like project with an imagined client, and its claims about that client's needs are assumptions to test, not facts.

## Where the software runs

Sommerville names three execution models:

| Model | Where the features run | Example |
|---|---|---|
| stand-alone | entirely on the customer's computer | an offline desktop app |
| hybrid | some locally, some on the developer's servers | a desktop app with cloud sync |
| software service | entirely on the developer's servers, through a browser or app | a web shop |

The choice is not only technical. A stand-alone product works offline and keeps data on the user's machine, but every update must be installed. A service updates for everyone at once, but it needs servers, accounts and a network.

## The product vision

A product vision answers three questions: what is the product, who are its customers and users, and why should they buy it? Moore's template turns the answers into one paragraph:

> FOR (target customer) WHO (need or opportunity), THE (product name) is a (product category) THAT (key benefit, compelling reason to buy). UNLIKE (primary competitive alternative), OUR PRODUCT (primary differentiation).

Each slot has one job. THAT names one benefit, not a feature list. UNLIKE names a real alternative the customer would otherwise use. OUR PRODUCT says what is different, in a way the team could later check. The deck's iLearn example follows this: its benefit is that teachers configure the learning environment themselves, and its difference from Moodle is a focus on learning rather than administration.

Visions come from domain experience, product experience, customer experience and prototyping. The deck's advice on prototypes is blunt: build one first, show it to users, and plan to throw it away and re-implement with security and reliability in mind.

## Product managers

A product manager owns the vision, leads the roadmap, writes user stories, orders the backlog, and takes part in acceptance and customer testing and in interface design. The central skill is looking outward, at customers, rather than at the code. In Scrum (lesson 05), the product manager normally becomes the product owner.

## The syllabus in one view

```text
Grade = 40% long exam and coursework + 60% course project

CO1 improve existing software with a design pattern      weeks 2, 3, 8, 13
CO2 test cases, defect reports, legal and ethical limits weeks 9, 10, 12
CO3 manage the team through fixes and changed specs      weeks 1, 4-7, 11, 13
CO4 present and demonstrate the working system           week 13.5
```

Three things stand out. The project carries most of the grade. Every outcome is about changing or delivering software, not designing from nothing, so the Software Engineering 1 code is the starting material. And testing and defect reporting have their own outcome, so a test plan is graded work, not an afterthought.
