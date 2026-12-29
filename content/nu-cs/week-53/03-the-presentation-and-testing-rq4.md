---
id: w53-03-the-presentation-and-testing-rq4
title: "The final-project slides, and how RQ4 could have been tested"
week: 53
order: 3
minutes: 40
objectives:
  - turn a paper into slides with assertion titles, one message per slide and readable numbers
  - spot slide defects that the author no longer sees (cut-off text, double bullets, screenshots of tables)
  - explain why "the null hypothesis was rejected" needs a test behind it
  - test a difference in relative variability with a bootstrap confidence interval
sources:
  - {id: nu-ccdatscl, scope: "Final Project (Dota 2 Performance)/Presentation/Presentation_Dota2Performance_Draft.pdf (13 slides: introduction, objectives, methodology, seven chart slides, key findings, conclusion); Final Project (Dota 2 Performance)/Presentation/Presentation_Dota2Performance_Final.pdf (20 slides: MOBA introduction, four research questions with hypotheses, participants, variables, tools, definitions, cleaning, statistical analysis, dataset overview with a viewer screenshot and table, EDA, RQ slides with table screenshots, hypothesis-testing outcomes, limitations, conclusion; slides 11, 14 and 18 viewed as images)"}
verified: false
---
# The final-project slides, and how RQ4 could have been tested

## Draft and final at a glance

| | Draft (13 slides) | Final (20 slides) |
|---|---|---|
| Opening | "Study introduction" bullets | Dota 2 and the MOBA genre |
| Questions | objectives as bullets | four research questions, each with full H₀ and H₁ |
| Methods | one slide | five slides: participant and variables, data logging and tools, definitions, cleaning, analysis |
| Results | seven charts; only the heatmap shows numbers, and no test results | tables of means, U tests and effect sizes, charts per question |
| Findings | "KDA is the strongest differentiator" | "null hypothesis rejected" for all four questions |

The final deck fixes the draft's biggest gap: the draft showed charts and stated findings but gave no test results to support them. The final deck adds the evidence. It also adds a lot of paper text, and that creates new problems.

## One message per slide

A slide is read in a few seconds while someone talks. Three habits help:

1. **Assertion titles.** Replace a topic title with the finding. "RQ1: Does combat efficiency (KDA) significantly differ between wins and losses?" becomes **"Wins have 2.2 times the KDA of losses (4.58 vs 2.05)"** (4.58 / 2.05 = 2.23 [ran]). The audience gets the answer even if it misses the chart.
2. **The few numbers that matter, large.** Slide 14 shows two tables as dark screenshots from a notebook, with small grey text. Retype the key row in the slide's own font: KDA, U = 2153.5, p < 0.001, r = 0.76.
3. **Methods in one slide.** Five slides of variables, tool versions and definitions read like the paper. Keep one slide (data, n = 99, tests used) and put the rest in a backup slide for questions.

The full H₀/H₁ text for four questions fills a slide nobody can read aloud. State each question once; the hypotheses can go in the paper.

The MOBA-history opening ("spiritual successor of DOTA ...") does not help an audience that came for the data. Start with the question and why it matters.

## Defects the author stops seeing

Looking at the final slides as images shows problems a text read misses:

- **Slide 18 cuts off a sentence.** The RQ4 bullet ends with "greater relativevariability over", with no end and missing spaces. Text that overflows a box disappears off the slide.
- **Double bullets.** Each line on slide 18 has the theme's arrow bullet and a typed "•".
- **An unreadable screenshot.** Slide 11 puts a tiny screenshot of a data viewer above the table. If the audience cannot read it, it is decoration; remove it or enlarge one part.
- **Unexplained terms.** "Rank-biserial r" and "monotonic association" appear without a word of explanation. Say "r runs from −1 to 1; 0.76 is large" once.

A last check before presenting: export to PDF and look at every page at the size the audience will see.

## "Rejected" needs a test

The outcomes slide says the null hypothesis was rejected for all four questions. For RQ1 to RQ3 a test stands behind the claim (Mann-Whitney U, Spearman ρ). For RQ4, "no difference in variability between combat and economic metrics", the paper only **compares two CVs**: 42.73% for KDA versus 23.55% for GPM. Two numbers that differ are not a test. Without a p-value or a confidence interval, the honest wording is "KDA varied more than GPM", not "H₀ was rejected".

## A bootstrap test for RQ4

A bootstrap answers "how much would this CV ratio change in another sample like this one?" Resample matches with replacement many times, and recompute the statistic each time:

```text
  repeat B = 2000 times:
      draw 99 match indices with replacement
      ratio_b = CV(KDA of those matches) / CV(GPM of those matches)
  95% CI = 2.5th and 97.5th percentiles of ratio_b
```

Resample **whole matches**, so each match keeps its own KDA and GPM together; that keeps the correlation between them. If the whole interval lies above 1, KDA's relative variability is reliably higher. The match-level CVs are 67.0% and 30.1% (lesson 02), a ratio of 2.2, so the interval is likely to sit well above 1. Only the data can say. That is the sentence the RQ4 slide needed.

Exercise e2 implements this. The bootstrap fits this project because it needs no assumption about the shape of the distributions. Matches are treated as independent; a block bootstrap would resample whole weeks if form carries over from one match to the next.

## Summary

- The final deck added the numbers the draft lacked, but also too much paper text: one message per slide, assertion titles, key numbers retyped large.
- Check the exported slides as images: cut-off text, double bullets, unreadable screenshots.
- "H₀ rejected" needs a test; RQ4 compared two CVs without one.
- A bootstrap CI of the CV ratio, resampling whole matches, would have tested RQ4.
