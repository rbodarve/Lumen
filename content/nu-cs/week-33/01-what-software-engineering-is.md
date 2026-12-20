---
id: w33-01-what-software-engineering-is
title: "What software engineering is: good software, four activities and a code of ethics"
week: 33
order: 1
minutes: 35
objectives:
  - name the four attributes of good software and the four software process activities
  - explain why change, not first delivery, dominates the cost of long-lived software
  - place a system in one of Sommerville's application types and say what that implies for its method
  - apply the eight principles of the software engineering code of ethics to a concrete dilemma
sources:
  - {id: nu-ccsfen2l, scope: "Week 6/Ch1-Introduction.pdf (software costs and project failure, FAQ on software engineering, generic and customized products, attributes of good software, process activities, general issues, application types, fundamentals, web software engineering, professional responsibility, ACM/IEEE code of ethics, ethical dilemmas, case studies: insulin pump, Mentcare, weather station, iLearn)"}
verified: false
---
# What software engineering is: good software, four activities and a code of ethics

Syllabus week 1 reviews Software Engineering 1 with chapter 1 of Sommerville's *Software Engineering*. The deck arrives in the Week 6 folder, just before the legacy-systems material it prepares for. Most of it is definitions, but three ideas shape the rest of the course: software is mostly paid for after it ships, no single method fits every kind of system, and engineers carry responsibilities beyond the code.

## Software is more than programs

Sommerville defines software as programs *and their documentation*. Good software has four attributes:

| Attribute | Question it answers |
|---|---|
| maintainability | Can it change as the customers' needs change? |
| dependability and security | Does it work reliably, safely, and resist misuse? |
| efficiency | Does it avoid wasting memory, processor time and the user's time? |
| acceptability | Do its intended users understand it, use it, and fit it with their other systems? |

Maintainability comes first for a reason. For systems with a long life, the deck says, maintenance can cost several times what development cost, and for custom software evolution costs often exceed development costs. A team that optimises only for the first demo optimises the cheap part.

## Four activities

Every software process contains four activities, in some order and mix:

1. **specification**: customers and engineers define what to build and its constraints;
2. **development**: design and programming;
3. **validation**: checking that the software is what the customer needs;
4. **evolution**: changing it as needs and markets change.

Agile methods (week 32, lesson 05) interleave all four in each sprint. Plan-driven methods run them as phases. Both contain all four.

## No universal method

The deck lists application types: stand-alone, interactive transaction-based (such as web shops), embedded control, batch processing, entertainment, modelling and simulation, data collection, and systems of systems. The type decides the method. A game is best built through a series of prototypes. A safety-critical controller needs a complete, analysable specification first. The deck states this plainly: no method is best for all systems.

Some fundamentals still hold everywhere: a managed process, attention to dependability and performance, managed requirements, and reuse where it makes sense.

The four case studies that run through the book show the range:

- an **insulin pump** (embedded, safety-critical: a wrong dose can cause coma or death);
- **Mentcare**, a mental-health patient system (information system that must work offline in clinics and protect confidential records);
- a **wilderness weather station** (data collection in remote places);
- **iLearn**, a learning environment for schools (service-based, met in week 32).

## Ethics

Professional responsibility goes beyond the law. The deck names confidentiality, competence (do not accept work beyond your ability), intellectual property, and computer misuse. It then lists the eight principles of the ACM/IEEE Software Engineering Code of Ethics:

1. **public**: act in the public interest;
2. **client and employer**: act in their best interest, consistent with the public interest;
3. **product**: meet the highest professional standards possible;
4. **judgment**: keep integrity and independence;
5. **management**: managers promote an ethical approach;
6. **profession**: advance the profession's integrity and reputation;
7. **colleagues**: be fair to and support colleagues;
8. **self**: keep learning and promote ethical practice.

The order matters. Principle 1 comes first, and principle 2 is limited by it: serving the employer never justifies harming the public. The deck's dilemmas show where this bites: an employer who releases a safety-critical system before testing is finished, or a disagreement with management policy. The code does not decide these cases for you. It tells you which interests you must weigh and which one wins when they conflict.

For a student team, the same principles apply on a smaller scale. Confidentiality covers a client's data and the personal data of test users. Competence means not promising features the team cannot build. Intellectual property covers the assets, images and code copied into a project.
