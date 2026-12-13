---
id: w03-05-derivatives-chain-rule
title: "Derivatives, e and the chain rule"
week: 3
order: 5
minutes: 50
objectives:
  - explain a derivative as the slope that remains when the step shrinks to zero
  - use the basic rules, the product rule and the chain rule
  - say what is special about the number e
  - check a derivative with a computer, with a step size that works
sources:
  - {id: dlai-slides-math, scope: "C2_W1.pdf p. 56-115 (slope and derivative), p. 568-598 (the number e), p. 779-863 (product rule and chain rule)"}
verified: false
---
# Derivatives, e and the chain rule

Training a model means: change the weights a little, and see whether the error goes up or down. The derivative answers that
question without trying. This lesson covers the few rules that you need for it. The last one, the chain rule, is how neural
networks learn.

## From average speed to speed at one moment

A ball rolls down a slope. After $t$ seconds it has rolled $x(t) = 2t^2$ metres. How fast does it roll at $t = 2$?

Speed is distance divided by time, so you need two moments. Take $t = 2$ and a later moment, and let the gap $\Delta t$ shrink:

| Gap (s) | Average speed (m/s) |
|---|---|
| 1 | 10 |
| 0.1 | 8.2 |
| 0.01 | 8.02 |
| 0.001 | 8.002 |

The numbers settle at 8. This limit is the **derivative** of $x$ at $t = 2$. In a graph, each average speed is the slope of a line
through two points of the curve. When the points move together, the line becomes the **tangent**, which only touches the curve.

Two ways to write it mean the same: $x'(2) = 8$ and $\frac{dx}{dt} = 8$ at $t = 2$.

Read a derivative as an exchange rate: near $t = 2$, a small extra time $\Delta t$ adds about $8 \cdot \Delta t$ metres.

- Positive: the function rises when the input grows.
- Negative: it falls.
- Zero: it is flat at this point. Lesson 6 looks for such points.

## Rules that replace the table

| Function | Derivative | Example |
|---|---|---|
| a constant | 0 | 7 → 0 |
| $x^n$ | $n x^{n-1}$ | $x^3$ → $3x^2$ |
| $c \cdot f$ | $c \cdot f'$ | $2t^2$ → $4t$ |
| $f + g$ | $f' + g'$ | $x^2 + 5x$ → $2x + 5$ |
| $\ln x$ | $1/x$ | at 4 → 0.25 |
| $e^x$ | $e^x$ | at 0 → 1 |

The third row confirms the ball: the derivative $4t$ at $t = 2$ is 8.

## Why e is special

The number $e \approx 2.71828$ looks random, but $e^x$ has a special property: **it is its own derivative**. No other base does
this. At every point, the slope of $e^x$ equals its height. At $x = 1$ the height is 2.718. The average slopes over a shrinking gap
are:

| Gap | Average slope of $e^x$ at 1 |
|---|---|
| 1 | 4.6708 |
| 0.1 | 2.8588 |
| 0.01 | 2.7319 |
| 0.001 | 2.7196 |

For another base you get an extra factor: the derivative of $2^x$ is about $0.693 \cdot 2^x$. With $e$ that factor is 1. So formulas
that contain $e$ stay short, and you meet $e$ in softmax, in the sigmoid function and in many probability formulas.

## The product rule

If two functions are multiplied, each one gets its turn to change while the other one waits:

$$(f \cdot g)' = f' \cdot g + f \cdot g'$$

Example: $t^2 e^t$ has the derivative $2t \cdot e^t + t^2 \cdot e^t$. At $t = 1$ that is $3e \approx 8.155$.

A common mistake is to multiply the two derivatives. That would give $2t \cdot e^t$, which is 5.437 at $t = 1$.

## The chain rule: multiply the rates

You walk up a mountain. You gain 0.4 km of height per hour. The air gets 6.5 °C colder per km of height. How fast does it get
colder for you?

$$\frac{dT}{dt} = \frac{dT}{dh} \cdot \frac{dh}{dt} = -6.5 \cdot 0.4 = -2.6$$

So it gets 2.6 °C colder every hour. Time changes the height, and the height changes the temperature. **Rates along a chain
multiply.** For nested functions, work from the outside to the inside:

$$\frac{d}{dx} f(g(x)) = f'(g(x)) \cdot g'(x)$$

Example: $(3x + 1)^2$. The outer function is "square", with the derivative 2 · (inside). The inner function is $3x + 1$, with the
derivative 3. Together: $2(3x + 1) \cdot 3 = 6(3x + 1)$.

Note where $f'$ is evaluated: at $g(x)$, the inner result, not at $x$.

## The chain in a neural network

The **sigmoid** function $\sigma(z) = 1/(1 + e^{-z})$ turns any number into a value between 0 and 1. With the rules above you can
show that its derivative is short:

$$\sigma'(z) = \sigma(z)\,(1 - \sigma(z))$$

At $z = 0$ it is $0.5 \cdot 0.5 = 0.25$, and it is never larger. At $z = 6$ it is only 0.0025.

A deep network is a long chain of functions, so its derivative is a long product. Multiply ten factors of at most 0.25, and less
than 0.000001 is left. Unless large weights make up for it, the first layers hardly learn. This is the **vanishing gradient**
problem, and it is one reason why deep networks use other functions between the layers, such as ReLU.

## Check a derivative with a computer

You can test a formula with numerical slopes. The **central difference** steps to both sides:

$$f'(x) \approx \frac{f(x + h) - f(x - h)}{2h}$$

For $t^2 e^t$ at $t = 1$ the true value is 8.154845.

| h | One side: (f(x+h) − f(x)) / h | Central difference |
|---|---|---|
| 0.1 | 9.1676 | 8.2138 |
| 0.001 | 8.16437 | 8.154851 |
| 0.00001 | 8.1549406 | 8.1548455 |
| 10⁻¹⁵ | 9.3 | 8.7 |
| 10⁻¹⁶ | 0.0 | 2.2 |

The table shows two things. The central difference is much more accurate for the same $h$. And **smaller is not always better**: a
computer keeps only about 16 digits, so with a tiny $h$ the two function values are almost equal, and their difference is mostly
rounding noise. A step near 0.00001 is a good default.

This check costs two function calls for every weight. A network with a million weights would need two million. The chain rule gives
all the derivatives in one backward pass. That is **backpropagation**, and week 5 continues with it.

## Summary

- Derivative = the limit of the average slope = the exchange rate for a small change.
- Product rule: f'g + fg'. Chain rule: outer derivative at the inner value, times inner derivative.
- eˣ is its own derivative.
- Check formulas with a central difference and h ≈ 10⁻⁵.
