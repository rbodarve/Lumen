---
id: w50-05-prototype-activity-and-project-review
title: "A low-fidelity prototype, and reviewing the Tipid Kuryente project"
week: 50
order: 5
minutes: 35
objectives:
  - explain what a low-fidelity prototype is for and how to test one
  - compute an appliance-based monthly electricity estimate and check a screen's numbers for consistency
  - apply the heuristics from lesson 4 to the project's screens
  - check a project document's objectives, citations and claims for consistency
sources:
  - {id: nu-ccinthci, scope: "Week 9/Activity_HCIPrototype_Instructions.pdf (scenario, objective, materials, the ConnectSphere concept and its five key features, five instructions); Week 13/Documentation_TipidKuryente_Draft.pdf (overview, key features, target audience, tech stack table); Week 14/Documentation_TipidKuryente_Final.pdf (1.1 overview, 1.2 objectives, 1.3 target users, 1.4 key features, 1.5 future enhancements, 2 review of related literature, 3 references, 4 platform design); Week 14/Presentation_TipidKuryente_Final.pdf (overview, objectives, home, location, appliance and results screens)"}
verified: false
---
# A low-fidelity prototype, and reviewing the Tipid Kuryente project

This lesson covers the two hands-on parts of the HCI course. The first is a classroom activity that builds a low-fidelity prototype from popsicle sticks. The second is the team project: a mobile app that estimates a household's electricity bill. The lesson reviews the project the way lesson 4 taught, using heuristics and a consistency check. It names no team member; the point is to practise reviewing.

## The prototype activity

The scenario: a client wants a social platform built around meaningful conversation. The concept, "ConnectSphere", has five features:

- topic-based discussion rooms;
- automated moderation of inappropriate content;
- swipe-and-scroll navigation to trending conversations;
- live polls and Q&A;
- verified tags for experts.

Students build the interface from popsicle sticks, markers, tape and paper. Each stick is a button, tab or slider, labelled with its function ("Home", "Settings", "Submit"). Then peers "use" it by touching and sliding the sticks, and the designers refine it.

Why sticks and paper? A **low-fidelity prototype** is cheap enough to throw away, which changes what people say about it:

- Testers comment on the structure ("I can't find the polls"), not on colours and fonts.
- Designers are not attached to it, so they accept big changes.
- A whole layout can be rebuilt in minutes between two test sessions. Lesson 3 recommended many small test rounds, and this is what makes them affordable.

Two tips for the test step:

1. **Give tasks, not tours.** "Join the wellness room and answer today's poll" reveals more than "what do you think?".
2. **Watch, don't explain.** When a tester hesitates, note where and why. Explaining the screen hides the very problem you are looking for.

## The project: an electricity-bill estimator

The final documentation describes a mobile app for Filipino households, students and renters. It has these features:

- appliance input, with a built-in list of default wattages that users can edit;
- a choice of local electricity provider and rate;
- daily saving tips on the home screen;
- offline-first local storage, with optional cloud sync.

The document links the app to the UN's Sustainable Development Goals. Its screens are Home, Location (region, city, provider), Appliances and Results.

### The core calculation

The draft states the formula: cost = energy × provider rate. Energy comes from the appliance list:

> monthly kWh = Σ (watts × hours per day × days) / 1000

Example, for 30 days at an assumed all-in rate of ₱12 per kWh:

| appliance | watts | hours/day | kWh/month |
|---|---|---|---|
| air conditioner (1 hp) | 900 | 8 | 216.0 |
| refrigerator | 150 | 24 | 108.0 |
| electric fan | 60 | 10 | 18.0 |
| laptop | 65 | 6 | 11.7 |
| 4 LED bulbs | 36 | 6 | 6.48 |
| **total** | | | **360.18** |

Cost: 360.18 × 12 = **₱4,322.16**. The air conditioner alone is 60% of the bill. This is the insight the app exists to show.

Two modelling cautions belong in the app's help text:

- **Refrigerators cycle.** The compressor runs only part of the time, so 150 W × 24 h overstates the fridge. A duty-cycle factor or a measured kWh figure from the label is closer.
- **Real bills have several parts.** A real bill adds generation, transmission, distribution and other charges and taxes, and some of these vary with usage. A single "effective rate" is an approximation. The app should say so and show which rate it used.

### Checking the Results screen

The presentation's Results screen shows three numbers: an estimated daily consumption of 6 kWh, a total of 214 kWh, and a projected cost of ₱3,364.86.

- 214 / 6 ≈ 35.7 days. That is not a month. 214 kWh over 30 days is 7.13 kWh per day, and over 31 days it is 6.90.
- ₱3,364.86 / 214 = ₱15.72 per kWh. The screen never shows this rate.

The daily figure was probably rounded down from about 7. A user who multiplies 6 by 30 gets 180 kWh and loses trust in the total. Under lesson 4's heuristics, this breaks **visibility of system status** and **match with the real world**. The fix is to show the period ("31 days"), the rate used, and one decimal for daily use.

### More heuristic findings from the screens

- **Consistency and standards.** The provider appears as "Fleco" on one Location screen and "Fieco" on the next.
- **Match with the real world.** The appliance tiles show model codes (for example "CW-U1221VPH") as their main label. Users think "bedroom aircon", so the type should come first and the model code second.
- **Recognition rather than recall.** The built-in wattage list is a strength: users pick an appliance and do not have to know its wattage.
- **Visibility of system status.** The home screen shows provider news, such as maintenance brownouts and a price increase. That is useful status, but it competes with the app's main task for space (heuristic 8).

## Reviewing the documentation

The draft-to-final change is instructive. The draft's tech-stack table still holds placeholder text in every row except deployment. The project name changes between versions. A final document should be checked line by line for the same kinds of problems a reviewer would raise:

| issue | where | fix |
|---|---|---|
| objectives cite SDG 7 (affordable, clean energy); the literature review cites SDG 12 (responsible consumption) | 1.2 vs 2.4 | pick one primary SDG and mention the other as secondary |
| a study cited in the text as one author group, from 2017, but its reference number points to a different paper, from 2018 | 2.4 vs reference [6] | match every citation to its reference entry |
| a feedback meta-review is cited by author name, but its reference number [5] is never used in the text | 2.1 vs [5] | use the numbered style consistently |
| two named competitor apps have no references | 2.2 | cite them or remove the claim |
| section 1.2 is titled "Learning Objectives" but lists product objectives | 1.2 | separate course goals from product goals |
| no usability test is reported | whole document | add a short test: tasks, users, problems found, changes made |

The last row matters most for an HCI course. The project shows screens but no evidence that users tried them. Even five users doing three tasks, scored with lesson 2's SUS survey, would turn the design claims into findings.

## Summary

- Low-fidelity prototypes keep feedback on structure and make many test rounds cheap. Give testers tasks, and watch instead of explaining.
- Monthly kWh = Σ watts × hours × days / 1000; cost = kWh × effective rate. Say which rate and how many days.
- Every number on a results screen should be reproducible from the others on the same screen.
- Review documents for internal consistency: objectives vs literature, citations vs references, and claims vs evidence.
