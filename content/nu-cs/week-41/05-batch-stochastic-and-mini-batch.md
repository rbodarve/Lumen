---
id: w41-05-batch-stochastic-and-mini-batch
title: Batch, stochastic and mini-batch gradient descent
week: 41
order: 5
minutes: 25
objectives:
  - distinguish an iteration (one update) from an epoch (one pass over the data)
  - compare batch, stochastic and mini-batch gradient descent on cost, noise and memory
  - correct the deck's description of SGD and its memory row
  - explain why gradient noise falls with the square root of the batch size
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/Mini-Batches.pdf (recap of gradient descent, cost on 10,000 examples, stochastic gradient descent, comparison tables, mini-batch gradient descent)"}
verified: false
---
# Batch, stochastic and mini-batch gradient descent

Every gradient descent so far used all the training examples for each step. The mini-batches deck explains why that is slow on large data and introduces the two alternatives. The idea is right; three of its sentences need correcting.

## Two words: iteration and epoch

- An **iteration** (or step) is one parameter update.
- An **epoch** is one pass through all the training examples.

With n examples and batch size B, an epoch has n/B iterations. Keep these apart; the deck mixes them once.

## The three variants

| | Batch GD | Stochastic GD | Mini-batch GD |
|---|---|---|---|
| Examples per update | all n | 1 | B, typically 32–512 |
| Updates per epoch | 1 | n | n/B |
| Gradient | exact | very noisy | moderately noisy |
| Uses hardware well | yes | no: one example at a time | yes: vectorised |

The cost of one **epoch** is about the same in all three: each example's gradient is computed once. What differs is how many updates you get for that cost. Batch GD spends a whole pass on one careful step; SGD takes n rough steps.

The deck's cost example (10,000 examples × 10 features = 100,000 operations per iteration, times 1,000 epochs) makes the point for batch GD. The same arithmetic applies per epoch to the other two; their advantage is more progress per epoch, not less arithmetic.

## Three corrections

**"Only one sample from the dataset is chosen at random for each epoch."** In SGD one sample is used for each **iteration**. An epoch still visits all n samples, usually in a new random order each epoch. One sample per epoch would mean n times fewer updates than SGD actually makes.

**"Faster convergence due to frequent updates."** SGD usually reaches a good region in fewer **epochs**, because it updates more often. It does not converge in fewer iterations, and with a fixed learning rate it never settles exactly: the noise keeps it bouncing around the minimum (lesson 06 measures this). Practical training lowers the learning rate over time to settle.

**Batch GD "Requires more memory to hold the entire dataset in memory."** Storing the dataset is the same for all three; you can stream it from disk in every case. What batch size changes is the **working memory** for one step: the activations of B examples that backpropagation must keep. On a GPU with 4 GB, that is usually what limits B.

The deck's last table also blurs two columns. Its SGD column says SGD "Uses a single random sample or a small batch of samples at each iteration". A small batch is the mini-batch column. Keep the names strict: SGD in the deck's sense uses B = 1. (Libraries name their optimiser `SGD` whatever the batch size, which adds to the confusion.)

## Why the noise falls with √B

A mini-batch gradient is the mean of B per-example gradients. If those have standard deviation σ, the mean has standard deviation σ/√B. So four times the batch halves the noise. Take lesson 06's synthetic regression at zero weights and draw 20,000 random batches without replacement. The spread of the first gradient component is 6.12 at B = 1, 3.06 at B = 4, 1.53 at B = 16 and 0.74 at B = 64, very close to halving each time. Beyond some size, a bigger batch costs more per step but barely reduces the noise that matters, which is one reason batch sizes of 32 to 512 are common.

## Summary

- Iteration = one update; epoch = one pass; n/B iterations per epoch.
- All three variants cost about the same per epoch; they differ in updates per epoch and noise.
- SGD uses one sample per iteration, not per epoch.
- Batch size limits working memory (activations), not dataset storage.
- Gradient noise scales as 1/√B.
