---
id: w41-02-gradient-descent-on-a-line
title: Gradient descent on a line
week: 41
order: 2
minutes: 30
objectives:
  - derive the slope of the SSE with respect to the intercept and run gradient descent by hand
  - explain why steps shrink near the minimum, and correct the deck's account of it
  - apply the two stop rules, minimum step size and maximum number of steps
  - extend the method to intercept and slope together, which the deck promises but does not show
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Pre-requisites on Backpropagation/Gradient Descent.pdf (weight and height data, slope fixed at 0.64, SSE, derivative with respect to the intercept, learning rate, step size, stop rules)"}
verified: false
---
# Gradient descent on a line

The gradient descent deck fits a line to three people's weight and height. It fixes the slope at 0.64 and lets gradient descent find the intercept. Week 40 did the same with the dosage network's last bias, so this lesson moves quickly and spends its time on two corrections and on the part the deck leaves out.

## The setup

The deck's data points appear in its figures. The values (0.5, 1.4), (2.3, 1.9) and (2.9, 3.2), as (weight, height), reproduce every number it prints, so this lesson uses them. The line is height = intercept + 0.64·weight, and the loss is the sum of squared errors (SSE).

## The slope of the loss

Each term of the SSE is (observed − (intercept + 0.64·weight))². The chain rule gives the derivative of one term: 2·(observed − predicted)·(−1). Summing:

```text
dSSE/d(intercept) = Σ −2·(heightᵢ − (intercept + 0.64·weightᵢ))
```

The deck derives each of the three terms separately; the sum is the same.

## Steps

With learning rate 0.1 and intercept 0:

```text
step  intercept   slope of SSE   step size
1     0           −5.70          −0.570
2     0.570       −2.28          −0.228
3     0.799       −0.91          −0.091
...
6     0.941       −0.06          −0.006
```

After six steps the intercept is about 0.95, as the deck says. The step sizes shrink by the same factor each time, 0.4, because the SSE is a parabola in the intercept.

## Correction 1: why the steps shrink

The deck says gradient descent "only performs a few calculations" when it is far from the optimum and "increases the number of calculations" when it is close. That is not what happens. Every step costs the same: one pass over the data to compute the slope. What changes is the **size** of each step. Step size = learning rate × slope, and the slope of a smooth loss approaches zero near the minimum, so steps shrink by themselves. The learning rate stays fixed. The deck's later slides describe this correctly.

## Correction 2: stop rules are choices

The deck says that in practice the minimum step size is 0.001 or smaller and the maximum number of steps is 1,000 or greater. These are common defaults, not rules. A minimum step size depends on the scale of the parameter: 0.001 is tiny for a parameter near 1,000 and large for one near 0.0001. Here, with a tolerance of 0.001, the run stops after the eighth step, at 0.950.

## The part the deck promises

The deck's outline promises intercept and slope together, but its slides end after the intercept. The extension needs one more derivative:

```text
dSSE/d(slope) = Σ −2·(heightᵢ − predictedᵢ)·weightᵢ
```

Each step computes both derivatives at the current values, then updates both. On this data the result converges to intercept 0.949 and slope 0.641, the least-squares line. That 0.641 is close to the 0.64 the deck fixed, which is why the one-parameter fit worked so well.

## Summary

- dSSE/d(intercept) = Σ −2(observed − predicted).
- Steps shrink because the slope shrinks; each step costs the same.
- Stop on a small step or a step limit; choose both for the scale of the problem.
- Two parameters: compute both derivatives at the current point, then update both.
