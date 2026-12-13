---
id: w11-02-error-analysis
title: "Error analysis"
week: 11
order: 2
minutes: 50
objectives:
  - "run the error-analysis process: sample, annotate, build a taxonomy, count"
  - write open-ended failure notes before choosing categories
  - sample traces across features, scenarios and personas
  - know when you've annotated enough
  - turn counted failure modes into a ranked work list
sources:
  - {id: hamel-field-guide, scope: "The error analysis process; bottom-up vs top-down analysis", page: 2}
  - {id: hamel-llm-judge, scope: "Steps 1-3: the principal domain expert, dataset dimensions, pass/fail with critiques", page: 2}
verified: true
---
# Error analysis

Hamel Husain calls error analysis "the single most valuable activity in AI development". It's also the
least glamorous: you read your system's actual outputs, write down what's wrong in plain language, and
count. This lesson is that process, and it's the one that decides what you work on next.

## The process

1. **Build a viewer.** A spreadsheet or a small web page: one row per trace (input, output, and whatever
   context matters), with a column for free-text notes. Making the data *easy to look at* is most of the
   battle; teams that skip this step don't do error analysis.
2. **Sample traces** across the range of your traffic (see below).
3. **Annotate open-endedly** ("open coding"): for each trace, a **pass/fail** judgement and a short note
   on *what* was wrong. Don't pick categories yet.
4. **Build a taxonomy** ("axial coding"): group the notes into failure modes. A model can do the first
   pass over your notes; a human confirms it.
5. **Label every trace** with its failure modes and **count them**.
6. **Fix the biggest cluster**, then re-run the evaluation and repeat.

## Bottom-up, not top-down

**Top-down** means starting from ready-made categories ("hallucination", "toxicity", "coherence"). It's
convenient and it misses what's actually wrong with *your* product.

**Bottom-up** means letting the categories emerge from the notes. The example from Hamel's field guide:
an apartment-industry assistant, annotated by its founder, turned out to fail on **date handling 66% of
the time** ("let's schedule a tour two weeks from now"). Three issues — conversation flow, handoff
failures, and rescheduling — accounted for **over 60% of all problems**. After building specific tests and
fixing them, date-handling success went from **33% to 95%**.

No generic metric would have surfaced "the assistant can't parse relative dates". Counting your own
failures does.

## Sampling

A random sample mostly contains whatever is most common, so you'll see the same failure twenty times
and may miss a rare category entirely. Sample across the dimensions that make your traffic different. Hamel's
judge guide suggests three:

- **Features**: the things your product does (search, summarise, schedule, escalate).
- **Scenarios**: situations that stress it (ambiguous request, missing data, multi-step, out of scope).
- **Personas**: who's asking (new user, power user, someone using the wrong vocabulary).

Take a handful of traces from each interesting combination, including the **boring middle** of your
traffic. Deliberately include successes as well: you need to know what "good" looks like.

One warning: a sample balanced this way contains more rare cases than your real traffic does. It's right for *finding*
failure modes, but its pass rate and percentages aren't those of your product. To report those, use a random sample, or
weight each group by its share of the traffic.

## How much annotating is enough?

Keep going until **new traces stop producing new categories**. In practice that's usually a few dozen to
a hundred traces for a first pass; you'll notice the last twenty adding only counts to existing buckets.
That's your signal to stop annotating and start fixing.

Two rules that keep the labels usable:

- **One person owns the labels.** Hamel calls it the *principal domain expert*, a "benevolent dictator"
  whose judgement is the standard. Multiple annotators without an agreed standard produce disagreement
  that's indistinguishable from model error.
- **Binary pass/fail plus a critique**, not a 1-5 score. Binary forces clarity about what actually matters,
  is easy to act on, and makes the criteria explicit. The written critique carries the nuance that the
  binary judgement loses, and later becomes the material for your judge prompt (lesson 4).

## From counts to a work list

The output of error analysis is a table:

| Failure mode | Count | Share | Fix |
|---|---|---|---|
| relative dates misparsed | 33 | 34% | date-parsing tool + tests |
| doesn't hand off to a human | 18 | 19% | explicit escalation rule + eval cases |
| loses context across turns | 12 | 12% | query rewriting (week 10) |
| citation missing | 6 | 6% | validation + retry (week 9) |

Work top-down through that list, and after each fix re-run the whole eval set (lesson 1) so you see both
the improvement and anything you broke. Failure counts are also how you justify the work: "34% of failures
are one bug" is an argument a manager can act on.

## Summary

- Error analysis: build a viewer, sample, annotate open-endedly, build a taxonomy, count, fix the biggest cluster, repeat.
- Bottom-up categories beat generic top-down metrics; real example: three issues were 60% of failures, and date handling went 33% → 95% once counted and fixed.
- Sample across features, scenarios and personas, including ordinary traffic and successes.
- Stop annotating when new traces stop adding new categories.
- One owner for the labels; binary pass/fail plus a written critique, not a 1-5 scale.

**Read next:** Hamel Husain's field guide (error analysis section) and steps 1-3 of his LLM-as-judge guide.
