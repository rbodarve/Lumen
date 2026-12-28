---
id: w39-03-gradient-descent-on-one-weight
title: "Gradient descent on one weight"
week: 39
order: 3
minutes: 30
objectives:
  - reproduce the deck's one-weight training example step by step
  - show that the error shrinks by a constant factor each step, and compute it
  - find the largest learning rate for which the example still converges
  - separate the loss function, the gradient and the update rule
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Introduction to Neural Networks.pdf (backpropagation example: input 1.5, target 0.5, initial weight 0.8, squared error, weight table and loss curve)"}
verified: false
---
# Gradient descent on one weight

The first deck ends with the smallest possible network: one input, one weight, no bias, no activation. The input is x = 1.5, the target is y = 0.5, and the weight starts at w = 0.8. The deck shows a loss curve and a table of weights falling from 0.8 towards 0.3333. With one weight, every step of training can be done by hand, which makes this the right place to understand what the libraries do millions of times a second.

## The pieces

- **Prediction**: ŷ = w·x. At the start, ŷ = 0.8 × 1.5 = 1.2.
- **Loss**: squared error, C(w) = (ŷ − y)² = (1.5w − 0.5)². At the start, C = 0.7² = 0.49. The deck labels this "Mean Squared Error"; with one example, the mean is just the square.
- **Gradient**: the derivative of the loss with respect to the weight, by the chain rule: dC/dw = 2(ŷ − y)·x. At the start, 2 × 0.7 × 1.5 = 2.1.
- **Update**: w ← w − η·dC/dw, with learning rate η.

The deck writes the update as w′ = w − 0.1·(4.5w − 1.5), so η = 0.1, and 4.5w − 1.5 is the same gradient multiplied out. Then 0.8 − 0.1 × 2.1 = 0.59. The next steps give 0.4745, 0.410975, 0.37603625 and 0.3568199375, exactly as in the deck's table. (One column of the table prints 0.3760325, a dropped digit.)

The deck's loss plot is only a sketch. Its curve reads about 0.8 at w = 0 and 1.6 at w = 1, where C is 0.25 and 1. Its dots do not sit at the table's weights either. Trust the formula and the table, not the picture.

The loss is a parabola in w with its minimum where 1.5w = 0.5, at w = 1/3. That is the 0.3333 the table approaches.

## The error shrinks by a fixed factor

Write the distance from the optimum as e = w − 1/3. Then ŷ − y = 1.5w − 0.5 = 1.5e, and the update becomes

```text
e_new = e − η · 2 · 1.5e · 1.5 = (1 − 4.5η) · e
```

With η = 0.1 the factor is 0.55: each step removes 45% of the remaining distance. Check: 0.8 − 1/3 = 0.4667, and 0.59 − 1/3 = 0.2567 = 0.55 × 0.4667. After 20 steps the distance is 0.55²⁰ ≈ 0.0000064 of where it started.

This is the general picture for a quadratic loss. The factor is 1 − η·C″, where C″ = 2x² = 4.5 is the curvature of the loss.

## Too large a learning rate

The same formula says when training fails:

| η | factor 1 − 4.5η | behaviour |
|---|---|---|
| 0.1 | 0.55 | smooth convergence |
| 0.222 | 0 | one step to the optimum |
| 0.4 | −0.8 | overshoots, oscillates, converges |
| above 0.444 | below −1 | oscillates with growing size: diverges |

So the largest safe learning rate here is 2/C″ = 2/4.5 ≈ 0.444. With η = 0.45 the weight swings further each step; after 50 steps it is near 1.9 and still growing. With η = 0.5, it passes 30,000.

Real networks have millions of weights, and the curvature differs in every direction. The learning rate must suit the steepest direction, which then makes progress slow in the flat ones. That tension is why optimisers such as Adam, which scale each weight's step separately, are the default (lesson 06 sees this in the Celsius example).

## Loss, gradient, update: three separate choices

The deck runs these together as "backpropagation uses the loss to adjust the weights". Keeping them apart helps later:

- The **loss function** says what "wrong" means: squared error here, cross-entropy for classification.
- **Backpropagation** is only the method for computing the gradient efficiently in a network with many layers (lesson 04). In this one-weight example there is nothing to propagate; the chain rule has one link.
- The **optimiser** decides how to use the gradient: plain gradient descent here, Adam in the notebooks.

## Summary

- ŷ = wx, C = (ŷ − y)², dC/dw = 2(ŷ − y)x, w ← w − η·dC/dw.
- The deck's numbers come from η = 0.1; the weight approaches 1/3.
- For a quadratic loss the distance to the optimum shrinks by 1 − η·C″ each step.
- Training diverges when η exceeds 2/C″; here, about 0.444.
