---
id: w33-03-software-architecture
title: "Software architecture: quality attributes, trade-offs and layers"
week: 33
order: 3
minutes: 40
objectives:
  - name the seven non-functional quality attributes that architecture influences
  - explain three architectural trade-offs and what each costs
  - check a layered design for calls that skip or go up a layer, and explain why cross-cutting concerns resist layering
  - compute availability for components in series and with redundancy
sources:
  - {id: nu-ccsfen2l, scope: "Week 7/Software Architecture.pdf (IEEE definition, components and interfaces, quality attributes, centralized security, shared vs multiple databases, issues that influence decisions, trade-offs: maintainability/performance, security/usability, availability/time-to-market, component organization, complexity guidelines, layered architectures, cross-cutting concerns, web-application layers, iLearn principles and service integration, distribution architecture, client-server and MVC, multi-tier, service-oriented, technology choices)"}
verified: false
---
# Software architecture: quality attributes, trade-offs and layers

Syllabus week 3 covers design patterns, and the Week 7 folder adds Sommerville's chapter on software architecture. The final documentation (lesson 06) has a section for architectural design. This lesson covers what that section should decide and justify.

## What architecture decides

The IEEE definition is "the fundamental organization of a software system embodied in its components, their relationships to each other and to the environment, and the principles guiding its design and evolution." A component offers services through an interface. At the architectural level you design the interfaces and leave the implementation for later.

Architecture matters because it fixes the non-functional properties:

| Attribute | Question |
|---|---|
| responsiveness | Are results returned in reasonable time? |
| reliability | Do features behave as developers and users expect? |
| availability | Is the service there when users ask for it? |
| security | Are the system and users' data protected from attack? |
| usability | Can users find and use features quickly, without errors? |
| maintainability | Can it be changed and extended without undue cost? |
| resilience | Does it keep serving users during partial failure or attack? |

Some attributes pull against each other, so an architecture optimises the few that matter most for its product.

## Three trade-offs

**Maintainability vs performance.** Small, single-purpose components are easy to replace. But components talk to each other, and a feature that crosses many of them runs slower. The deck's database example shows the same tension: two components sharing one database are fast and consistent, but changing the database for one changes it for both. Giving each its own copy decouples them, at the cost of a third component that keeps the copies consistent.

**Security vs usability.** Layers of protection (login, a second authentication for critical features, encryption) mean an attacker must break them all. Each layer also asks something of the user, and irritated users find work-arounds such as written-down passwords. The deck's advice: not too many layers, no unnecessary security, and helper components that lighten the user's load. The deck's Death Star story makes a related point about centralised security: one well-guarded store is easy to protect and fast to use, but one breach loses everything.

**Availability vs time-to-market.** Availability is the share of time the system can serve users. It comes from redundant components plus sensors that detect failure and switches that move work to a spare. Each of those takes time to build.

The numbers behind availability are simple:

- A system that needs components A **and** B works only when both do: multiply their availabilities. Three components at 99.9% give 0.999³ ≈ 99.7%.
- A component with a spare fails only when both copies fail: 1 − (1 − a)². Two copies at 99% give 99.99%.
- 99.9% availability still allows about 8.8 hours of downtime a year; 99.99% allows about 53 minutes.

## Organising components

Complexity comes from the number of relationships between components. Two guidelines reduce it: keep related things inside one component (localise relationships), and avoid many components depending on the same component or data (reduce shared dependencies).

A **layered architecture** puts each concern in its own layer. The deck's generic web application has five, from top to bottom:

```text
browser or mobile user interface
authentication and UI management
application-specific functionality
basic shared services
database and transaction management
```

Ideally a component uses only the layer directly below it. Calls that go up a layer or skip one tie distant parts together, so a change in one place breaks another.

Layers do not handle **cross-cutting concerns**: security, performance and reliability touch every layer. Security in particular cannot be a single component, because attackers can target the vulnerabilities of each layer's technology (the browser, the database). Each layer needs its own protection.

## Distribution and technology

The distribution architecture says which servers run which components. The deck covers:

- **client-server**, often organised with model–view–controller, talking over HTTP with JSON or XML;
- **multi-tier**, with separate web, application and database servers;
- **service-oriented**, with stateless services that scale easily on the cloud.

It ends with technology choices: relational or NoSQL database, web or mobile platform, own servers or cloud, open-source components, and development tools that may embed assumptions of their own. A documentation section that states each choice together with the attribute it serves is much more useful than one that only lists the tools.

```python
def series(*avail):
    p = 1.0
    for a in avail:
        p *= a
    return p


def redundant(a, copies):
    return 1 - (1 - a) ** copies
```
