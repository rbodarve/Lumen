---
id: w40-02-derivatives-for-all-seven-parameters
title: Derivatives for all seven parameters
week: 40
order: 2
minutes: 30
objectives:
  - write the chain of derivatives from the loss to every weight and bias of the dosage network
  - use the fact that the derivative of softplus is the sigmoid
  - see which factors the parameters share, and why that makes backpropagation cheap
  - check analytic gradients against finite differences
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/Backpropagation on all parameters.pdf (chain rule for every parameter, natural log and exponential rules, softplus derivative)"}
verified: false
---
# Derivatives for all seven parameters

The second deck repeats the one-bias example, then derives a slope for every parameter. Its slides show the derivation as pictures of equations; this lesson writes it out and checks it numerically.

## Names along the path

For one input x, the network computes, in order:

```text
z1 = w1·x + b1     h1 = softplus(z1)
z2 = w2·x + b2     h2 = softplus(z2)
ŷ  = w3·h1 + w4·h2 + b3
SSR = Σ (y − ŷ)²
```

Every slope starts with the same factor, the one from lesson 01:

```text
dSSR/dŷ = −2(y − ŷ)        (one value per example)
```

## The output layer: w3, w4, b3

These parameters touch ŷ directly:

```text
dŷ/dw3 = h1     dŷ/dw4 = h2     dŷ/db3 = 1
```

So dSSR/dw3 = Σ −2(y − ŷ)·h1. A weight's slope is the error times the activation that feeds it: a hidden unit that is nearly off (h ≈ 0) gives its outgoing weight almost no gradient.

## The hidden layer: w1, b1, w2, b2

These are two links further back. For w1 the chain is:

```text
dSSR/dw1 = Σ  dSSR/dŷ · dŷ/dh1 · dh1/dz1 · dz1/dw1
         = Σ  −2(y − ŷ) ·  w3   · σ(z1)   ·   x
```

The deck reaches dh1/dz1 with the rules for the natural log and the exponential: the derivative of log(1 + eᶻ) is eᶻ/(1 + eᶻ). That fraction is the sigmoid σ(z). So softplus's slope is the sigmoid, always between 0 and 1. The deck's middle step has a slip: it writes 1/(1 + eᶻ) × (1 + eᶻ), which equals 1. The chain rule multiplies by the derivative of the inside, eᶻ, not by the inside itself. The deck's final answer, eᶻ/(1 + eᶻ), is still right.

For the bias b1, the last factor dz1/db1 is 1 instead of x. The second unit's w2 and b2 follow the same pattern with w4 and z2.

## Shared work

Look at which factors repeat. The error −2(y − ŷ) appears in all seven slopes. The product −2(y − ŷ)·w3·σ(z1) appears in both dSSR/dw1 and dSSR/db1. Backpropagation computes each shared product once, from the output backwards, and reuses it. That is the "propagation" in the name, and it is why one backward pass costs about as much as one forward pass, however many parameters there are.

The deck says that backpropagation "starts with the last parameter and works backwards". The order is about this reuse. The slopes themselves are all evaluated at the same current parameter values, and the update changes all parameters together afterwards (lesson 03).

## Checking the algebra

Hand-derived gradients are easy to get wrong by one factor. A finite-difference check catches that: nudge one parameter by ±ε, recompute the loss, and divide the change by 2ε. At the lesson 01 parameters (with b3 = 0) the analytic and numeric slopes agree to about 10⁻⁹:

```text
parameter   w1     b1     w2    b2     w3      w4     b3
slope       7.34   10.35  1.99  11.03  −16.11  −6.95  −15.66
```

Do this check once whenever you write gradients by hand. Frameworks compute them for you (lesson 06), but the check is still the way to test a custom layer.

## Summary

- Every slope begins with dSSR/dŷ = −2(y − ŷ).
- Output weights: error × the hidden activation. Output bias: error × 1.
- Hidden weights: error × outgoing weight × σ(z) × x; hidden biases end in × 1.
- Softplus's derivative is the sigmoid.
- Shared factors are computed once, backwards; that reuse is what makes backpropagation cheap.
- Check hand-written gradients with central finite differences.
