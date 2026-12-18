---
id: w04-03-gradient-descent
title: "Gradient descent"
week: 4
order: 3
minutes: 45
objectives:
  - implement gradient descent and explain each part of the update rule
  - choose a learning rate, and recognise too-small, good and too-large behaviour
  - fit a linear model by gradient descent and compare with the exact solution
  - explain stochastic / mini-batch gradient descent and why it's used at scale
  - know what convexity guarantees, and what it doesn't
sources:
  - {id: mml-book, scope: "7.1 Optimization Using Gradient Descent (step size, momentum, stochastic GD)", page: 233}
  - {id: mml-book, scope: "7.3 Convex Optimization (what convexity guarantees)", page: 242}
verified: true
---
# Gradient descent

**Training a model means minimising a loss.** For most ML models there's no formula for the best
parameters; you start somewhere and repeatedly step downhill. The algorithm is only a few lines of code,
and every optimiser you'll meet (Adam, AdamW and friends) is a refinement of it.

## The update rule

$$\mathbf{w}_{t+1} = \mathbf{w}_t - \eta \, \nabla L(\mathbf{w}_t)$$

- $\nabla L$ points uphill (lesson 2), so subtract it to go downhill.
- $\eta$ ("eta") is the **learning rate**, the step size, and the most important setting you'll tune.
- Repeat until the loss stops improving, or for a fixed number of steps.

```python
import numpy as np

def gradient_descent(grad, w0, lr=0.1, steps=100):
    w = np.array(w0, dtype=float)
    for _ in range(steps):
        w = w - lr * grad(w)
    return w

# minimise f(w) = (w - 3)^2, whose gradient is 2(w - 3)
gradient_descent(lambda w: 2 * (w - 3), w0=[0.0])    # ≈ [3.]
```

## The learning rate

On $f(w) = (w-3)^2$ each step multiplies the distance to 3 by $(1 - 2\eta)$:

| $\eta$ | Factor $1 - 2\eta$ | Behaviour |
|---|---|---|
| 0.01 | 0.98 | converges, but slowly |
| 0.4 | 0.2 | converges fast |
| 0.9 | -0.8 | overshoots and zig-zags, but still converges |
| 1.1 | -1.2 | **diverges**: each step lands further away |

The same pattern holds for real models: too small wastes compute, and too large makes the loss oscillate or
explode (you'll literally see `nan` in the training log). In practice you try a few values spaced by
factors of about 3-10 and plot the loss curves (the Matplotlib exercise from week 3 was that plot).

## Fitting a line by gradient descent

Take data $(x_i, y_i)$ and the model $\hat{y} = wx + b$. Put a column of ones next to $x$ so the bias is
just another weight, and reuse the MSE gradient from lesson 2:

```python
rng = np.random.default_rng(0)
x = rng.uniform(0, 10, 100)
y = 2.5 * x - 4 + rng.normal(0, 1, 100)          # true slope 2.5, intercept -4, plus noise

X = np.column_stack([x, np.ones_like(x)])         # shape (100, 2)
def grad(w):
    return 2 / len(y) * X.T @ (X @ w - y)

w = gradient_descent(grad, [0.0, 0.0], lr=0.01, steps=5000)
w                                                 # ≈ [2.5, -4]  (slope, intercept)

np.linalg.lstsq(X, y, rcond=None)[0]              # the exact least-squares answer, for comparison
```

For linear regression an exact solution exists, so GD is overkill here. It's the right thing to learn on,
though, because you can check it against the exact answer. Neural networks have no such
formula, so in practice they are trained with gradient descent and its variants.

**Feature scaling matters.** If one feature ranges over 0-1 and another over 0-10,000, the loss surface
is a long narrow valley: a learning rate small enough for the steep direction crawls along the flat one.
Standardising features (week 3) makes the valley round, and GD converges far faster.

## Stochastic and mini-batch gradient descent

Computing the gradient over millions of examples for every step is expensive. **Stochastic gradient
descent (SGD)** estimates the gradient from a small random **mini-batch** (say 32-512 examples) each step:

```python
lr, steps = 0.01, 5000
w = np.zeros(2)
for _ in range(steps):
    idx = rng.choice(len(y), size=32, replace=False)
    w -= lr * 2 / 32 * X[idx].T @ (X[idx] @ w - y[idx])
```

Each step is noisy, but much cheaper, so you take far more steps for the same compute. The noise even
helps escape shallow bad regions. One pass through the whole dataset is an **epoch**. Every LLM was
trained with a variant of mini-batch SGD.

**Momentum** keeps a running average of recent gradients and steps along it, which smooths the zig-zag
and speeds up travel along long valleys. **Adam** additionally scales each parameter's step by how large
its gradients have been. You'll use Adam in PyTorch (week 6); it's this lesson plus two moving averages.

## Convexity: what's guaranteed

A **convex** function is bowl-shaped: any local minimum is the global minimum, so GD with a suitable
learning rate finds the best answer. Linear regression's MSE and logistic regression's loss are convex.

Neural-network losses are **not** convex: they have many local minima and flat saddle regions. GD
finds *a good* solution, not provably *the best*. In practice, large networks trained from different
starting points tend to reach similarly good losses, which is one reason deep learning works as well as it does. It's also why
random initialisation seeds and learning-rate choices change results.

## Summary

- Update: $\mathbf{w} \leftarrow \mathbf{w} - \eta\nabla L(\mathbf{w})$; repeat.
- Learning rate: too small is slow, too big oscillates or diverges; tune on a log scale and look at loss curves.
- Standardise features so the loss valley is round.
- Mini-batch SGD uses small random batches for cheap, noisy steps; an epoch is one pass over the data; momentum and Adam refine it.
- Convex losses guarantee the global minimum; neural networks aren't convex, but GD still finds good solutions.

**Read next:** Mathematics for Machine Learning sections 7.1 and 7.3.
