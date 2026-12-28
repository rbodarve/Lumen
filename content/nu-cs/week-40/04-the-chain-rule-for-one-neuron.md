---
id: w40-04-the-chain-rule-for-one-neuron
title: The chain rule for one neuron, and what backpropagation is
week: 40
order: 4
minutes: 25
objectives:
  - write ∂C/∂w for one sigmoid neuron as a product of three local derivatives
  - average per-example gradients over a training set
  - separate backpropagation (computing gradients) from gradient descent (using them)
  - sharpen the deck's definition of backpropagation
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/Backpropagation (old).pdf (definition, forward pass and backpropagation diagrams, chain rule, sensitivity of the cost, averaging over examples, iterating the chain rule, one-weight example)"}
verified: false
---
# The chain rule for one neuron, and what backpropagation is

The older backpropagation deck takes a more general route than the dosage example. It asks how sensitive the cost is to one weight, writes that with the chain rule, and then iterates the rule layer by layer. Its closing one-weight example is the same as week 39, lesson 03, including the same typo in its table (0.3760325 for 0.37603625).

## One neuron, one example

Take the last neuron of a network. Its weighted input is z = w·a_prev + b, its output is a = σ(z), and the cost for one example is C₀ = (a − y)². The cost depends on w only through z and a:

```text
w ──▶ z ──▶ a ──▶ C₀

∂C₀/∂w = ∂z/∂w · ∂a/∂z · ∂C₀/∂a
       = a_prev · σ′(z) · 2(a − y)
```

The deck writes the middle factor as ∂a₃/∂z₃ = σ(z₃), and so its result as a₂ × σ(z₃) × 2(a₃ − y). The prime is missing. The derivative of a = σ(z) is σ′(z) = σ(z)(1 − σ(z)), not σ(z) itself.

Each factor has a meaning:

- **2(a − y)**: how wrong the output is, and in which direction.
- **σ′(z)**: how much the neuron responds at its current input. It is at most 0.25 and near 0 when the neuron is saturated.
- **a_prev**: how active the incoming signal is. A weight on a silent input cannot be blamed.

For the bias the first factor is 1 instead of a_prev. For the previous activation, ∂z/∂a_prev = w: that is the path along which the blame flows one layer back. Repeating this for every layer is what the deck calls iterating the chain rule.

## Many examples

The deck notes that this gradient is for one training example only. The cost of the whole set is the mean, C = (1/n) Σ C_k, and the derivative of a mean is the mean of the derivatives. So compute ∂C_k/∂w for each example and average. In practice the average is over a mini-batch rather than the full set, a topic for later weeks.

## What backpropagation is, exactly

The deck gives two definitions. The first calls backpropagation "the process of adjusting the weights of a neural network by analyzing the error rate from the previous iteration". The second says it "computes the gradients of a loss function with respect to the weights", which an optimiser such as gradient descent then uses. The second is the precise one. Three corrections to the first:

- Backpropagation adjusts nothing. It computes gradients. The **optimiser** adjusts the weights. Swapping gradient descent for Adam changes the update, not backpropagation.
- It uses the error of the **current** forward pass, at the current weights, not of a previous iteration.
- "Error rate" usually means the fraction of wrong predictions, which has no useful gradient. Backpropagation differentiates a smooth **loss**.

So one training step has two parts: backpropagation answers "which way is downhill for each parameter?", and the optimiser decides how far to step.

## Summary

- ∂C₀/∂w = a_prev · σ′(z) · 2(a − y): input activity × neuron sensitivity × output error.
- ∂z/∂a_prev = w carries the blame one layer back; repeat for each layer.
- The gradient over a set is the mean of per-example gradients.
- Backpropagation computes gradients of a loss; the optimiser changes the weights.
