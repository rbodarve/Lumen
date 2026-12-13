---
id: w04-05-splits-bias-variance
title: "Training, dev and test sets: find out what is wrong"
week: 4
order: 5
minutes: 55
objectives:
  - split data into a training, dev and test set, and say what each one is for
  - choose dev and test data that look like the real use
  - diagnose bias and variance from the training error, the dev error and a baseline
  - use a learning curve to decide if more data will help
sources:
  - {id: dlai-slides-mls, scope: "C2_W3.pdf p. 5-41 (evaluating and choosing models, bias and variance, learning curves)"}
  - {id: dlai-mly, scope: "Chapters 5-7, 11 and 12 (dev and test sets)", page: 14}
  - {id: dlai-mly, scope: "Chapters 20-23 (bias, variance, optimal error rate); 28-31 (learning curves)", page: 42}
verified: false
---
# Training, dev and test sets: find out what is wrong

Your model makes too many mistakes. You could collect more data, add features, or build a larger model. Each of these can take weeks, and
most of them will not help. Two or three error numbers tell you which one has a chance. First you need numbers that you can trust.

## Three sets, three jobs

| Set | Job | How often you use it |
|---|---|---|
| **Training set** | fit the weights | all the time |
| **Dev set** (also: validation set, cross validation set) | make decisions: degree, λ, features, threshold | after every idea |
| **Test set** | one honest estimate at the end | once |

Why is the dev set not enough? Because you **choose** with it. Imagine 20 models that are all equally good: each is right for 80% of all
messages. You measure them on the same kind of dev set and keep the best:

| Size of the dev set | Average result of the "best" of the 20 |
|---|---|
| 100 | about 87% |
| 1,000 | about 82% |
| 10,000 | about 81% |

The winner is not better. It was lucky. So the dev result of a chosen model is too good, above all with a small dev set. The test set was
not part of the choice, so its result is honest. If you use the test set to decide something, it becomes a second dev set.

## How large?

- With some thousand examples: 60% training, 20% dev and 20% test is a common start.
- With millions of examples: 1% each for dev and test can be enough. What counts is the number of examples, not the percentage.

The dev set must be large enough to show the differences that matter to you. In week 3 you computed the standard error: for 100 examples
and 80% accuracy it is 4 points. Such a set cannot separate 80% from 82%.

## Which data?

> Choose dev and test data that look like the data you will get in real use.

An example from *Machine Learning Yearning*: a team trains a cat detector on pictures from websites. Training and test set come from the
same websites, and the result is very good. In the app it fails, because users send dark, blurred phone pictures.

Three rules follow:

1. **Dev and test set from the same source.** If they differ, and the test result is bad, you cannot tell why.
2. **No twins.** Pictures of the same person, or messages of the same customer, must all go into one set. Otherwise the model recognises the
   person and not the problem. Split by customer, not by message.
3. **Respect time.** To predict the future, train on the past and test on later data. A random split lets the model look ahead.

If information from the dev or test set gets into training, this is called **data leakage**. A result that is too good to be true usually
has this reason.

## Bias or variance?

Now compare three numbers:

```
baseline error          what is possible (a human, an old system)
      |
      |  gap 1: avoidable bias   ->  the model is too weak
      v
training error
      |
      |  gap 2: variance         ->  the model does not generalise
      v
dev error
```

Four systems for the same kind of task:

| | Baseline | Training | Dev | Gap 1 | Gap 2 | Diagnosis |
|---|---|---|---|---|---|---|
| A | 2% | 3% | 12% | 1 | 9 | high variance |
| B | 2% | 14% | 15% | 12 | 1 | high bias |
| C | 2% | 14% | 24% | 12 | 10 | both |
| D | 13% | 14% | 15% | 1 | 1 | good: near the limit |

B and D have the **same** training and dev error, but not the same diagnosis. In D even humans make 13% errors, for example because the
audio is very noisy. So there is little left to win. Without a baseline you would spend weeks on a problem that has no solution.

## The remedy fits the diagnosis

| Action | Helps against |
|---|---|
| more training data | variance |
| fewer features | variance |
| larger λ | variance |
| more or better features | bias |
| smaller λ | bias |
| larger model | bias |

For neural networks there is a simple recipe. Is the training error too high? Take a larger network. Is the dev error too high? Get more
data. Then check again. With suitable regularization a larger network rarely hurts. It only costs more computing time.

## Learning curves: is more data worth the money?

Train the same model on more and more examples, and measure both errors each time. Here are the mean squared errors for the curve from
lesson 4 (typical values from 400 repetitions). The noise alone gives 0.0625, so on new data no model can do better:

| Examples | Degree 1: training | Degree 1: dev | Degree 8: training | Degree 8: dev |
|---|---|---|---|---|
| 20 | 0.103 | 0.123 | 0.036 | 0.249 |
| 50 | 0.107 | 0.117 | 0.051 | 0.079 |
| 200 | 0.111 | 0.113 | 0.060 | 0.065 |
| 1,000 | 0.112 | 0.112 | 0.062 | 0.063 |

- **Degree 1, high bias.** The two errors meet early, but far above 0.0625. Fifty times the data gave almost nothing. A line cannot become a
  curve.
- **Degree 8, high variance.** There is a large gap at first, and it closes with more data. In the end the flexible model wins.

The training error **rises** with more data. That is normal: ten points are easy to fit, a thousand are not.

You do not need new data to draw this curve. Train on 25%, 50% and 100% of what you have. If the dev error still falls at the end, more data
will probably help.

## When the numbers point the wrong way

Change the dev set or the metric if

- real users send other data than your dev set contains;
- the dev result is much better than the test result: you have adapted to the dev set, so get a fresh one;
- the metric prefers a model that you would not give to users.

## Summary

- Training set for the weights, dev set for decisions, test set once at the end.
- Dev and test data must look like the real use. Keep twins together, and respect time.
- Gap from baseline to training: bias. Gap from training to dev: variance.
- More data helps against variance, not against bias. A learning curve shows which one you have.
