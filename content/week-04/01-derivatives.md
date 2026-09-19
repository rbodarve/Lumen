---
id: w04-01-derivatives
title: "Derivatives, and computing them numerically"
week: 4
order: 1
minutes: 40
objectives:
  - read a derivative as a local rate of change and as the slope of the best local straight-line approximation
  - apply the core rules (power, sum, product, chain) to the functions ML uses
  - approximate derivatives numerically with finite differences, and know their pitfalls
  - check an analytic derivative against a numerical one (gradient checking)
sources:
  - {id: mml-book, scope: "5.1 Differentiation of Univariate Functions (difference quotient, Taylor series, rules)", page: 147}
  - {id: web-seeing-theory, scope: "Not needed this lesson; used in lesson 4"}
verified: false
---
# Derivatives, and computing them numerically

You know calculus, so this is a refresher with an engineer's slant. Every model you train in this
course learns by following derivatives: **training is optimisation, and optimisation runs on
derivatives**. This week turns that sentence into working code.

## What a derivative says

The derivative of $f$ at $x$ is the limit of the difference quotient:

$$f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h}$$

Two readings, both useful:

- **Rate of change**: how fast $f$ responds to a tiny nudge in $x$. If $f'(x) = 3$, nudging $x$ by 0.01
  changes $f$ by about 0.03.
- **Local linear approximation**: near $x$, $f(x + h) \approx f(x) + f'(x)\,h$. This first-order Taylor
  approximation is exactly what gradient descent trusts when it takes a small step (lesson 3).

The **sign** tells you which way is downhill: if $f'(x) > 0$, decreasing $x$ decreases $f$.
That single fact is the whole idea of gradient descent in one dimension.

## The rules you'll actually use

| Rule | Formula | Example |
|---|---|---|
| Power | $(x^n)' = n x^{n-1}$ | $(x^3)' = 3x^2$ |
| Sum | $(f + g)' = f' + g'$ | |
| Constant multiple | $(c f)' = c f'$ | |
| Product | $(fg)' = f'g + fg'$ | $(x e^x)' = e^x + x e^x$ |
| Chain | $(f(g(x)))' = f'(g(x))\, g'(x)$ | $(e^{2x})' = 2 e^{2x}$ |

And the functions that keep appearing in ML:

| $f(x)$ | $f'(x)$ | Where you'll meet it |
|---|---|---|
| $e^x$ | $e^x$ | softmax, probabilities |
| $\ln x$ | $1/x$ | log-likelihood, cross-entropy loss |
| $\sigma(x) = \frac{1}{1 + e^{-x}}$ | $\sigma(x)(1 - \sigma(x))$ | logistic regression, gates |
| $\max(0, x)$ (ReLU) | 0 for $x<0$, 1 for $x>0$ | neural network layers |
| $(y - x)^2$ | $-2(y - x)$ | squared-error loss |

The **chain rule** is the one that matters most. A neural network is a long composition of functions,
and backpropagation (next lesson) is the chain rule applied systematically.

## Numerical derivatives

A computer can't take limits, but it can use a small $h$. The **central difference** is much more
accurate than the one-sided version:

$$f'(x) \approx \frac{f(x + h) - f(x - h)}{2h}$$

```python
import numpy as np

def numerical_derivative(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)

numerical_derivative(np.sin, 0.0)      # ≈ 1.0   (cos 0)
numerical_derivative(lambda x: x ** 3, 2.0)   # ≈ 12.0
```

The one-sided error shrinks in proportion to $h$; the central difference's error shrinks in proportion
to $h^2$, because the second-order terms of the two Taylor expansions cancel.

**Don't make h too small.** Floating-point numbers have about 16 significant digits. With $h = 10^{-15}$,
$f(x + h) - f(x - h)$ subtracts two nearly equal numbers and most of the digits cancel away
("catastrophic cancellation"), so the result is noise. Values around $10^{-5}$ to $10^{-6}$ are a good
default for central differences in double precision. Exercise 3 lets you watch this happen.

## Gradient checking

Deep-learning frameworks compute derivatives exactly with automatic differentiation (week 6). Numerical
derivatives are still invaluable as a **test**: when you implement a derivative by hand, compare it
with the finite-difference version at a few random points. If they disagree beyond about $10^{-6}$ relative
error, the analytic one is almost certainly wrong. This technique, "gradient checking", has saved countless
hours of debugging.

```python
sigmoid = lambda x: 1 / (1 + np.exp(-x))
analytic = lambda x: sigmoid(x) * (1 - sigmoid(x))
x = 0.7
abs(analytic(x) - numerical_derivative(sigmoid, x))   # ~1e-12: they agree
```

## Summary

- $f'(x)$ is the local rate of change and the slope of the best linear approximation $f(x+h) \approx f(x) + f'(x)h$.
- The sign of $f'$ says which way is downhill: the core of gradient descent.
- Know the ML derivatives: $e^x$, $\ln x$, sigmoid $\sigma(1-\sigma)$, ReLU, squared error; the chain rule composes them.
- Central difference $\frac{f(x+h) - f(x-h)}{2h}$ with $h \approx 10^{-5}$; too-small $h$ gives rounding noise.
- Gradient checking compares hand-written derivatives with numerical ones.

**Read next:** Mathematics for Machine Learning section 5.1.
