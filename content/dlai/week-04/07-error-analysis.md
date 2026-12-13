---
id: w04-07-error-analysis
title: "Error analysis: look at the mistakes"
week: 4
order: 7
minutes: 45
objectives:
  - sort about 100 mistakes into categories
  - compute the most that a project can gain
  - decide when wrong labels are worth fixing
  - compare error rates between groups of the data
sources:
  - {id: dlai-slides-mls, scope: "C2_W3.pdf p. 42-51 (the development loop, error analysis)"}
  - {id: dlai-mly, scope: "Chapters 13-19 (basic error analysis)", page: 29}
verified: false
---
# Error analysis: look at the mistakes

Bias and variance tell you **what kind** of problem you have. They do not tell you which examples go wrong. For this you must read the
mistakes yourself. It takes an hour or two, and it can save a month of work in the wrong direction.

## Start simple, then look

Do not plan the perfect system. Build a simple one in a few days. Its mistakes show you what to do next:

```
   build or change the model
        ^              |
        |              v
   decide what     train and measure
   to do next          |
        ^              v
        +---- look at the mistakes
```

## The method

1. Take about 100 examples from the dev set that the model got **wrong**. Choose them at random.
2. Make a table: one row per example, one column per category.
3. Read each example, and tick every category that fits. Write a short comment.
4. New categories will appear while you read. Add a column, and go through the earlier rows again.
5. Count the ticks in each column.

One example can have several ticks. So the shares can add up to more than 100%.

## What the counts tell you

A model that sorts support messages has 12% errors on the dev set. You read 100 of the mistakes:

| Category | Share of the mistakes | Error if you solve it completely |
|---|---|---|
| mixes Filipino and English | 38% | 12% → 7.4% |
| fewer than five words | 24% | 12% → 9.1% |
| wrong label in the data | 9% | 12% → 10.9% |
| irony | 4% | 12% → 11.5% |

The last column is the **ceiling**: the most that this work can gain. The formula is: error · (1 − share).

Somebody wants to spend a month on irony detection. The table ends this discussion. Even a perfect solution removes only half a point.

A ceiling is not a forecast. The best next step also depends on how much of the category you can really solve, and on how long it takes. Five
days for half of the short messages can be better than three months for most of the mixed ones.

**The counts are estimates too.** With 100 examples, 38% means about 28% to 48% (week 3, confidence intervals). That is good enough to see that
mixed language matters more than irony. It is not good enough to rank 24% against 30%.

## How many mistakes to read?

| Mistakes | What you can see |
|---|---|
| 10 | very little, but better than nothing |
| 20 | a rough idea of the main reasons |
| 50 | a good picture |
| 100 | a very good picture |

A better model needs a larger dev set for this. With 5% errors, 100 mistakes need about 100 / 0.05 = 2,000 dev examples.

## Do not read the whole dev set

Whoever reads examples also learns them. You will repair exactly these cases, and then the dev error is too good. With a large dev set, make two
parts:

- **Eyeball set**: you read its mistakes. Choose its size so that it has about 100 mistakes.
- **Blackbox set**: you never read it. You only measure on it, and you choose λ and the threshold with it.

If the eyeball set improves much faster than the blackbox set, you have adapted to it. Then take fresh examples. If you have little data, use
everything as the eyeball set. Reading the mistakes is more important than the separation.

## Wrong labels

Some "mistakes" of the model are mistakes of the person who wrote the label. Is it worth fixing them? Compare their share with the rest:

| | Early model | Later model |
|---|---|---|
| Total error | 12% | 3% |
| from wrong labels | 1.08% | 1.08% |
| their share of the mistakes | 9% | 36% |

Early on, other reasons matter more. Later, more than a third of the measured error is not the model's fault. Then you can no longer tell which
of two good models is better. Now fix the labels.

Two rules:

- Treat the **dev and test set in the same way**. Otherwise they no longer measure the same thing.
- If you can, also check examples that the model got **right**. There the label and the model can both be wrong. Reading only the mistakes
  makes the model look better than it is.

## Count groups, not only mistakes

Of 120 mistakes, 84 come from the website and 36 from the app. But how many messages come from each?

| Source | Messages | Mistakes | Error rate |
|---|---|---|---|
| App | 600 | 36 | 6% |
| Website | 400 | 84 | 21% |
| All | 1,000 | 120 | 12% |

The average of 12% describes neither group. Compute the error rate for each important group: source, language, device, length. A model that is fine
on average can fail a whole group of users. This is also the first step to find out if a system is **unfair** to some people.

## The same method for language models

Error analysis works without training. If you build with a ready-made language model, read 100 bad answers, name the reasons and count them. The
repair is then a better prompt, a better search or a rule in code. In the AI/ML curriculum, week 11 builds the evaluation of LLM systems on
exactly this step.

## Summary

- Read about 100 mistakes from the dev set, tick categories and count.
- Ceiling = error · (1 − share). Compare it with the effort before you start a project.
- Fix wrong labels when they are a large part of the remaining errors, in dev and test together.
- Look at the error rate for each group. An average can hide a failure.
