---
id: w39-04-backpropagation
title: "Backpropagation: assigning the blame"
week: 39
order: 4
minutes: 40
objectives:
  - derive the output error δ = a − y for a sigmoid output with cross-entropy
  - propagate errors backwards with δ(l) = (Θ(l)ᵀ δ(l+1)) ⊙ g′(z(l))
  - turn errors into weight gradients and check them numerically
  - explain why backpropagation is efficient compared with perturbing each weight
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Neural Networks.pdf (cost function, forward propagation, backpropagation intuition, gradient computation, training via gradient descent with backprop)"}
verified: false
---
# Backpropagation: assigning the blame

The Neural Networks deck describes backpropagation in two ways. The intuition: each hidden node is "responsible" for some fraction of the error at the output, divided "according to the strength of the connection", and this "blame" is passed back layer by layer. The formulas: an error δ for every node, computed from the layer above. The text extraction of the formula slides is badly garbled, so this lesson rebuilds them cleanly for a network with one hidden layer.

## The network

```text
z1 = W1 x + b1      a1 = g(z1)          hidden layer, g = sigmoid
z2 = W2 a1 + b2     a2 = σ(z2)          output, one sigmoid unit
loss L = −[y log a2 + (1 − y) log(1 − a2)]
```

Forward propagation computes these from top to bottom and keeps every z and a: backpropagation needs them.

## The output error

Define the error of a unit as δ = ∂L/∂z, the derivative of the loss with respect to that unit's pre-activation. For a sigmoid output with cross-entropy, the derivative simplifies to

```text
δ2 = a2 − y
```

This is the same p − y that softmax with cross-entropy gave in week 38. Watch the sign on the deck's slides. They define δ as the derivative of cost(xᵢ) = yᵢ log h(xᵢ) + (1 − yᵢ) log(1 − h(xᵢ)), with no minus sign in front. The derivative of that expression is y − a. The deck's δ = a − y is the derivative of the loss, which is the negative of that expression. The σ′ factor from the chain rule cancels against the denominators of the log loss, which is one reason this loss is paired with this output.

## Passing the error back

A hidden unit j affects the loss only through z2, via the weight W2[j]. By the chain rule:

```text
δ1 = (W2ᵀ δ2) ⊙ g′(z1)
```

Read it as the deck's intuition made exact. The intuition slides write δ₂⁽³⁾ = Θ₁₂⁽³⁾ × δ₁⁽⁴⁾ without the g′ factor. The gradient-computation slide adds it as ".* g′(z⁽³⁾)". The deck's Θ⁽ˡ⁾ maps layer l to layer l+1, so its Θ⁽³⁾ᵀ δ⁽⁴⁾ is this lesson's W2ᵀ δ2. W2ᵀ δ2 sends each output error back along the connections, weighted by their strength. The element-wise product ⊙ with g′(z1) scales each unit's share by how sensitive it was: a saturated sigmoid unit (g′ near 0) receives almost no blame. That is where vanishing gradients (week 38) come from. For more layers, repeat the same step downwards.

## From errors to weight gradients

The weight W[i, j] connects input j to unit i, so its gradient is the unit's error times the input it received:

```text
∂L/∂W2 = δ2 a1ᵀ        ∂L/∂b2 = δ2
∂L/∂W1 = δ1 xᵀ         ∂L/∂b1 = δ1
```

For a batch, sum or average these over the examples. The deck's algorithm accumulates them in Δ, divides by n, adds the regularisation term, and takes a gradient step. Note its warning: initialise the weights randomly, not to 0 (lesson 02).

## Why it is efficient

There is a naive alternative: nudge each weight by a small h, rerun the forward pass, and see how the loss changes. That costs one forward pass per weight. For the 101,770-parameter network in lesson 05, that is 101,770 forward passes for one gradient.

Backpropagation gets all of them with one forward pass and one backward pass of similar cost, because every δ is reused by all the weights feeding that unit. This saving, from millions of passes to two, is what made training large networks possible. It is a special case of **reverse-mode automatic differentiation**, which PyTorch runs when you call `loss.backward()`.

The naive method is still useful, as a **gradient check**: compute a few gradients both ways and compare. The deck's gradient-checking slides use the same central difference, then say to turn the check off before training, because it is slow. If backpropagation code has a bug, the two disagree. The exercise does exactly this.

## Not convex

The deck notes that the cost J(Θ) of a neural network is not convex, so gradient descent finds a local optimum, "but tends to work well in practice". That is still the honest summary. In large networks, most local optima found by training turn out to be about equally good; poor results usually come from the data, the learning rate or the architecture rather than an unlucky optimum.

## Summary

- δ = ∂L/∂z for each unit; for sigmoid with cross-entropy, δ_out = a − y.
- Errors go back as δ(l) = (W(l+1)ᵀ δ(l+1)) ⊙ g′(z(l)).
- Weight gradient = error of the receiving unit × activation of the sending unit.
- One forward and one backward pass give every gradient; check them numerically.
