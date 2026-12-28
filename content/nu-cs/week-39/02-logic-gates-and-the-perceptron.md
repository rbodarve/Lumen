---
id: w39-02-logic-gates-and-the-perceptron
title: "Neurons as logic gates, and the perceptron"
week: 39
order: 2
minutes: 30
objectives:
  - choose weights that make one sigmoid unit compute AND, OR, NOT and NOR
  - explain why one unit cannot compute XOR or XNOR, and build them with a hidden layer
  - run the perceptron learning rule and state when it converges
  - explain why backpropagation updates weights even when the prediction is right
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Neural Networks.pdf (representing Boolean functions; combining representations to create non-linear functions; perceptron learning rule and convergence theorem; batch perceptron; backpropagation intuition)"}
verified: false
---
# Neurons as logic gates, and the perceptron

The Neural Networks deck shows a classic demonstration: a single sigmoid unit, with hand-picked weights, behaves like a logic gate. Combining gates in layers then gives a function no single unit can compute. This lesson works through the weights and connects them to the perceptron, the earliest learning rule for such units.

## One unit, one gate

A sigmoid unit outputs g(b + w₁x₁ + w₂x₂). With inputs 0 or 1 and large weights, g is close to 0 or 1, so the unit acts as a gate. The deck's AND unit uses b = −30 and w₁ = w₂ = +20:

| x₁ | x₂ | z = −30 + 20x₁ + 20x₂ | g(z) |
|---|---|---|---|
| 0 | 0 | −30 | ≈ 0 |
| 0 | 1 | −10 | ≈ 0 |
| 1 | 0 | −10 | ≈ 0 |
| 1 | 1 | +10 | ≈ 1 |

The bias sets the threshold: both inputs must be on to overcome −30. Lowering the bias to −10 gives OR: one input is enough. NOT uses b = +10, w = −20. "(NOT x₁) AND (NOT x₂)", also called NOR, uses b = +10 and both weights −20.

Geometrically, each unit draws one straight line across the input square and outputs 1 on one side. AND, OR and NOR can all be separated by one line.

## XOR needs a hidden layer

XOR outputs 1 when exactly one input is 1: (0,1) and (1,0) on one side, (0,0) and (1,1) on the other. No single straight line separates these pairs, so no single unit can compute XOR, whatever its weights. The same holds for XNOR, which outputs 1 when the inputs are equal.

The deck's fix combines gates in two layers. A hidden layer computes AND and NOR; an output OR unit combines them:

```text
h₁ = AND(x₁, x₂)        h₂ = NOR(x₁, x₂)        y = OR(h₁, h₂)
```

y is 1 when both inputs are 1 or both are 0. That is **XNOR**. The slide labels the network "XOR", but its own picture marks quadrants I and III as positive, where the two inputs agree, and the output unit is labelled "I or III". XOR is its negation; for example, change the output unit to NOR. Either way, the point stands: a hidden layer creates new features (h₁, h₂) in which the problem becomes linearly separable. That is the whole idea of deep learning in miniature.

## The perceptron learning rule

The deck also gives the **perceptron** rule, for a unit with a hard step output h(x) of 0 or 1:

- correct output: change nothing;
- output 0 but target 1: add the input vector to the weights;
- output 1 but target 0: subtract the input vector.

The **perceptron convergence theorem** says that if some set of weights classifies all training examples correctly (the data are linearly separable), the rule finds such weights in a finite number of updates. The deck credits the theorem to "Minicksy & Papert, 1969". The usual proof is Novikoff's, from 1962; Minsky and Papert's book is known for the limits below. On AND, starting from zero weights, it converges in a few passes (six, in the order 00, 01, 10, 11). On XOR it never stops updating, because no solution exists. The limits of single-layer perceptrons, set out in Minsky and Papert's 1969 book, contributed to a long drop in interest in neural networks, which the deck's "popularity diminished" slide alludes to.

## Backpropagation does not wait for mistakes

The deck introduces backpropagation as "similar to the perceptron learning algorithm": if the output is correct no changes are made; if there is an error, weights are adjusted. That is true of the perceptron, not of backpropagation with a smooth loss.

With a sigmoid output and cross-entropy loss, the gradient for an example is proportional to a − y. If the target is 1 and the output is 0.8, the prediction is "correct" after rounding, but a − y = −0.2, so the weights still move to make the output more confident. Only an exact match gives zero gradient. This is why training loss keeps falling after training accuracy reaches 100%.

## Starting weights

The deck's training algorithm says to initialise weights randomly, "NOT to 0". The reason is **symmetry**. If all weights in a layer start equal, every unit in that layer computes the same output and receives the same gradient, so they stay identical forever: a layer of 100 units behaves like one unit. Random initial weights break the symmetry.

## Summary

- One sigmoid unit with large weights is a logic gate; the bias sets the threshold.
- One unit draws one line, so it cannot compute XOR or XNOR.
- AND and NOR in a hidden layer, then OR, compute XNOR.
- The perceptron rule converges if and only if the data are linearly separable.
- Smooth losses update weights even on correct predictions; initial weights must differ.
