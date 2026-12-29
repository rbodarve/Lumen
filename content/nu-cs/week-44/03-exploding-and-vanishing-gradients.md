---
id: w44-03-exploding-and-vanishing-gradients
title: Exploding and vanishing gradients in RNNs
week: 44
order: 3
minutes: 30
objectives:
  - derive why an early input's gradient scales like the feedback weight to the power of the distance
  - compute the effect of tanh's derivative on that product
  - apply gradient clipping by norm and say which problem it solves
  - explain why vanishing gradients stop an RNN from learning long-range dependencies
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Recurrent Neural Networks (new).pdf (why RNNs are not used often, feedback weight 2 amplifies the first input 8 times over 3 unrolls, 50 days, exploding gradient; weight 0.5, vanishing gradient; large steps vs steps too small)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Recurrent Neural Networks.pdf (words that affect each other can be far apart: bicycle and biking, tent and camping)"}
verified: false
---
# Exploding and vanishing gradients in RNNs

The new RNN deck ends with the main weakness of plain RNNs. Every unrolled step multiplies by the same feedback weight. With a weight of 2, the first input is amplified 8 times in the deck's figure: four copies of the cell, joined by three ×2 links, give 2³. The deck then writes 2⁵⁰ for 50 days of stock data. By its own figure, 50 days have 49 links, so the factor is 2⁴⁹ ≈ 5.6 × 10¹⁴. With a weight of 0.5, it shrinks to 0.5⁴⁹ ≈ 1.8 × 10⁻¹⁵. The off-by-one does not change the point: the factor grows or shrinks exponentially with the length.

## Where the power comes from

Take a one-unit linear RNN: h(t) = w·h(t−1) + x(t). Then

```text
h(T) = x(T) + w·x(T−1) + w²·x(T−2) + … + w^(T−1)·x(1)
```

so ∂h(T)/∂x(1) = w^(T−1). The gradient of the loss with respect to anything that happened early contains this power. The same factor appears for the weights: the gradient for W_h adds up one term per step, and the term from step 1 carries w^(T−1).

- |w| > 1: the early terms explode. One update can throw the weights far away, and the loss becomes NaN.
- |w| < 1: the early terms vanish. The total gradient is made of the recent steps only.

With a tanh activation, each step also multiplies by tanh′ = 1 − h², which is at most 1:

```text
∂h(T)/∂x(1) = (1 − h(1)²) · Π from t = 2 to T of w·(1 − h(t)²)
```

A saturated unit, with h near ±1, multiplies by nearly 0. So in practice vanishing is the more common problem. For a vector state, w becomes the matrix W_h, and its largest singular values play the role of |w|.

## What vanishing costs

The deck says a small gradient makes "steps that are too small". The real cost is worse. The older deck's examples need long-range links: "My mom gave me a ___ on my birthday because she knew that I wanted to go biking with my friends." The gap ("bicycle") depends on "biking", which comes 12 words *after* it. A left-to-right RNN cannot use "biking" to fill the gap at all. A bidirectional RNN (week 43) reads it in its backward pass, and the gradient that links the two words crosses those 12 steps. With w = 0.5, they scale it by 0.5¹² ≈ 0.0002, while the gradient from the neighbouring words is barely scaled. The model learns the short links and effectively never sees the long one. Training longer does not fix this, because the long-range signal is buried under the short-range signal.

## The fixes

| Problem | Fix |
|---|---|
| Exploding | **Gradient clipping**: if the gradient norm is above a threshold c, rescale it to norm c. In Keras: `Adam(learning_rate=…, clipnorm=1.0)`. |
| Vanishing | **Gated cells** (LSTM, GRU): the additive cell path of week 43 passes gradients through when the forget gate is near 1. |
| Both, partly | Initialise W_h as an orthogonal matrix (Keras's default for `recurrent_initializer`), so its singular values start at 1. Shorter sequences or truncated backpropagation through time limit the depth. |

Clipping keeps the gradient's direction and only shortens it. It cannot create a gradient that has vanished.

## Summary

- An early input's gradient carries the feedback weight to the power of its distance.
- tanh′ ≤ 1 adds more shrinking, so vanishing is the common case.
- Vanishing does not just slow training; it hides long-range dependencies.
- Clip gradients against explosion; use LSTM or GRU against vanishing.
