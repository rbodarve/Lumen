---
id: w40-05-a-worked-example-with-two-outputs
title: A worked example with two outputs
week: 40
order: 5
minutes: 30
objectives:
  - reproduce the forward pass of the deck's 3-2-2 sigmoid network
  - find the slip in the deck's second output and judge whether it matters
  - complete the backward pass the deck leaves out, with output and hidden deltas
  - explain why the hidden gradients come out a hundred times smaller
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/Backpropagation Example.pdf (weight table, inputs 10, 30, 20, hidden and output weighted sums and outputs, targets)"}
verified: false
---
# A worked example with two outputs

The backpropagation example deck fills in a forward pass step by step and then stops at a slide titled "Chain Rule". This lesson checks the forward pass, finds one slip, and finishes the backward pass.

## The network

Three inputs, two hidden units, two output units, all sigmoid, no biases. The inputs are 10, 30 and 20. The deck lists ten weights; matching them to its weighted sums gives this layout:

```text
             input 10   input 30   input 20
hidden 1:      0.2        −0.1        0.4
hidden 2:      0.7        −1.2        1.2

             hidden 1   hidden 2
output 1:      1.1         0.1
output 2:      3.1         1.7
```

The targets in the deck's figure are 0.00 and 1.00. This lesson takes output 1's target as 0 and output 2's as 1, and uses the cost E = Σ(a − t)².

## Forward pass

```text
hidden 1:  0.2·10 − 0.1·30 + 0.4·20 =  7   →  σ = 0.999
hidden 2:  0.7·10 − 1.2·30 + 1.2·20 = −5   →  σ = 0.0067
output 1:  1.1·0.999 + 0.1·0.0067   = 1.0997 → σ = 0.750
output 2:  3.1·0.999 + 1.7·0.0067   = 3.1086 → σ = 0.957
```

The deck prints 3.1047 for output 2's weighted sum. Its own expression on the slide is 3.1 × 0.999 + 1.7 × 0.0067, which equals 3.1083 (3.1086 with unrounded hidden outputs). The weights are right; the addition is off by 0.004. Because the error is so small, the sigmoid output is still 0.957 at three decimals. (Output 1's printed 1.0996 is fine: it is 1.0997 rounded from 0.999 and 0.0067.) It is a good reminder to recompute a hand example from the weight table, not from the previous slide.

## Backward pass

**Output deltas.** For each output unit, δ = ∂E/∂z = 2(a − t) · a(1 − a):

```text
δ_out1 = 2(0.750 − 0) · 0.750 · 0.250  =  0.281
δ_out2 = 2(0.957 − 1) · 0.957 · 0.043  = −0.0035
```

Output 1 is badly wrong (0.75 for a target of 0), so it gets most of the blame.

**Output weight gradients.** ∂E/∂w = δ of the receiving unit × output of the sending unit. For example, the weight 1.1 from hidden 1 to output 1 gets 0.281 · 0.999 = 0.281. The weight 0.1 from hidden 2 gets 0.281 · 0.0067 = 0.0019.

**Hidden deltas.** Send the output deltas back along the weights, then multiply by each hidden unit's own slope:

```text
δ_hid1 = (1.1·0.281 + 3.1·(−0.0035)) · σ′(7)   = 0.298 · 0.00091 = 0.00027
δ_hid2 = (0.1·0.281 + 1.7·(−0.0035)) · σ′(−5)  = 0.022 · 0.0066  = 0.00015
```

**Hidden weight gradients.** δ of the hidden unit × the input. The weight on input 30 into hidden 1 gets 0.00027 · 30 = 0.0081, and the other input-to-hidden gradients are of similar size, between 0.0015 and 0.0081.

## Why the hidden gradients are so small

The output weights get gradients up to 0.28. The hidden weights get under 0.01. The reason is σ′ at the hidden units: σ′(7) ≈ 0.0009 and σ′(−5) ≈ 0.0066. Both hidden units are saturated, so almost no blame passes through them, and gradient descent will barely change the first layer.

The saturation comes from the inputs. Values like 10, 30 and 20 with weights near 1 give weighted sums far from 0. Scaling the inputs to a range like 0–1, or to mean 0 and standard deviation 1, keeps the sums near the sigmoid's steep middle. This is the same lesson as the Celsius model (week 39, lesson 06), seen from the gradient side.

## Summary

- Forward: hidden sums 7 and −5, outputs 0.750 and 0.957.
- The deck's 3.1047 is an addition slip (its own expression gives 3.1083); the effect is negligible here.
- Output δ = 2(a − t)·a(1 − a); weight gradient = δ_receiver × a_sender.
- Hidden δ = (Wᵀ δ_out) ⊙ σ′(z_hidden).
- Saturated hidden units pass almost no gradient; scale the inputs.
