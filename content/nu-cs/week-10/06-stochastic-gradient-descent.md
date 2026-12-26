---
id: w10-06-stochastic-gradient-descent
title: "Stochastic and mini-batch gradient descent, and scikit-learn's SGDRegressor"
week: 10
order: 6
minutes: 45
objectives:
  - contrast batch, stochastic and mini-batch updates by cost per step and noise
  - track the right loss when updates use one row at a time
  - explain why SGDRegressor on the raw pie data returns a positive price coefficient
  - choose between the normal equation and gradient descent for a given problem
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_gradient_descent/pie_sales_stochastic_gradient_descent.ipynb (step 3: stochastic_gradient_descent, SGDRegressor)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_gradient_descent/pie_sales_gradient_descent.ipynb (SGDRegressor comparison)"}
verified: false
---
# Stochastic and mini-batch gradient descent, and scikit-learn's SGDRegressor

Batch gradient descent touches every row before each step. With 15 pie weeks that is free. With 15 million rows, one step costs a
full pass over the data. **Stochastic gradient descent (SGD)** updates after each single row instead. The course's second pie
notebook implements it by hand, then calls scikit-learn's `SGDRegressor`. This lesson does both, and explains two traps in the
notebook's version.

## Three ways to take a step

| Variant | Rows per update | Updates per epoch | Gradient |
|---|---|---|---|
| Batch | all n | 1 | exact |
| Stochastic | 1 | n | noisy estimate |
| Mini-batch | B (e.g. 32) | n / B, rounded up | less noisy estimate |

The single-row gradient is an **unbiased** estimate of the full one: on average over rows, it points the same way. It is just
noisy. SGD therefore zig-zags toward the minimum and never quite settles with a constant learning rate. It keeps jittering around
the answer. Mini-batches are the compromise used almost everywhere in deep learning: vectorised like batch, cheap like SGD.

## SGD in NumPy

```python
def sgd(X, y, lr, epochs, seed=0):
    rng = np.random.default_rng(seed)
    w, b = np.zeros(X.shape[1]), 0.0
    full_mse = []
    for _ in range(epochs):
        for i in rng.permutation(len(y)):         # every row once, in random order
            r = X[i] @ w + b - y[i]
            w -= lr * 2 * r * X[i]
            b -= lr * 2 * r
        full_mse.append(np.mean((X @ w + b - y) ** 2))
    return w, b, full_mse
```

On the **standardised** pie features with lr 0.01 and 200 epochs, this reaches w ≈ (−28.12, 34.86) and b ≈ 399.59. The exact
answer is (−28.27, 35.00) and 399.33. Over the last 50 epochs the full MSE wobbles between 1 802.27 and 1 803.86. The best possible
is 1 802.22. That residual wobble is the SGD noise.

## Trap 1: logging the loss of one row

The notebook records, once per epoch, the loss of **the last sampled row**. One row's squared error says little about the model.
For the fitted pie model, single-row squared errors range from about 79 to 9 246. A loss curve built from them is mostly noise,
whatever the model is doing. Log the MSE over **all** rows (or a fixed validation set) at the end of each epoch, as `full_mse` does
above.

The notebook also samples rows with `random.randint`, *with* replacement, so some rows are used twice per epoch and others not at
all. Shuffling a permutation, as above, uses each row exactly once per epoch. Both are valid SGD, but the permutation is the common
default.

## Trap 2: SGDRegressor on raw features

The notebooks then run

```python
SGDRegressor(alpha=0, learning_rate="constant", eta0=0.001, max_iter=2000).fit(X, y)
```

on the **unscaled** pie data. In three runs with different random seeds, it returned:

| Seed | price | advertising | intercept | epochs run |
|---|---|---|---|---|
| 0 | +7.52 | 92.22 | 25.09 | 172 |
| 1 | +10.77 | 85.86 | 23.17 | 147 |
| 2 | +2.93 | 99.85 | 28.46 | 216 |

The price coefficient is **positive**: the opposite sign of the true −24.98. Two things combine:

1. Lesson 5's narrow valley. Raw features make progress along the intercept-price direction crawl.
2. **Early stopping.** `max_iter=2000` is only an upper limit. By default `SGDRegressor` stops when the training loss has not
   improved by `tol=1e-3` for 5 epochs in a row. Its `n_iter_` attribute shows it stopped after 147-216 epochs, deep in the slow
   phase. (This rule is on by default; `tol=None` turns it off. The separate option `early_stopping=True` watches a validation set instead.)

On standardised features, the same call with `eta0=0.01` stops after 45 epochs at price −28.34, advertising 35.00, intercept
398.81, close to the exact scaled answer. With the default learning-rate schedule (`"invscaling"`, which shrinks the step over
time) and `tol=None`, it lands at (−28.27, 35.00) and 399.33. Shrinking the step is the standard cure for SGD's jitter.

**Rule:** put `StandardScaler` in front of `SGDRegressor`, in a `Pipeline`, every time. scikit-learn's documentation gives the
same advice.

## Normal equation or gradient descent?

| Situation | Choose |
|---|---|
| Linear regression, up to a few thousand features, data fits in memory | Normal equation / `lstsq` (`LinearRegression`) |
| Very many features, or data streamed in chunks | SGD or mini-batch (`SGDRegressor`, `partial_fit`) |
| Model is not linear in its parameters (logistic regression, neural nets) | Gradient-based methods: no closed form exists |

For this course's tabular problems, `LinearRegression` is exact and fast. Gradient descent is worth learning here because the
same loop, with mini-batches, trains every neural network you will meet later in the curriculum.
