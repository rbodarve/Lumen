---
id: w42-04-sgd-on-a-line
title: Stochastic gradient descent on a line
week: 42
order: 4
minutes: 25
objectives:
  - run batch gradient descent on intercept and slope from the deck's starting point
  - run the same fit with one example per update and compare the paths
  - explain why SGD with a fixed learning rate ends near, not at, the least-squares line
  - judge what the SGD decks add to week 41
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/SGD in Linear Regression.pdf (intercept 0 and slope 1 start, SSE, derivatives for intercept and slope, step sizes, cost of gradient descent on 10,000 examples)"}
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/SGD.pdf (gradient descent review on the dosage network, cost on large data, stochastic gradient descent)"}
verified: false
---
# Stochastic gradient descent on a line

The two SGD decks repeat a lot of week 41: the weight-and-height line, the cost argument on 10,000 examples, and the SGD comparison table, including the "one sample per epoch" slip corrected in week 41, lesson 05. Their new part is the full two-parameter fit from a fixed start. This lesson runs that fit, then runs it stochastically, so you can see the difference rather than read about it.

## Batch gradient descent from intercept 0, slope 1

The data are the same three people as in week 41, lesson 02. The deck starts from intercept 0 and slope 1. The derivatives of the SSE at that point:

```text
dSSE/d(intercept) = Σ −2(height − predicted)          = −1.6
dSSE/d(slope)     = Σ −2(height − predicted)·weight   = −0.8
```

Both are negative, so both parameters go up at first. The deck computes these two numbers, and its slides have three slips on the way. The intercept-derivative slide still writes 0.64 for the slope, copied from week 41, although the slope is now free; the next slides use the slope correctly. One update slide writes "Old Intercept × Step Size" for "−". And the slope update is labelled "New Intercept = 1 − (−0.008) = 1.008". Despite its title, the deck never takes a stochastic step: every update uses all three people. With learning rate 0.01 the first step gives intercept 0.016 and slope 1.008. The slope then turns and falls: after 100 steps the line is 0.653 + 0.767·weight, and after 1,000 steps it is 0.949 + 0.641·weight, the least-squares line. Each step used all three examples.

## The same fit, one example at a time

SGD takes one person per update, in a new random order each epoch (NumPy `default_rng(0)`), three updates per epoch. With learning rate 0.01 and 3,000 epochs, the line ends at 0.936 + 0.641·weight. Over the last 100 epochs the intercept still moves with a standard deviation of 0.002 and the slope of 0.005: the line keeps jittering around the minimum, because each single-example gradient points somewhere slightly different.

With learning rate 0.05 the jitter is much larger: the slope wanders with a standard deviation of 0.09, and the last value, 0.570, is far from 0.641. The size of the jitter grows with the learning rate. That is why SGD in practice lowers the learning rate over time (week 41, lesson 06).

## The second deck

The SGD deck starts from the dosage network instead. It sums three terms for d loss/d w₁: 0, +0.043 and −0.805. Their sum is −0.76, but the slide prints 0.76; the sign matters, because it decides whether w₁ goes up or down. Its later formulas for SGD and mini-batch also mix the indices, for example a residual y₁ − p̂₅₀₀₀ that pairs one example's label with another's prediction. Each term in a gradient sum uses one example's label, prediction and input together.

## When SGD pays off

On three examples, SGD is pointless: computing all three gradients costs nothing. The benefit appears when n is large. Batch GD must touch all n examples before it can move at all; SGD and mini-batch move after every example or batch. The deck's arithmetic for 10,000 examples and 10 features (100,000 operations per batch step) is the argument, but remember that an SGD **epoch** costs the same 100,000 operations. The gain is more updates for the same work.

## Summary

- From (0, 1), the first derivatives are −1.6 and −0.8; batch GD reaches 0.949 + 0.641·weight.
- SGD updates after every example; with a fixed rate it ends near the minimum and keeps jittering.
- The jitter grows with the learning rate; decay the rate to settle.
- SGD gains when data are large: more updates per unit of work, not less work per epoch.
