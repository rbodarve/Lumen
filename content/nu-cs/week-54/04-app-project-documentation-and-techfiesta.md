---
id: w54-04-app-project-documentation-and-techfiesta
title: "The Android final project: documentation, rubrics and the TechFiesta brief"
week: 54
order: 4
minutes: 35
objectives:
  - list the eleven documentation sections and match each to a rubric criterion
  - read a 5-1 rubric and a 100-point rubric and decide where effort pays most
  - explain the brief's technical rules (three activities, explicit intents, layout_weight, randomisation, no backend)
  - design a short, repeatable interaction with multiple outcomes
sources:
  - {id: nu-ctapdevl, scope: "Week 11/Reference_CTAPDEVL_ProjectDocumentationFormat.pdf (document components 1-11; general formatting: A4, fonts, spacing, margins, alignment, page numbers, file name, writing style); Week 12/Reference_CTAPDEVL_ProjectDocumentationFormat.pdf (the same format; only text-encoding differences); Week 11/Rubric_CTAPDEVL_ApplicationDevelopmentProject.pdf (nine criteria on a 5-1 scale); Week 13/Reference_CTAPDEVL_TechFiesta3.0_FinalProject.pdf (RESET: TechFiesta 3.0: overview, objectives, theme, teams, app specifications, technical requirements, experience and logic requirements, exhibit, submission, awards, QuickReset sample, 100-point rubric)"}
verified: false
---
# The Android final project: documentation, rubrics and the TechFiesta brief

## Three documents, one project

The final project comes with three documents:

1. a **documentation format**: what the written report contains and how it looks (the week 11 and week 12 copies are the same);
2. a **project rubric** with nine criteria, each scored 5 (excellent) to 1 (poor);
3. the **TechFiesta 3.0 brief**: the exhibit theme, the technical rules and a 100-point rubric.

Read them together. The brief says what to build, the rubric says how it is judged, and the documentation shows the judges that you did it.

## The documentation, mapped to the rubric

| Documentation section | Rubric criterion it supports |
|---|---|
| 1 Project information, 2 Overview (problem, purpose, users) | Requirements and objectives |
| 3 Features and functionality (with screenshots) | Functionality and features |
| 4 System design (process flow, roles, data flow) | System design and architecture |
| 5 UI/UX (screens, navigation flow, usability notes) | UI/UX design |
| 6 Database and data handling (stored data, CRUD, validation) | Database and data handling |
| 7 Code implementation (language, key classes, organisation) | Code quality and structure |
| 8 Error handling and testing (errors handled, test scenarios, sample input/output) | Error handling and debugging |
| 9 Limitations and security | Requirements (honest scope) and data handling |
| 10 Documentation quality (how to run, file organisation) | Documentation |
| 11 Conclusion | Presentation and demo (the story you tell) |

Two sections carry more weight than their length suggests:

- **Section 4, the process flow.** For TechFiesta, draw the screens as boxes and the explicit intents as arrows. That one diagram covers system design, navigation, and "conditional navigation" from the brief.
- **Section 8, test scenarios.** A table of input, expected output and actual output, including wrong inputs (empty fields, rotating the phone, pressing Back mid-flow), is direct evidence for the error-handling criterion.

The formatting rules are plain: A4, Times New Roman or Arial 12 pt body and 14 pt bold headings, 1.5 line spacing, 1-inch margins, page numbers at the bottom, and the file named `CourseCode_ProjectTitle_GroupName`. Set them once in a template document, with heading styles, so the table of contents builds itself.

## Reading the two rubrics

The project rubric gives nine criteria equal weight on a 5-1 scale: 45 points at most. The TechFiesta rubric weighs its parts differently:

| TechFiesta criterion | Points |
|---|---|
| Application logic and functionality | 30 |
| UI/UX design and layout | 25 |
| Navigation and pagination | 15 |
| User experience quality | 15 |
| Exhibit presentation | 10 |
| Peer evaluation | 5 |
| Total | 100 |

Logic and UI together are 55 of 100. A polished booth cannot rescue an app whose logic is thin, and a clever app with a confusing screen loses a quarter of the marks.

## The brief's technical rules

The theme, RESET, asks for apps that help a user pause, reframe or decide, through short interactions repeated many times. The rules:

- **At least three activities:** an entry screen, an interaction screen and a result screen.
- **Explicit intents only:** `new Intent(this, ResultActivity.class)`, naming the target class. Pass data with `putExtra` and read it with `getIntent().getStringExtra(...)`.
- **LinearLayout with layout_weight and weightSum** for proportional layouts.
- **Conditionals, loops and randomisation** in the logic.
- **Optional** SQLite (lesson 03) or SharedPreferences for saved state; **no backend or external APIs**.
- At least **four of six** experience features: multiple outcomes per action, repeated logic, state-based UI changes, conditional navigation, dynamic runtime content, user decisions affecting flow.

## layout_weight in one rule

In a horizontal LinearLayout, give the children `android:layout_width="0dp"` and a weight. Each child gets parent width × weight / weightSum. If the weights add up to less than weightSum, the rest stays empty. Without weightSum, the sum of the weights is used.

Example: a 360 dp row, weightSum 4, buttons with weights 1 and 2: 90 dp and 180 dp, and 90 dp stays empty. Exercise e1 computes this.

## Designing "multiple outcomes per action"

The sample app, QuickReset, has a dashboard, an interaction screen and a result screen; each tap gives a different response. A random pick from a list does that, with two refinements that users notice:

- **No immediate repeats.** Pressing "Reset" twice and getting the same message feels broken. Pick again until the result differs from the last one (exercise e2).
- **State changes what is possible.** Count the taps in a field and change the screen after five, or let a choice on the entry screen decide which list the result comes from. That one design ticks "state-based UI changes", "conditional navigation" and "user decisions affecting flow".

Use `java.util.Random` with a fixed seed while testing, so a demo or a bug report can be reproduced; remove the seed for the exhibit.

## Summary

- Three documents: the documentation format, a nine-criterion 5-1 rubric, and a 100-point TechFiesta rubric.
- Map each documentation section to a criterion; the process-flow diagram and the test-scenario table earn the most.
- Logic (30) and UI (25) dominate TechFiesta marks.
- Rules: three activities, explicit intents, layout_weight with weightSum, conditionals, loops, randomisation, no backend.
- Weighted width = parent × weight / weightSum; avoid repeated random outcomes; let state shape the flow.
