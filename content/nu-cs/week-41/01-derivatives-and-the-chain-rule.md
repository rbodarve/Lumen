---
id: w41-01-derivatives-and-the-chain-rule
title: Derivatives and the chain rule
week: 41
order: 1
minutes: 25
objectives:
  - read a derivative as the slope of the tangent line, and estimate one numerically
  - apply the eight derivative rules the deck lists
  - explain the chain rule as multiplying rates along a chain of dependencies
  - connect the chain rule to the backpropagation of weeks 39 and 40
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Pre-requisites on Backpropagation/Derivatives.pdf (what a derivative is, constant, constant multiple, power, sum, difference, product, quotient and chain rules)"}
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Pre-requisites on Backpropagation/The Chain Rule.pdf (blood pressure parabola and power rule; weight, height and shoe size chain)"}
verified: false
---
# Derivatives and the chain rule

Week 41 steps back to the prerequisites of backpropagation: derivatives, gradient descent and the chain rule. Weeks 39 and 40 already used all three. This lesson states them cleanly, so the later lessons can rely on them.

## What a derivative is

The derivatives deck calls a derivative a function that gives the slope, and starts from the flat line f(x) = 1, whose slope is 0. The chain rule deck adds the picture that matters for curves: the tangent line, the straight line that touches the curve at one point. The derivative at that point is the slope of the tangent: how fast the output changes per unit change of the input, right there.

One slide says "A straight line has a slope of 0". That holds only for a horizontal line. The line y = 2x is straight and has slope 2, as the chain rule deck's height line shows.

You can estimate it without any rules. Take a small step h each way and measure the rise:

```text
f′(x) ≈ (f(x + h) − f(x − h)) / 2h
```

This is the same central difference used to check gradients in week 40, lesson 02. The rules below give the exact answer.

## The rules

The deck lists eight rules. With c a constant and f, g functions of x:

| Rule | Derivative |
|---|---|
| Constant | (c)′ = 0 |
| Constant multiple | (c·f)′ = c·f′ |
| Power | (xⁿ)′ = n·xⁿ⁻¹ |
| Sum | (f + g)′ = f′ + g′ |
| Difference | (f − g)′ = f′ − g′ |
| Product | (f·g)′ = f′·g + f·g′ |
| Quotient | (f/g)′ = (f′·g − f·g′) / g² |
| Chain | (f(g(x)))′ = f′(g(x)) · g′(x) |

The power rule also covers roots, which the deck calls radical functions: √x = x^½, so its derivative is ½·x^−½. Together with the sum rule, it differentiates any polynomial term by term.

The deck's first chain-rule example, d/dx (5x + 3)⁴, writes "Let f(x) = [5x+3]⁴". That names the whole composite f. The rule needs the outer function alone, f(u) = u⁴, so that f′(g(x)) = 4(5x + 3)³. The deck's answer, 20(5x + 3)³, is right.

The chain rule deck's first example fits a parabola to blood pressure as a function of weight, with the equation blood pressure = weight². The power rule gives d(blood pressure)/d(weight) = 2·weight. The plotted curve is a sketch, not this equation: at weight 0.8 it shows about 0.3, but 0.8² = 0.64. The slope grows with weight: one extra kilogram matters more for a heavy person than a light one, under this model.

## The chain rule as a chain of rates

The deck's second example links three quantities. Weight predicts height, and height predicts shoe size, each with a straight line:

```text
weight ──(slope dH/dW)──▶ height ──(slope dS/dH)──▶ shoe size
```

How fast does shoe size change with weight? Each extra unit of weight adds dH/dW units of height, and each unit of height adds dS/dH of shoe size. So:

```text
dS/dW = dS/dH · dH/dW
```

The deck reads both slopes off its lines: dH/dW = 2 and dS/dH = 1/4. So one unit of weight adds 1/4 · 2 = 1/2 of a shoe size, the deck's final answer. That product is the whole chain rule. When the links are curves instead of lines, each slope is evaluated at the current point.

## Why backpropagation needs it

A neural network is a long chain: weight → weighted sum → activation → next weighted sum → … → loss. The slope of the loss with respect to one early weight is the product of the local slopes along that chain. Backpropagation (week 40) computes these products from the loss backwards, so it can reuse the shared part of each chain.

## Summary

- A derivative is the slope of the tangent line; a central difference estimates it.
- Eight rules: constant, constant multiple, power, sum, difference, product, quotient, chain.
- Chain rule: along a chain of dependencies, multiply the local slopes.
- Backpropagation is the chain rule applied to the chain from each weight to the loss.
