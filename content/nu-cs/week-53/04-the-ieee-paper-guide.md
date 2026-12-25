---
id: w53-04-the-ieee-paper-guide
title: "The course's IEEE paper guide: what each section must answer"
week: 53
order: 4
minutes: 35
objectives:
  - name the six sections of the guide and the questions each must answer
  - keep results (what the data show) apart from discussion (what they mean)
  - apply the guide's citation rules (consecutive numbers in brackets, author lists, "unpublished" and "in press")
  - adapt a template written for self-tracked data to a project with a different data source
sources:
  - {id: nu-ccdatscl, scope: "Week 12/Reference_CCDATSCL_IEEEPaperGuide.pdf (template paper: abstract and index terms; I Introduction with six questions; II Literature review with five; III Methodology with participants, data collection, operational definitions, cleaning, statistical analysis and seven questions; IV Results with required statistics and figure rules; V Discussion with interpretation, comparison, limitations, recommendations; VI Conclusion; reference rules); Week 13/Reference_CCDATSCL_IEEEPaperGuide.pdf (the same guide; only line breaks differ)"}
verified: false
---
# The course's IEEE paper guide: what each section must answer

## What the guide is

The guide is a two-page paper in IEEE conference format. Each section of the guide explains what that section should contain and ends with a list of questions. It assumes a **personal data project**: sleep, mood, study hours, gaming or running, logged by the student about the student. The two copies (weeks 12 and 13) have the same text.

## The six sections as questions

```text
  Abstract -------- problem, approach, key findings, significance; readable alone
  I   Introduction  topic, why it matters, prior findings, the gap, goals, research questions
  II  Literature    what others studied, their methods, findings, limits; how you differ
  III Methodology   participant, variables and how measured, period, tools, cleaning,
                    tests chosen and why, bias and measurement error
  IV  Results       the data overall, descriptive patterns, relationships, test results, figures
  V   Discussion    meaning, comparison with prior work, explanations, limitations, future work
  VI  Conclusion    key findings, what you learned, real-life use, final answer
```

A useful way to use it: write each question as a heading in your draft, answer it in two or three sentences, then delete the headings. Every question answered means no section is missing.

Two questions are easy to skip and expensive to miss:

- **"What statistical methods did you select and why?"** The "why" matters. "We used Mann-Whitney U because KDA is right-skewed" (lesson 02) answers it; "we used a t-test" does not.
- **"Did you consider bias or measurement errors?"** A self-logged mood score, a sensor that is not worn, a script that picks one player: each one belongs here.

## Results versus discussion

The guide is strict: results report "what the data shows ... without yet interpreting their deeper meaning". The discussion explains.

| Results (IV) | Discussion (V) |
|---|---|
| "Wins had higher median KDA than losses (U = 2153.5, p < 0.001, r = 0.76)." | "Winning teams may take fights on their own terms, so KDA partly reflects the win itself." |
| "Weekly KDA had CV 42.7%, GPM 23.6%." | "Fights depend on teammates and opponents; farming depends more on the player." |

Keeping them apart lets a reader accept your numbers while disagreeing with your explanation.

The guide also lists what results must include: mean, median and SD; histograms; time-series trends; a correlation matrix; test results with **p-values and effect sizes**. Each figure needs a title, a caption, and an interpretation in the text. A figure that the text never mentions should go.

## Methodology must allow repetition

The guide's goal for section III: "another researcher could repeat your study using only your description". Its checklist:

- **Participants:** "You (the student) as the subject", with demographics but no private information.
- **Data collection:** the variables, how often they were logged, and the tool (spreadsheet, Strava, Fitbit, diary).
- **Operational definitions:** a precise rule per variable, such as "Productivity = number of hours studied per day" and "Mood = 1-5 self-rating".
- **Cleaning:** outliers, missing values, text to numbers, units.
- **Analysis:** the tests and the plots.

## When the template does not fit

The Dota 2 paper followed the template's participant section closely: one consenting individual, anonymised, with academic workload as a possible influence. The retrieval code (lesson 01) did something else: it chose an unknown player from public matches. Section III must describe the study you actually did, not the study the template expected.

If your data do not come from you:

- describe the selection rule and the source (here the OpenDota API, the date window and the playtime filter);
- state the data's status (public match records) and how you anonymised them in every file you hand in;
- drop limitations that only fit self-tracking (self-report bias, your own workload), and add the real ones (selection on playtime, no knowledge of the player's role or party).

## The citation rules

The guide's reference section gives IEEE's rules:

1. **Number citations consecutively** in brackets, in order of first appearance: [1], [2], [3]. The sentence's punctuation comes after the bracket [2].
2. **Refer to the number,** "as in [3]", not "Ref. [3]", except at the start of a sentence: "Reference [3] was the first ...".
3. **Authors:** give all authors' names unless there are six or more. The guide says not to use "et al." otherwise.
4. **Status:** a submitted but unpublished paper is cited as "unpublished"; an accepted one as "in press".
5. **Titles:** capitalise only the first word and proper nouns.
6. **Footnotes** are numbered separately in superscripts and never placed in the abstract or the reference list.

Reference managers (Zotero is free) and LaTeX with BibTeX apply these rules automatically. Copying a citation from a web page by hand is how literal Markdown asterisks end up in a final PDF (lesson 02).

## Summary

- Each section ends with questions; answer every one, then delete the question headings.
- Results report; discussion explains. Results need p-values and effect sizes; every figure needs a title, a caption and a mention in the text.
- Methodology must let someone repeat the study, and must describe what you did, even when the template assumed self-tracked data.
- IEEE citations: consecutive bracket numbers, all authors below six, "unpublished" and "in press" where they apply.
