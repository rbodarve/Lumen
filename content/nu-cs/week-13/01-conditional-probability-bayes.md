---
id: w13-01-conditional-probability-bayes
title: "Conditional probability and Bayes' theorem: from dice to a diagnosis"
week: 13
order: 1
minutes: 35
objectives:
  - compute a conditional probability by restricting the sample space
  - "state Bayes' theorem and name its parts: prior, likelihood, evidence, posterior"
  - invert a conditional probability, and explain why P(A | B) ≠ P(B | A) in general
  - see why a rare condition makes most positive tests false alarms
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/Conditional Probability.pdf (dice example, what A and B have in common, Bayes' theorem)"}
verified: false
---
# Conditional probability and Bayes' theorem: from dice to a diagnosis

Logistic regression modelled P(class | features) directly with a linear score. The next family of classifiers takes a different
route: it models how features arise *within* each class, then flips the direction with Bayes' theorem. The course starts with a
short deck on conditional probability. This lesson follows its dice example and then adds a worked case that shows why the flip
matters.

## Conditional probability

The slides define it as the probability of an event, given that another event is already known to have happened. Their example
uses one roll of a fair die:

- A: the value is less than 4, so A = {1, 2, 3}.
- B: the value is odd, so B = {1, 3, 5}.

"What is the probability of A, knowing B?" Knowing B shrinks the possible outcomes from six to three: {1, 3, 5}. Of those, the
ones also in A are {1, 3}, "what A and B have in common". So

```
P(A | B) = P(A ∩ B) / P(B) = (2/6) / (3/6) = 2/3
```

In the slides' words: if I know the value is odd, then 2 out of 3 times it is less than 4.

The vertical bar reads "given". The general rule: **restrict the sample space to B, then count how much of it is also A.**

Here P(B | A) is also 2/3, because A and B both have three outcomes. That is a coincidence of this example. In general the two
directions differ, often by a lot.

## Bayes' theorem

Both directions share the same intersection:

```
P(A ∩ B) = P(A | B) · P(B) = P(B | A) · P(A)
```

Divide by P(B) and you get **Bayes' theorem**, which the slides describe as a rule for inverting conditional probabilities: from
effect back to cause.

```
P(A | B) = P(B | A) · P(A) / P(B)
```

In classification, A is a class and B is the observed features:

```
P(class | features) = P(features | class) · P(class) / P(features)
       posterior          likelihood        prior       evidence
```

- **Prior** P(class): how common the class is before seeing anything.
- **Likelihood** P(features | class): how typical these features are for that class.
- **Evidence** P(features): the same for every class, so it does not change which class wins.
- **Posterior** P(class | features): what we want.

## Why the direction matters: a screening test

A disease affects 1% of people. A test detects it 90% of the time (P(positive | disease) = 0.9). It also gives a false positive for
5% of healthy people (P(positive | healthy) = 0.05). You test positive. How likely is it that you have the disease?

```
P(disease | positive) = 0.9 × 0.01 / (0.9 × 0.01 + 0.05 × 0.99) = 0.009 / 0.0585 ≈ 0.154
```

Only about **15%**, although the test is "90% accurate". The disease is rare. Among 1 000 people, about 9 sick people test
positive, but so do about 50 healthy ones.

Confusing P(positive | disease) = 0.9 with P(disease | positive) = 0.154 is called the **base-rate fallacy**. The prior is the
part people forget.

## Connection to what comes next

A Bayes classifier picks the class with the largest posterior. Because the evidence is shared, it compares only

```
P(features | class) · P(class)
```

for each class. The hard part is the likelihood of a whole set of features, such as all the words of an email. Lesson 2 shows
the "naive" simplification that makes it easy.
