---
id: w03-08-probability-bayes
title: "Probability, conditions and Bayes' theorem"
week: 3
order: 8
minutes: 50
objectives:
  - read joint, marginal and conditional probabilities from a table of counts
  - test whether two events are independent
  - update a probability with Bayes' theorem
  - explain why most alarms can be false when the event is rare
sources:
  - {id: mml-book, scope: "6.1 Construction of a Probability Space", page: 178}
  - {id: mml-book, scope: "6.3 Sum Rule, Product Rule, and Bayes' Theorem", page: 189}
verified: false
---
# Probability, conditions and Bayes' theorem

A classifier does not say "this is urgent". It says "this is urgent with probability 0.6". To use such a number well, you need a few
rules. This lesson takes them from one table of counts.

The course slides for this topic are not in the library. So lessons 8 to 11 follow the book *Mathematics for Machine Learning* and
the StatQuest videos.

## One table, three kinds of probability

A support team labelled 500 tickets:

| | says "refund" | does not | Total |
|---|---|---|---|
| urgent | 45 | 55 | 100 |
| not urgent | 30 | 370 | 400 |
| Total | 75 | 425 | 500 |

A **probability** is a number from 0 to 1. Here it is a share of the tickets.

- **Marginal**: one property alone. P(urgent) = 100 / 500 = 0.2.
- **Joint**: both together. P(urgent, refund) = 45 / 500 = 0.09.
- **Conditional**: one property, when you already know the other. P(urgent | refund) = 45 / 75 = 0.6. Read the bar as "given".

For a conditional probability, keep only the row or column that you know, and divide by **its** total:

$$P(A \mid B) = \frac{P(A, B)}{P(B)}$$

**The order matters.** P(urgent | refund) is 0.6, but P(refund | urgent) is 45 / 100 = 0.45. These two answer different questions.
Mixing them up is the most common mistake in this lesson.

## Three rules

**Complement.** P(not A) = 1 − P(A).

**Product rule.** Multiply along a chain of events: $P(A, B) = P(A \mid B)\,P(B)$. Check: 0.6 · 0.15 = 0.09.

**Sum rule.** Add over all cases of the other variable. "Refund" comes from urgent and from other tickets:

$$P(\text{refund}) = 0.45 \cdot 0.2 + 0.075 \cdot 0.8 = 0.09 + 0.06 = 0.15$$

## Independence

Two events are **independent** if one tells you nothing about the other: $P(A \mid B) = P(A)$. Then, and only then, the joint
probability is a plain product: $P(A, B) = P(A)\,P(B)$.

In the table, P(urgent) · P(refund) = 0.2 · 0.15 = 0.03, but the joint probability is 0.09. So the two are not independent. That is
good news: the word "refund" helps to find urgent tickets.

Independence makes long chains easy. An agent does 10 steps, and each step works with probability 0.95. If the steps are independent:

$$P(\text{all 10 work}) = 0.95^{10} \approx 0.599 \qquad P(\text{at least one fails}) \approx 0.401$$

For "at least one", compute the complement. It is much shorter than adding all the cases.

## Bayes' theorem

Often you know P(evidence | cause), but you need P(cause | evidence). Write the product rule in both orders and divide:

$$P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}$$

| Part | Name | Meaning |
|---|---|---|
| $P(A)$ | prior | what you believed before the evidence |
| $P(B \mid A)$ | likelihood | how well A explains the evidence |
| $P(B)$ | evidence | how common the evidence is in total |
| $P(A \mid B)$ | posterior | what you believe now |

### Example: a camera that looks for defects

In a factory, 2% of the products have a defect. A camera model flags 95% of the defects. It also flags 4% of the good products. A
product is flagged. What is the probability of a defect?

Use 10,000 products:

```
10,000 products
   |
   +-- 200 with a defect ---- 190 flagged   (95%)
   |
   +-- 9,800 good ----------- 392 flagged   (4%)

flagged: 582, and 190 of them have a defect: 190 / 582 = 0.326
```

Only about one flag in three is right, although the camera is good. The reason is the prior: there are 49 good products for each
defect, so even a small error rate on them gives many false alarms. Ignoring the prior is called the **base rate fallacy**.

The same camera in a bad factory, with 20% defects, gives 0.856. So a model's "accuracy" does not tell you how far to trust one alarm.
You also need to know how common the event is.

### Updating twice

The posterior of one test is the prior of the next. A second, **independent** check also flags the product, with the same error
rates:

$$\frac{0.95 \cdot 0.326}{0.95 \cdot 0.326 + 0.04 \cdot 0.674} \approx 0.920$$

Independent means here: for a product whose state you know, the first result says nothing about the second. Running the same model
twice on the same photo is not a second check. It repeats its own mistake.

## From Bayes to a classifier

A text has many words. **Naive Bayes** multiplies the prior by the likelihood of every word, as if the words were independent within a
class. That is not true for real text, hence "naive", but the ranking is often good enough.

For each class, add logarithms (lesson 6 showed why a product of many probabilities becomes 0):

$$\text{score}(c) = \ln P(c) + \sum_{\text{words}} \ln P(\text{word} \mid c)$$

Then turn the two scores into a probability. With $d = \text{score}(\text{spam}) - \text{score}(\text{ham})$, the probability of spam
is $1 / (1 + e^{-d})$. That is the sigmoid of logistic regression.

A language model uses the product rule in the same way. The probability of a text is the product of the probabilities of each token,
given all the tokens before it. Here no independence is assumed.

## Summary

- Conditional: keep the cases that fit the condition, then divide by their total. P(A | B) is not P(B | A).
- Independent events: the joint probability is the product.
- Bayes: posterior = likelihood · prior / evidence.
- For a rare event, most alarms can be false, even from a good detector.
