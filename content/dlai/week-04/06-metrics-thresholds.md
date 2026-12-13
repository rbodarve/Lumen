---
id: w04-06-metrics-thresholds
title: "Precision, recall and the right threshold"
week: 4
order: 6
minutes: 50
objectives:
  - explain why accuracy fails when one class is rare
  - compute precision, recall and F1 from counts
  - choose a threshold from the costs of the two kinds of mistakes
  - reduce several goals to one number that a team can optimise
sources:
  - {id: dlai-slides-mls, scope: "C2_W3.pdf p. 74-79 (precision, recall, F1)"}
  - {id: dlai-mly, scope: "Chapters 8-10 (one metric, optimizing and satisficing)", page: 20}
verified: false
---
# Precision, recall and the right threshold

The last lesson compared errors. But not every mistake costs the same, and one number can hide the mistakes that matter. This lesson
helps you to choose what you measure.

## Accuracy can hide a useless model

A support team gets 1,000 messages. 40 of them are urgent. A program that always says "not urgent" is right for 960 messages: 96% accuracy.
It never finds an urgent one.

Now a real model flags 50 messages, and 30 of these are urgent:

| | Flagged | Not flagged |
|---|---|---|
| urgent (40) | 30 **true positives** | 10 **false negatives**: missed |
| not urgent (960) | 20 **false positives**: false alarms | 940 **true negatives** |

Its accuracy is 97%. That is only one point better than the useless program. When one class is rare, accuracy says very little.

## Two better questions

**Precision**: of the flagged messages, how many are really urgent?

$$P = \frac{\text{true positives}}{\text{all flagged}} = \frac{30}{50} = 0.60$$

**Recall**: of the urgent messages, how many were found?

$$R = \frac{\text{true positives}}{\text{all urgent}} = \frac{30}{40} = 0.75$$

Low precision annoys the people who check the alarms. Low recall means that urgent messages wait. The useless program has recall 0, so
it cannot hide any more. Its precision does not exist, because it flags nothing: 0 / 0. Libraries usually report 0 and a warning.

Precision is P(urgent | flagged) from week 3, and recall is P(flagged | urgent). So precision also depends on how rare the class is. The
same model has a lower precision on a day with fewer urgent messages.

## The threshold moves both

The model gives each message a probability. You decide from which value on it counts as flagged. Ten messages, sorted by probability:

| Probability | 0.95 | 0.90 | 0.80 | 0.70 | 0.60 | 0.45 | 0.40 | 0.30 | 0.20 | 0.10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Urgent? | yes | yes | no | yes | yes | no | yes | no | no | no |

| Threshold | Flagged | Precision | Recall | F1 |
|---|---|---|---|---|
| 0.85 | 2 | 1.00 | 0.40 | 0.57 |
| 0.50 | 5 | 0.80 | 0.80 | 0.80 |
| 0.35 | 7 | 0.71 | 1.00 | 0.83 |
| 0.05 | 10 | 0.50 | 1.00 | 0.67 |

A lower threshold flags more. So recall can only rise or stay the same. Precision usually falls, but not at every step.

The model did not change in this table. You can change the threshold in one second, without new training.

## Let the costs decide

Put a price on each mistake. A missed urgent message costs 10 units, and a false alarm costs 1 unit, the time to read it:

| Threshold | Missed | False alarms | Cost |
|---|---|---|---|
| 0.85 | 3 | 0 | 30 |
| 0.50 | 1 | 1 | 11 |
| 0.35 | 0 | 2 | **2** |
| 0.05 | 0 | 5 | 5 |

Here 0.35 is best, not the default 0.5. If a machine blocks accounts without any human check, a false alarm is expensive, and a higher
threshold is better.

Choose the threshold on the **dev set**. It is a decision like λ. Ten messages are far too few for this. They only show the method.

## F1: one number from two

Model A has P = 0.95 and R = 0.90. Model B has P = 0.98 and R = 0.85. Which one is better? With two numbers the team can argue for a long
time. The **F1 score** is one number:

$$F_1 = \frac{2PR}{P + R}$$

A has 0.924 and B has 0.910. So A wins.

Why not the plain average? Look at a model that flags **everything**, with P = 0.02 and R = 1. The average is 0.51, which sounds usable. F1 is
0.039. F1 is low as soon as **one** of the two is low.

F1 treats precision and recall as equally important. If they are not, use the costs, or fix one and optimise the other: "the best
precision with a recall of at least 0.95".

## Several goals: one to optimise, the others only good enough

Speed and size matter as well:

| Model | F1 | Time per message |
|---|---|---|
| A | 0.82 | 80 ms |
| B | 0.86 | 95 ms |
| C | 0.91 | 1,500 ms |

Do not invent a formula such as "F1 − 0.5 · time". Set a limit instead: at most 100 ms. Then take the best F1 among the models that meet it.
Here that is B.

- The time is a **satisficing metric**: good enough is enough.
- F1 is the **optimizing metric**: more is always better.

With many goals, choose **one** optimizing metric and give all others a limit. Then every new idea gets a clear yes or no within minutes. This
is worth more than a perfect metric: a team that can test ten ideas per day learns faster than a team that discusses two.

## In code

```python
from sklearn.metrics import classification_report, precision_score, recall_score

truth = [1, 1, 0, 1, 1, 0, 1, 0, 0, 0]
prob = [0.95, 0.90, 0.80, 0.70, 0.60, 0.45, 0.40, 0.30, 0.20, 0.10]
flagged = [int(p >= 0.35) for p in prob]
print(round(precision_score(truth, flagged), 2))   # 0.71
print(round(recall_score(truth, flagged), 2))      # 1.0
print(classification_report(truth, flagged))       # all numbers, for both classes
```

State which class is "positive". The numbers for "urgent" and for "not urgent" are very different.

## A correction for the slides

On C2_W3.pdf p. 79, the average for algorithm 3 is written as 0.501. It is (0.02 + 1.0) / 2 = 0.51. The point of the slide does not change.

## Summary

- With a rare class, compare accuracy with the program that always says "no".
- Precision: how many alarms are right. Recall: how many cases are found.
- The threshold trades one for the other. Choose it on the dev set, from the costs of the mistakes.
- Use one optimizing metric, and give the other goals a limit.
