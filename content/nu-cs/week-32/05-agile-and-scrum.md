---
id: w32-05-agile-and-scrum
title: "Agile and Scrum: increments, backlogs, story points and velocity"
week: 32
order: 5
minutes: 40
objectives:
  - state the four value pairs of the agile manifesto and what "we value the left more" does not mean
  - describe the incremental cycle from choosing features to delivering an increment
  - explain product backlog items, their three states, and estimation in story points
  - plan a sprint from a prioritized backlog and a velocity, and say what happens to unfinished items
sources:
  - {id: nu-ccsfen2l, scope: "Week 2/Agile Software Engineering.pdf (agile manifesto, incremental development, agile principles, extreme programming practices, Scrum terms and roles, product backlog and PBI states, estimation and story points, timeboxed sprints, sprint planning, daily scrums, self-organizing teams)"}
verified: false
---
# Agile and Scrum: increments, backlogs, story points and velocity

The second Week 2 deck is Sommerville's chapter on agile software engineering. Syllabus weeks 6–7 return to it in a workshop where teams write agile project plans, so this lesson covers the parts a team will use: the backlog, estimates and sprints.

## The manifesto

The agile manifesto values:

- individuals and interactions over processes and tools;
- working software over comprehensive documentation;
- customer collaboration over contract negotiation;
- responding to change over following a plan.

The last line of the manifesto matters: the items on the right still have value. "Working software over documentation" does not mean no documentation. A course that grades a proposal, test case documents and defect reports (lesson 04) asks for documents; agile asks that they serve the software rather than replace it.

## Increments

All agile methods build in increments. The team orders the features by importance, details only the feature it is about to build, implements and tests it, integrates it with the rest, and delivers it for feedback. Then it picks the next feature.

```text
choose features -> refine them -> implement + test -> integrate + test -> deliver increment
       ^                                                                        |
       +---------------------------- feedback ----------------------------------+
```

The agile principles in the deck follow from this: involve the customer, expect change, keep things simple, and trust the team to organise its own work.

## Extreme programming

Kent Beck named extreme programming (XP) in 1998 for pushing good practice to extremes. Of its twelve practices, five are now common everywhere:

| Practice | What it means |
|---|---|
| incremental planning and user stories | no grand plan; each increment's stories are chosen with a customer representative |
| small releases | the smallest useful set first, then frequent additions |
| test-driven development | write the test before the code; run all tests after every change |
| continuous integration | integrate each finished task at once; all tests must pass first |
| refactoring | improve structure as soon as an improvement is seen |

Syllabus week 9 (testing and continuous integration) builds on the third and fourth rows.

## Scrum

Scrum is a framework for organising agile work. It prescribes roles and events, not technical practices.

- The **product owner** identifies features, orders the backlog and keeps the team on the product. In product work, the product manager takes this role.
- The **ScrumMaster** is a coach for the method, not a conventional manager.
- The **development team** is small (five to eight people) and self-organising.

The **product backlog** is the ordered list of everything not yet done: features, user requests, development activities and engineering improvements such as "encrypt all personal data". Each product backlog item (PBI) is in one of three states:

1. **ready for consideration**: a tentative idea;
2. **ready for refinement**: agreed as important, but not yet clear enough to build;
3. **ready for implementation**: detailed enough to estimate and build, with dependencies known.

## Estimates and velocity

A PBI's effort can be estimated in person-hours or person-days. That is effort, not calendar time: two people may finish an eight-person-hour item in one afternoon. More often, teams use **story points**: they agree on the points for one baseline task and estimate every other item relative to it (larger, smaller, more complex).

**Velocity** is, in the deck's words, an estimate of how much work a team can do in one sprint. The deck does not say how to get it; common practice is to measure it: after a few sprints, the average of the points the team actually completed is its velocity. Points are only comparable within one team, so comparing two teams' velocities says nothing.

## Sprints

A sprint is a timebox of one to four weeks (some slides of the deck say two to four). It has three activities:

- **planning** (at most a day): agree a sprint goal, pick PBIs from the top of the backlog until their estimates fill the velocity, and break them into a sprint backlog of tasks;
- **execution**: the work itself, with a short daily scrum where each member reports progress and problems;
- **review**: the team reviews the increment and, separately, its own process.

The timebox is fixed. If the team cannot finish everything, the sprint is not extended; unfinished items go back to the product backlog. In common practice (the deck does not say this) they also earn no points toward that sprint's velocity, which keeps the next plan honest.

```python
def plan_sprint(backlog, velocity):
    chosen, left = [], velocity
    for item, points in backlog:          # backlog is in priority order
        if points <= left:
            chosen.append(item)
            left -= points
    return chosen
```

This plan skips an item that does not fit and keeps going down the list. A team may instead stop at the first item that does not fit, to keep strict priority order. Either rule is fine if the team states it.
