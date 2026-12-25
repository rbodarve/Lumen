---
id: w47-05-mit-training-in-practice
title: "MIT lecture 1: training in practice, checked"
week: 47
order: 5
minutes: 30
objectives:
  - add a stopping rule to the lecture's endless gradient-descent loop
  - find the learning rate at which gradient descent on a quadratic diverges
  - explain why a mini-batch gradient is the mean of per-example gradients
  - correct the dropout and early-stopping slides
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L1.pdf (pp.56-70 loss optimization, gradient descent algorithm and GradientTape code with 'while True: # loop forever', backpropagation chain rule; pp.71-80 loss landscapes, learning rate too small / stable / too large, adaptive learning rates; pp.81-84 optimizer table SGD, Adam, Adadelta, Adagrad, RMSProp with tf.keras.optimizers names, 'Putting it all together' code; pp.85-92 full gradient vs stochastic vs mini-batch gradient descent, (1/B) Σ ∂J_k/∂W, benefits of mini-batches; pp.93-106 overfitting, regularization, dropout with p = 0.5, early stopping plot labelled Training and Testing; pp.107-108 core foundation review, Lab 1)"}
verified: false
---
# MIT lecture 1: training in practice, checked

The second half of lecture 1 turns the loss into a training loop. Weeks 39–43 covered each piece. This lesson recomputes the lecture's claims on a small example and corrects four code and plot slides.

## The loop that never stops

The lecture's gradient-descent algorithm is:

1. Initialize the weights randomly.
2. Loop until convergence: compute ∂J/∂W, then update W ← W − η ∂J/∂W.
3. Return the weights.

The code slide writes step 2 as `while True:  # loop forever`. As written, it never returns. A real loop needs a stopping rule, usually one of these:

- a fixed number of steps or epochs, which is what most training code uses;
- a small gradient norm, |∇J| < tol;
- no improvement in validation loss for some epochs (early stopping, below).

Take J(w) = (w − 3)², so ∂J/∂w = 2(w − 3), and start at w = 0. With η = 0.1, the rule |∇J| < 10⁻³ stops after 39 steps at w ≈ 2.9995.

## Too small, stable, too large

Each step multiplies the distance to the minimum by (1 − 2η). That gives three regimes on this quadratic:

| η | factor 1 − 2η | after 50 steps from w = 0 |
|---|---|---|
| 0.1 | 0.8 | w ≈ 2.99996, smooth approach |
| 0.9 | −0.8 | w ≈ 2.99996, but it jumps over the minimum every step |
| 1.1 | −1.2 | w ≈ −27,298, diverged |

The bound is η < 1 here. In general, the bound depends on the curvature of the loss. A sharper valley needs a smaller η. This is the lecture's "large learning rates overshoot, become unstable and diverge". **Adaptive** methods scale each parameter's step by its own gradient history. The lecture's table names SGD, Adam, Adadelta, Adagrad and RMSProp. Week 43, lesson 3 derives Adam's update.

A small correction: the "Putting it all together" code writes `tf.keras.optimizer.SGD()`. The module is `tf.keras.optimizers`, plural, as the table on the previous slide spells it.

## Mini-batches

Full gradient descent averages the gradient over every example, which costs a pass over the data per step. Stochastic gradient descent uses one example: cheap, but noisy. A mini-batch of B examples uses the mean

∂J/∂W ≈ (1/B) Σₖ ∂Jₖ/∂W.

Because J is a mean of per-example losses, this is an unbiased estimate of the full gradient, and its variance falls as 1/B. That is the lecture's "more accurate estimate", which allows larger learning rates and smoother convergence. The B examples can also run in parallel on a GPU (week 41, lessons 5 and 6).

One slip: the single-example SGD slide writes the update with ∂J/∂W. With one example i, it should be ∂Jᵢ/∂W, the gradient of that example's loss only.

## Regularization: dropout and early stopping

The lecture defines regularization as a constraint that discourages complex models, so the model generalizes to unseen data (week 42, lessons 1 and 2).

**Dropout** sets each activation to 0 with probability p during training; the lecture uses p = 0.5. Two notes on the slide:

1. The code `tf.keras.layers.Dropout(p=0.5)` fails. The Keras argument is `rate`: `Dropout(rate=0.5)` or `Dropout(0.5)`. PyTorch names the same thing `p`.
2. The slide omits the rescaling. Frameworks keep the surviving activations and multiply them by 1/(1 − p), so each activation's expected value is unchanged. With p = 0.5, the survivors double. At test time, dropout does nothing.

**Early stopping** watches the loss on held-out data and stops where it is lowest. The slide's curves are labelled "Training" and "Testing". The held-out set for this choice must be a **validation** set. If you pick the epoch by test loss, the test set becomes part of training, and its score is no longer an honest estimate.

In practice, early stopping waits a few epochs (the **patience**) before it stops, because validation loss is noisy. Take validation losses 0.90, 0.70, 0.60, 0.62, 0.58, 0.60, 0.61 for epochs 0–6. With patience 2, training stops after epoch 6 and keeps the weights from epoch 4.

## What to keep

- Every training loop needs a stopping rule.
- The learning-rate limit comes from the curvature of the loss. Above it, the updates diverge.
- A mini-batch gradient is an unbiased mean whose variance falls as 1/B.
- Dropout rescales survivors by 1/(1 − p). Early stopping uses a validation set, never the test set.
