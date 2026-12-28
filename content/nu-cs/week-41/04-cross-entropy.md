---
id: w41-04-cross-entropy
title: Cross entropy for several outputs
week: 41
order: 4
minutes: 25
objectives:
  - compute cross entropy from softmax probabilities, one example at a time and in total
  - explain why cross entropy uses only the probability of the true class
  - compare cross entropy with squared error for a confident wrong prediction
  - use the gradient p − y and compute the loss stably from logits
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/Cross Entropy.pdf (single output with SSR, several outputs with SoftMax, cross entropy per example, total cross entropy for dog, cat and rabbit examples)"}
verified: false
---
# Cross entropy for several outputs

So far the loss has been the sum of squared residuals, which suits one numeric output. The cross entropy deck moves to classification: several outputs, a softmax that turns them into probabilities, and a loss built for probabilities.

## The deck's example

A network reads tail length and ear length and scores three classes: dog, cat, rabbit. Softmax turns the three scores into probabilities that sum to 1 (week 38, lesson 06). For each training example, cross entropy looks only at the probability given to the **true** class:

```text
cross entropy = −log(p_true)
```

The deck's three examples:

| Tail | Ear | True class | p_true | −log p_true |
|---|---|---|---|---|
| 0.04 | 0.42 | Dog | 0.57 | 0.56 |
| 0.50 | 0.37 | Cat | 0.52 | 0.65 |
| 1.00 | 0.54 | Rabbit | 0.58 | 0.54 |

The total is the sum. The deck prints 1.75, the sum of its rounded per-example values. From its two-decimal probabilities the sum is 1.76. From the network's unrounded outputs it is 1.77. The log is the natural log.

Unlike the activation deck's softmax example, these scores follow from the drawn weights. The two ReLU units compute z₁ = −2.5·tail + 0.6·ear + 1.6 and z₂ = −1.5·tail + 0.4·ear + 0.7. The outputs are dog = −0.1·z₁ + 1.5·z₂, cat = 2.4·z₁ − 5.2·z₂ and rabbit = −2.2·z₁ + 3.7·z₂ + 1. For the cat example (0.50, 0.37) this gives 0.09, 0.86 and 0.10, as the deck prints. The deck's opening slides show the same input with the scores 1.43, −0.4 and 0.23, copied from the activation deck; those do not follow from the network.

## Why only the true class?

The general formula is −Σ_c y_c log p_c, summed over classes, where y is the one-hot target. Every y_c is 0 except the true class, so all other terms vanish. The other probabilities still matter indirectly: softmax makes them sum to 1, so raising p_true lowers them.

## Why not squared error?

Take a confident wrong prediction: p_true = 0.01.

- Squared error on that output is (1 − 0.01)² ≈ 0.98, and it can never exceed 1.
- Cross entropy is −log 0.01 ≈ 4.6, and it grows without limit as p_true → 0.

The gradients differ even more. With softmax and cross entropy, the gradient with respect to the scores (logits) is simply **p − y**: for the true class, 0.01 − 1 = −0.99, a strong push. With squared error, the chain passes through the softmax's slope, which is close to zero when the softmax is saturated, so the wrong network learns slowly. That is the practical reason cross entropy is the default for classification.

## Compute it from logits

Never compute log(softmax(z)) in two steps. If one probability rounds to 0, the log is −∞. Use the log-sum-exp form instead:

```text
−log p_true = logsumexp(z) − z_true
```

PyTorch's `nn.CrossEntropyLoss` does this and expects raw logits, not probabilities (week 39, lesson 05). It averages over the batch by default; the deck sums. Both have the same minimum; only the scale of the gradient changes.

## Summary

- Cross entropy per example = −log of the probability given to the true class.
- The deck's total, 1.75, adds rounded terms; the network's exact outputs give 1.77.
- Squared error saturates for confident mistakes; cross entropy does not.
- Softmax plus cross entropy has gradient p − y with respect to the logits.
- Compute from logits with log-sum-exp; PyTorch's loss expects logits.
