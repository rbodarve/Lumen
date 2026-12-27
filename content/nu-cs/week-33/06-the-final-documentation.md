---
id: w33-06-the-final-documentation
title: "The final documentation: eleven sections, APA style and a task checklist"
week: 33
order: 6
minutes: 30
objectives:
  - map each section of the final documentation to the lesson or course outcome that produces its content
  - apply the instruction's APA rules for citations, tables, figures and appendices
  - spot where the instruction's examples differ from APA 7th edition, and decide what to follow
  - turn a task checklist into one that shows progress and blocked work
sources:
  - {id: nu-ccsfen2l, scope: "Week 7/Documentation Instruction.pdf and Week 8/TOC - Documentation Instruction.pdf (identical: eleven-section table of contents and APA 7 formatting instruction); Week 9/LOOP Checklist of Tasks as of January 31.pdf (column layout only)"}
verified: false
---
# The final documentation: eleven sections, APA style and a task checklist

The Week 7 and Week 8 folders hold the same file: the table of contents and formatting rules for the final project documentation. The Week 9 folder adds one team's task checklist. This lesson shows where each section's content comes from, checks the formatting instruction, and improves the checklist.

## Eleven sections, and where they come from

```text
 1 cover page             title, team, course, date
 2 executive summary      objectives and outcomes, written last
 3 introduction           problem, objectives, scope and limits   <- week 32, lesson 06
 4 requirements           stakeholders, requirements, use cases   <- syllabus weeks 4-5
 5 system design          vision, architecture, patterns, ERD, UI <- week 32 l.04; this week l.03, l.04
 6 project management     agile practices, sprints, timeline      <- week 32, lesson 05
 7 development process    standards, tools, implementation        <- this week, lesson 04
 8 testing                test cases, results, bugs, user guide   <- this week, lesson 05
 9 conclusion             outcomes, lessons learned, future work
10 references             APA
11 appendices             minutes, screenshots, other documents
```

Three points stand out. Section 5 asks for the vision statement, so the vision from week 32 must be fixed before the design is written around it. Section 8 asks for test results and bug tracking as well as test cases, so the team must keep records while it tests; they cannot be written up at the end. And the user guide sits under Testing. That placement is odd, but a reasonable reading is that writing the guide tests whether the system is usable. It could also go in an appendix.

The outline has no section for ethics and legal issues, although course outcome 2 and syllabus week 12 cover them. A short subsection in Requirements (personal data handled, licences of the libraries and assets used) fills that gap.

## The APA rules

The instruction asks for APA 7th edition:

- Times New Roman 12, Arial 11 or Calibri 11; double spacing everywhere; 1-inch margins; page numbers top right from the title page on;
- in-text citations as (Author, Year), with a page number for direct quotes;
- a References page in alphabetical order;
- tables with a number and an italic title *above*, figures with a number and a caption *below*, and every table and figure mentioned in the text;
- appendices on new pages, lettered A, B, C, and mentioned in the text.

Three of its rules and examples do not match APA 7 as published:

- **Level 3 headings.** The instruction describes them as indented, bold, sentence case and ending with a period. That was the APA 6 style. APA 7 makes level 3 flush left, bold italic and title case, and moves the indented run-in style to level 4.
- **"Retrieved from".** APA 7 drops "Retrieved from" before a URL for most online sources.
- **Figure captions.** The instruction puts a figure's caption below it. APA 7 puts figures in the same form as tables: the bold number and the italic title above the figure, and only notes below.

Teams should follow the instruction where it is explicit, because the instructor grades against it, and ask the instructor about the three differences. A team that uses citation software set to APA 7 will otherwise produce headings that disagree with the instruction.

APA's author rules also matter: one author gives (Sommerville, 2020), two give (Farley & Sommerville, 2020), and three or more give (Pressman et al., 2015) from the first citation onward.

## The checklist

The team's checklist has four columns: task, assigned member(s), status and completion date. It is a good start. A few changes make it a management tool instead of a record:

- **a due date** next to the completion date, so lateness is visible;
- **a link to the backlog item** (week 32, lesson 05), so the checklist and the sprint plan cannot drift apart;
- **a fixed set of status values** (to do, in progress, blocked, done), with a "blocked by" column, because blocked work is what a daily scrum should talk about;
- **one owner per task**, even if several people help. A task owned by "everyone" has no one to ask.

Its date ("as of January 31") makes it a snapshot. Kept in the repository or a shared sheet with its history, the same table becomes the project timeline that section 6 asks for.
