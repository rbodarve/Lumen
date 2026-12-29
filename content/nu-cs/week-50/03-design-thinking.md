---
id: w50-03-design-thinking
title: "Design thinking: five phases from empathy to test"
week: 50
order: 3
minutes: 30
objectives:
  - state design thinking's four core principles and how it differs from traditional design
  - describe the five phases and what each one produces
  - turn observation notes into a ranked list of pain points for the Define phase
  - estimate how many test users a round needs, and explain why small rounds repeated work best
sources:
  - {id: nu-ccinthci, scope: "Week 7/5 Design Thinking.pdf (definition; core principles: empathy, collaboration, iteration, creativity; design thinking vs traditional design; the five phases: empathize, define, ideate, prototype, test, each with its description); Week 7/4 User Centered Design.pdf (low-fidelity prototypes and usability tests in the design phase)"}
verified: false
---
# Design thinking: five phases from empathy to test

Design thinking is the problem-solving method the course uses for its prototype activity and final project. The deck defines it as a human-centred approach that combines three things: people's needs, what technology makes possible, and what a business needs to succeed. It is meant for ill-defined problems, where you do not yet know what the real problem is.

## Principles, and how it differs

The deck names four core principles: **empathy, collaboration, iteration and creativity**.

| traditional design | design thinking |
|---|---|
| linear process | iterative |
| solution-focused | problem-focused |
| expert-driven | user-centred |

Problem-focused is the key change. Traditional design starts from a solution ("we will build a dashboard") and refines it. Design thinking first asks whether the problem has been understood correctly.

The deck's own definition slide calls design thinking "a solution-based approach", which seems to clash with this table. The two slides use "solution" in different senses. The definition means that design thinking aims at a workable solution. The table means that traditional design starts from a solution fixed in advance.

## The five phases

```
Empathize ──▶ Define ──▶ Ideate ──▶ Prototype ──▶ Test
    ▲            ▲          ▲            │
    └────────────┴──────────┴────────────┘
          test results send you back
```

**1. Empathize.** Do user-centred research. Observe users, talk to experts, and if possible spend time in the users' own environment. The aim is to set aside your own assumptions. Output: observation notes, interview quotes and photos of the setting.

**2. Define.** Organize what you gathered and state the core problem in human terms. A common form is a point-of-view statement: *[user] needs [need] because [insight]*. "Our app needs a chart" is a feature, not a need. "A tenant who shares one meter needs to see their own share of the bill, because they are charged for flatmates' use" is a need. Output: one problem statement.

**3. Ideate.** Generate many ideas against that statement before judging any of them. Quantity first, judgement later. Output: a long list, then a few ideas chosen to prototype.

**4. Prototype.** Build cheap, scaled-down versions of the product or of single features: paper sketches, clickable wireframes or a fake back end. Test them within the team, with other departments, or with a small group of outside users. Output: something a user can try in minutes.

**5. Test.** Put the prototypes in front of users and watch them. Results often redefine the problem and send the team back to an earlier phase. The deck says designers test "the complete product" here. That reading is too narrow: in the five-phase model, testing works on prototypes, and its point is to learn cheaply before anything is complete.

The five phases are not a one-way pipeline. A test can reopen the Define phase, and a prototype can reveal that the team needs more Empathize research. Lesson 2's UCD loop (prototype → test → repeat) is the same idea.

## From notes to a problem statement

The Define phase starts with a pile of observations. A simple, defensible way to sort them is affinity grouping:

1. Write each observation on one note and tag it with the pain point it shows.
2. Group the notes by tag.
3. Rank the tags by how many **different users** raised them, not by how many notes there are.

Counting users matters. One talkative participant can fill ten notes about one complaint. Five quiet participants who each mention a problem once carry more evidence.

Example notes from five users of an electricity-tracking idea:

| user | tag |
|---|---|
| A | bill is confusing |
| A | bill is confusing |
| A | bill is confusing |
| B | forgets to read the meter |
| C | forgets to read the meter |
| C | bill is confusing |
| D | forgets to read the meter |
| E | does not know which appliance uses most |

By notes, "bill is confusing" wins with 4. By users, "forgets to read the meter" wins with 3 users (B, C and D). "Bill is confusing" comes from only 2 users (A and C). Exercise 1 implements this ranking.

## How many test users?

The prototype phase tests with "a small group". Nielsen and Landauer (1993) modelled how many usability problems a test finds. If each user reveals a given problem with probability L, then n users find a share of 1 − (1 − L)ⁿ of the problems. Across their projects, L averaged about 0.31:

| users | share of problems found |
|---|---|
| 1 | 31% |
| 3 | 67% |
| 5 | 84% |
| 10 | 98% |
| 15 | ≈100% |

The curve flattens fast. After about five users, each new user mostly repeats problems already seen. The practical advice: run several small rounds of about five users, and fix the problems between rounds, instead of one large round. This fits the deck's iterative loop.

The formula has limits:

- L differs between products and between problems. A rare problem with L = 0.05 is still likely to be missed with five users.
- Distinct user groups, such as tenants and landlords, each need their own users.

## Summary

- Design thinking is iterative, problem-focused and user-centred.
- Empathize, Define, Ideate, Prototype, Test, with loops back from Test.
- A point-of-view statement names a user, a need and an insight. It names no feature.
- Rank pain points by the number of distinct users who raised them.
- Five users find about 84% of problems when L = 0.31. Run several small rounds rather than one big one.
