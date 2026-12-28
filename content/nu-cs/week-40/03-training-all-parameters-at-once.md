---
id: w40-03-training-all-parameters-at-once
title: Training all parameters at once
week: 40
order: 3
minutes: 30
objectives:
  - "describe one full training step: forward pass, all slopes, all step sizes, simultaneous update"
  - explain why weights start random and why biases may start at zero
  - see that the same network and data can end in a good fit or a stuck one, depending on the start
  - judge what a perfect fit on three points does and does not show
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/Backpropagation on all parameters.pdf (random initialisation, forward pass on all inputs, derivatives, step sizes, update all parameters, repeat)"}
verified: false
---
# Training all parameters at once

The end of the second deck puts the pieces together. It starts from random weights, gets predictions 0.68, 0.85 and 1.19, computes all slopes, updates all parameters and repeats "until the predictions no longer improve". This lesson runs that loop and looks at what can go wrong.

## One training step

```text
1. forward pass on all examples  →  ŷ, and the hidden values z, h
2. all seven slopes (lesson 02)  →  g
3. step sizes                    →  lr · g
4. update every parameter        →  p ← p − lr · g
```

Step 4 updates all parameters **together**, using slopes computed at the old values. Updating b3 first and then computing w3's slope with the new b3 would be a different algorithm (coordinate descent). Repeating these four steps over the full dataset is full-batch gradient descent.

The deck's own example can be checked. Its starting values are w1 = 2.74, b1 = 0, w2 = −1.13, b2 = 0, w3 = 0.36, w4 = 0.63, b3 = 0. They give predictions 0.686, 0.858 and 1.185, which the deck prints as 0.68, 0.85 and 1.19 (the first two cut off rather than rounded). They also give its seven slopes, 0.76 to 7.14. The next slide repeats the network with w3 and w4 as −0.36 and −0.63. Those signs are a slip: the negative values would give negative predictions. The updated network matches a learning rate of 0.1, except for two signs: b2 should be −0.07 (the deck shows 0.07) and w4 should be +0.48 (the deck shows −0.48).

## Where to start

The deck sets the weights to random values and the biases to zero. The weights must differ: if both hidden units start identical, their slopes are identical, and they stay twins forever (week 39, lesson 02). Biases do not need randomness, because the random weights already make the units different.

The usual random draw is from a normal distribution scaled to the layer size; frameworks do this by default (Xavier or He initialisation). With one input and two hidden units, a plain standard normal is fine.

## The same loop, different endings

Train the dosage network from 8 different random starts, each with learning rate 0.05 and 5,000 full-batch steps. (The starts here are NumPy's `default_rng(seed)` for seeds 0 to 7: standard-normal weights, zero biases.) Four starts reach an SSR below 0.001: the network passes through all three points. The other four stall: one at SSR 0.085, and three at 0.667. That last value is the SSR of predicting the mean, 1/3, for every dose: the network has become a constant. The predictions of all four stopped improving, so the deck's stop rule would also stop them, at a poor fit.

Stalls like these happen because the loss of a network is not convex. A start can lead into a flat region or a local minimum, for example one where a hidden unit sits in its flat part for every input and so gets almost no slope. With a larger learning rate (0.1) the set of stuck starts changes. Seed 1 now reaches a perfect fit, but three of the four good starts stall, so only two of the eight succeed. Common fixes are more starts, a better initialisation scale, momentum or Adam, and more data.

## What a perfect fit shows

A good run reaches SSR ≈ 0 on three examples with seven parameters. That shows the optimiser works. It does not show the network learned the dose response: seven parameters can fit three points in many different ways. Predictions at dose 0.25 or 0.75 depend on where the softplus bends happened to land. In the experiment above, the four good runs predict between 0.82 and 1.02 at dose 0.25. To learn the curve you need more doses, and a held-out set to check the result (week 39, lesson 05).

## Summary

- A step: forward pass, all slopes at the current values, then update all parameters together.
- Random weights break symmetry; zero biases are fine.
- Non-convex loss: some random starts stall at a poor fit; try several starts or a better optimiser.
- A perfect fit on 3 points with 7 parameters proves the optimiser, not the model.
