---
id: w50-02-user-centered-design
title: "User-centred design: phases, methods and measuring usability"
week: 50
order: 2
minutes: 30
objectives:
  - define user-centred design and state its four principles
  - place UCD methods in the analysis, design, implementation and deployment phases
  - explain why usability testing at the end of the life cycle is too late
  - estimate task time with the keystroke-level model and score a System Usability Scale survey
sources:
  - {id: nu-ccinthci, scope: "Week 7/4 User Centered Design.pdf (learning outcomes; definitions from Norman 1986, the Usability Professionals' Association, Rubin and ISO 13407; purpose of UCD; the user's perspective; four principles; typical UCD methodology in four phases; UCD in the SDLC, 'test early, test often'; understanding the user; UI design for better requirements; six basic steps; waterfall vs agile vs UCD); Week 7/2-3 Human vs Computer Senses.pdf (the waterfall model)"}
verified: false
---
# User-centred design: phases, methods and measuring usability

User-centred design (UCD) is the working method behind most of this course. This lesson covers the deck's definitions, the four phases and their methods, and the deck's warning about testing late. It ends with two ways to put numbers on usability, which the deck asks for but does not define: the keystroke-level model and the System Usability Scale.

## Definitions

The deck gives four definitions. They agree on one idea: the people who will use the product drive every stage of its design.

| source | key phrase |
|---|---|
| Norman & Draper, *User Centered System Design* (1986) | users' needs, wants and limitations get extensive attention at each design stage |
| Usability Professionals' Association | ground the process in information about the people who will use the product |
| Rubin, *Handbook of Usability Testing* | development proceeds with the user as the centre of focus |
| ISO 13407 (1999) | a multi-disciplinary approach that focuses on making systems usable |

Two dates need updating. The deck dates Rubin's handbook to 1984, but its first edition appeared in 1994 `[unverified]`. ISO 13407 was replaced by ISO 9241-210 in 2010, which was revised in 2019. The 2019 standard is the one to cite today.

**Purpose.** The deck's main argument is economic. UCD's biggest cost benefit comes from defining requirements more accurately. A requirement that is wrong costs little to fix on paper and a lot to fix in shipped code.

**The user's perspective** covers:

- needs and wants;
- goals, motivations and triggers;
- obstacles and limitations;
- tasks and behaviours;
- geography and language;
- environment, work, life and experience.

**Four principles:**

1. A clear understanding of user and task requirements.
2. User feedback used to refine requirements and design.
3. Users actively involved in evaluating designs.
4. UCD integrated with the other development activities.

## The four phases

```
analysis ──▶ design ──▶ implementation ──▶ deployment
   ▲                                          │
   └──────────── feedback from real use ──────┘
```

| phase | main methods in the deck |
|---|---|
| analysis | stakeholder meetings, usability goals, field studies, competitor review, user profiles, task analysis, user scenarios, performance requirements |
| design | brainstorm concepts and metaphors, screen flow and navigation model, walkthroughs, paper sketches, low-fidelity prototypes and their tests, high-fidelity design and tests, standards, design specification |
| implementation | ongoing heuristic evaluations, close work with developers, usability tests as early as possible |
| deployment | surveys, field studies of actual use, checking the usability objectives with tests |

Notice two things. First, usability testing appears in every phase from design onwards. Second, the analysis phase asks for **user performance requirements**: measurable targets such as "a new user records a meter reading in under 30 seconds". Without a target, a test cannot pass or fail.

## Test early, test often

The deck's life-cycle slide places "understanding the user" over initiation and requirements, UI design over analysis and design, and usability testing over development. An arrow at the testing stage says "too late". By then, the screens, the data model and often the database already rest on the early design guesses. Changing them means rework across all of them.

The deck's "think differently" slide shows the change in questions:

| feature-centred question | user-centred question |
|---|---|
| What functionality should the app provide? | Which user goals should the app support? |
| What if the user needs to…? | What is this user's primary goal in this scenario? |
| The system needs these data elements. | How can we make it easier for this user to log this event? |

The deck's own UI-design slide shows a loop: discuss it, design it (a quick mock-up), validate it with users, and only then write the requirement down. The prototype comes before the specification, not after it.

## Six basic steps, and three life cycles

The deck's six steps:

1. Get to know the users.
2. Analyse their tasks and goals.
3. Set usability requirements.
4. Prototype design ideas.
5. Test the concepts with users.
6. Repeat as necessary.

| | waterfall | agile (XP) | UCD |
|---|---|---|---|
| release cycle | 3–6 months or more | about 30 days | iterative |
| requirements | fixed up front | change is cheap | discovered with users |
| testing | at the end | as you go | with users, any time |

UCD is not a rival to agile. It supplies the user evidence that agile's short cycles can act on. Many teams run a UCD design track a sprint ahead of development.

## Measuring usability: two tools

### The keystroke-level model

The keystroke-level model (KLM), from Card, Moran and Newell (1980), predicts how long an expert takes to do a routine task without errors. You write the task as a string of operators and add up their times:

| operator | meaning | time (s) |
|---|---|---|
| K | press a key | 0.2 |
| P | point with the mouse | 1.1 |
| B | press or release the mouse button | 0.1 |
| H | move a hand between keyboard and mouse | 0.4 |
| M | mentally prepare | 1.35 |

Two ways to save a file:

1. **Menu:** home to the mouse, think, point to File, click, point to Save, click: H M P B B P B B = 0.4 + 1.35 + 1.1 + 0.2 + 1.1 + 0.2 = **4.35 s**.
2. **Shortcut:** think, then press Ctrl and S: M K K = 1.35 + 0.4 = **1.75 s**.

KLM gives a performance requirement before any user test. It models experts, not novices. Novices also spend time searching and recovering from errors, so they need real tests.

### The System Usability Scale

The System Usability Scale (SUS, Brooke 1996) is a ten-item survey. It fits the deck's "use surveys to get user feedback" step in the deployment phase. Users rate each item from 1 (strongly disagree) to 5 (strongly agree). The odd items are positive statements ("I thought the system was easy to use"). The even items are negative ("I found the system unnecessarily complex").

Scoring:

1. Odd items: response − 1.
2. Even items: 5 − response.
3. Add the ten values (0–40) and multiply by 2.5, which gives a score from 0 to 100.

Examples:

- All 3s (neutral) score 50.
- 4, 2, 4, 2, … (agree with the good items, disagree with the bad ones) scores 75.
- 4, 1, 5, 2, 4, 2, 5, 1, 3, 2 scores (3 + 4 + 4 + 3 + 3 + 3 + 4 + 4 + 2 + 3)·2.5 = 82.5.

A SUS score is not a percentage. Across many studies, the average is about 68, so 82.5 is well above average. Report SUS together with task success and time. Users can rate an app highly and still fail its key task.

## Summary

- UCD puts users' needs, goals and limits at the centre of every stage.
- The analysis phase must produce measurable usability requirements.
- Usability tests belong in every phase from design onwards. Testing only at the end is too late.
- Prototype and validate before writing the specification.
- KLM predicts expert task time from operator times; SUS turns ten survey answers into a 0–100 score.
