---
id: w38-05-activation-gradients
title: "Activation gradients: vanishing and dying"
week: 38
order: 5
minutes: 35
objectives:
  - derive the derivatives of sigmoid, tanh and ReLU
  - explain vanishing gradients from the bound σ'(z) ≤ 0.25
  - explain dead ReLU units and how leaky ReLU avoids them
  - check a derivative numerically with central differences
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Activation Functions.pdf (ReLU as the default for hidden layers; sigmoid sometimes in hidden layers; when to use tanh)"}
verified: false
---
# Activation gradients: vanishing and dying

The deck gives one rule of thumb: if unsure, use ReLU in hidden layers. It says sigmoid is "sometimes used in hidden layers". Its "When to use TanH?" slide only repeats the sigmoid slide (lesson 04). The reasons behind the rule are all about gradients. Training by backpropagation multiplies one derivative per layer, so the size of each activation's derivative decides whether the signal survives the trip back through a deep network.

## The three derivatives

Week 11 derived the sigmoid's derivative for logistic regression. It has a neat form in terms of the output itself:

```text
σ'(z) = σ(z) · (1 − σ(z))
```

The product of two numbers that sum to 1 is largest when both are 0.5. So σ'(z) is at most 0.25, reached at z = 0. For large |z| the sigmoid flattens out (it **saturates**) and its derivative approaches 0.

From the identity tanh(z) = 2σ(2z) − 1 in lesson 04:

```text
tanh'(z) = 1 − tanh(z)²
```

Its maximum is 1, at z = 0. Like sigmoid, it saturates for large |z|.

ReLU's derivative is a step:

```text
ReLU'(z) = 1 if z > 0,  0 if z < 0
```

At exactly z = 0 the derivative is undefined; libraries pick 0 by convention. It almost never matters, because z is rarely exactly 0.

## Vanishing gradients

In a network of L layers, the gradient reaching the first layer contains a product of L activation derivatives (mixed with weight factors). With sigmoid, each factor is at most 0.25. Ten layers give at most 0.25¹⁰, about 0.00000095. The early layers receive almost no gradient and barely learn. This is the **vanishing gradient** problem, and it held back deep networks for years.

Tanh is better, since its derivative can reach 1, but saturated units still give near-zero factors. ReLU's derivative is exactly 1 for every active unit, so the product along an active path does not shrink just because the network is deep. That, more than speed, is why ReLU became the default the deck recommends.

The weights also enter the product. Careful initialisation keeps the signal at a stable size from layer to layer: **He initialisation** for ReLU layers, **Xavier** (Glorot) for tanh. PyTorch's layers use a sensible default, and `torch.nn.init` offers both.

## Dead ReLUs

ReLU's flat side has its own failure. If a unit's pre-activation z is negative for every input in the training data, its output is always 0 and its derivative is always 0. No gradient reaches its weights, so they never change. The unit is **dead**, permanently. This can happen after a large update pushes the bias far negative, often from a learning rate that is too high.

**Leaky ReLU** gives the negative side a small slope instead of zero:

```text
LeakyReLU(z) = z if z > 0,  0.01·z otherwise
```

Its derivative is never zero, so a unit can always recover. Smooth variants such as GELU and SiLU also have a non-zero gradient for most negative inputs.

## So, when tanh?

The deck's answer, "the last layer for binary classification", is copied from the sigmoid slide. A fair answer: tanh is still the standard choice inside **recurrent** networks such as LSTMs and GRUs, where a bounded, zero-centred value suits the hidden state. It is also a reasonable output activation when the target lies in (−1, 1). For ordinary feed-forward hidden layers, ReLU or a relative is preferred.

## Checking derivatives numerically

Any derivative formula can be checked with a **central difference**:

```text
f'(z) ≈ (f(z + h) − f(z − h)) / (2h),   with h around 1e-5
```

The error of this estimate shrinks with h². Too small an h runs into floating-point rounding. Libraries use the same idea in gradient-checking tools, for example `torch.autograd.gradcheck`. Avoid checking ReLU exactly at 0, where the derivative does not exist.

## Summary

- σ' = σ(1 − σ) ≤ 0.25; tanh' = 1 − tanh² ≤ 1; ReLU' is 1 or 0.
- Multiplying many small derivatives makes early-layer gradients vanish.
- ReLU passes gradient 1 through active units; dead units pass none.
- Leaky ReLU and smooth variants keep a gradient on the negative side.
- Check derivative formulas with central differences.
