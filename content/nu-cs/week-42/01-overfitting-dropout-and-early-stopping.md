---
id: w42-01-overfitting-dropout-and-early-stopping
title: Overfitting, dropout and early stopping
week: 42
order: 1
minutes: 25
objectives:
  - recognise overfitting and underfitting from training and validation curves
  - sharpen the deck's four causes of overfitting
  - explain how dropout and early stopping regularise a network
  - choose the right data split to monitor for early stopping
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/Overfitting in Neural Networks.pdf (generalisation, overfitting and underfitting, causes, dropout, early stopping)"}
verified: false
---
# Overfitting, dropout and early stopping

A model is useful only if it works on data it has not seen. The overfitting deck pictures this with a true curve, some training points and some test points, and three fitted models: one too simple, one too wiggly, and one that follows the true curve.

## Three fits

- **Underfitting**: the model misses the pattern in both the training and the test data. Training error is high.
- **Overfitting**: the model follows the training points, noise included, and fails on new points. Training error is low; test error is much higher.
- **A good fit**: similar, low error on both.

In training curves, overfitting shows up as a gap that opens over the epochs: training loss keeps falling, while validation loss stops falling and starts to rise.

## The deck's four causes, sharpened

1. **Too little training data**: few examples cannot pin down the pattern, so many wiggly fits look equally good.
2. **Noisy data**: the deck calls this "irrelevant information". Noise in the labels is the main danger, because a flexible model will memorise it.
3. **Training too long**: the deck says "on a single sample set of data". The point is training many epochs on the same fixed training set, so the model has time to fit its noise.
4. **Too complex a model**: many neurons or layers relative to the data. Complexity is relative: a large network on a large dataset can generalise well.

## Dropout

A dropout layer sets a random fraction of its inputs to zero at each training step; the fraction is the **dropout rate**. Each step trains a different thinned network, so no unit can rely on a particular other unit being present. The effect is like averaging many smaller networks, which reduces overfitting.

The deck says that "in every iteration, you will work on a smaller neural network than the previous one". The network is not smaller than the previous one; it is a different random subnetwork of about the same size. Its animation also steps the mask by "Epoch: 0, 1, 2", but the deck's own text is right that the mask changes at each training step, that is, each batch.

Two details the deck leaves out (week 39, lesson 05 covers them): dropout is active only during training, and the kept values are scaled up by 1/(1 − rate) so that their expected sum does not change. At evaluation time, all units are used without scaling.

## Early stopping

Early stopping watches a held-out score each epoch and stops when it stops improving. Three settings matter:

- **What to watch**: usually validation loss.
- **Patience**: how many epochs without improvement to tolerate, because validation loss is noisy.
- **Restore the best weights**: return the weights from the best epoch, not the last one.

The deck's text says to stop when "the performance on the validation set is getting worse". Its figures label the same curve "Testing" and "Test Loss" (and its last two plots are blank apart from the labels). The text is right. The watched set must be a **validation** set split off from the training data. If you stop on the test set, the test set has helped choose the model, and its score is no longer an honest estimate of performance on new data.

## Summary

- Overfitting: low training loss, higher and rising validation loss.
- Causes: little data, noisy labels, many epochs on the same data, too much capacity for the data.
- Dropout zeroes random units during training only, scaling the rest by 1/(1 − rate).
- Early stopping: watch validation loss, allow some patience, restore the best weights.
- Never use the test set to decide when to stop.
