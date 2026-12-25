---
id: w47-03-add-and-norm-and-positions
title: Add & Norm, and where positions come from
week: 47
order: 3
minutes: 30
objectives:
  - compute layer normalization for one token vector and contrast it with batch normalization
  - correct the deck's layer-normalization formula and its "each example" wording
  - explain why a residual connection keeps a gradient path through many layers
  - compare learned position embeddings with sinusoidal encodings
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Transformers.pdf (p.10 two sets of embeddings, for tokens and for positions, input = their sum, positions 0-3; p.19 feed-forward block: two linear layers with ReLU, 'take a moment to think'; p.20 residual connections: add a block's input to its output, ease gradient flow, allow stacking many layers, 'Add' in Add & Norm; p.21 layer normalization: (h_k − μ_k)/√σ_k · scale + bias, 'independently normalizes vector representation of each example in batch', improves convergence stability and sometimes quality)"}
verified: false
---
# Add & Norm, and where positions come from

Every attention block and every feed-forward block in the Transformer sits inside an "Add & Norm" box. This lesson takes the box apart, then returns to the deck's claim that positions are a second embedding.

## Norm: layer normalization

The deck's slide normalizes each token vector h_k with its own mean μ_k and spread, then applies a learned scale and bias:

LayerNorm(h) = (h − μ) / √(σ² + ε) · scale + bias

Here μ and σ² are the mean and variance of the d numbers in h, and ε is a small constant that prevents division by 0. For h = (1, 2, 3, 6): μ = 3, σ² = 3.5, and the result before scale and bias is (−1.069, −0.535, 0, 1.604). (Checked against PyTorch's `nn.LayerNorm`.)

Two corrections to the slide:

1. **The formula** divides by √σ_k. If σ_k is the standard deviation, the square root is wrong; if it is the variance, the symbol is unusual. Read it as dividing by the standard deviation, √(variance + ε).
2. **"Each example in batch".** In a Transformer, layer normalization acts on each **token** vector separately: each position of each sentence gets its own μ and σ. The slide's own picture shows this, with one box per h_k.

**Batch normalization**, common in CNNs, normalizes each **feature** across the batch instead. For the two rows (1, 10) and (3, 30), layer normalization gives (−1, 1) for each row, while batch normalization gives (−1, −1) and (1, 1): each column is centred over the batch. Sentences in a batch have different lengths and padding, so statistics across the batch are awkward. Layer normalization needs no batch at all, and it behaves the same in training and inference.

## Add: the residual connection

A **residual connection** adds a block's input to its output: y = x + F(x). Its derivative is ∂y/∂x = I + ∂F/∂x. Even if ∂F/∂x is tiny, the identity term passes the gradient through unchanged. Through a stack of layers, the gradient always has a direct path from the loss to the first layer. This is the fix for week 44's vanishing gradients, applied to depth instead of time.

The residual also shapes the computation: each layer adds an update to the token vector, instead of replacing it. Week 46's notebook writes the whole box as LayerNorm(x + Dropout(F(x))).

## The feed-forward block

Between the attention blocks, each layer runs two linear layers with a ReLU, separately for each position. The deck's summary: attention "looks at other tokens and gathers information"; the feed-forward block "takes a moment to think". In the base model the hidden layer is 4 times wider than d_model (2,048 vs 512), so it holds about two thirds of each encoder layer's parameters.

## Positions: learned or fixed?

The deck shows the input as the sum of two embeddings: one for the token, one for its position (0, 1, 2, 3). That is a **learned** position embedding: a table with one trainable row per position, max_len × d parameters (512 × 768 = 393,216 for BERT's sizes). The original paper used **fixed** sinusoids (week 46, lesson 2), with no parameters. It reports that the two gave nearly identical results, and it chose sinusoids because they might extend to sentences longer than any seen in training. A learned table has no row for position max_len or beyond.

## Summary

- LayerNorm normalizes each token vector by its own mean and standard deviation, then scales and shifts.
- The deck's √σ should be the standard deviation; and it acts per token, not per example.
- Residual: y = x + F(x), so ∂y/∂x = I + ∂F/∂x keeps a direct gradient path.
- Positions: learned table (max_len × d parameters) or fixed sinusoids (none); the paper found them nearly equal.
