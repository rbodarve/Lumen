---
id: w11-04-logistic-gd-iris
title: "Logistic regression from scratch on Iris: separable classes and why the default penalty exists"
week: 11
order: 4
minutes: 40
objectives:
  - implement batch gradient descent on log loss with a design matrix
  - explain why weights grow without limit when the classes are perfectly separable
  - use C (inverse regularisation strength) to keep weights finite
  - fix two bugs in the course notebook (a wrong comment and the removed np.int)
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/Gradient Descent for Logistics Regression.ipynb (implementing gradient descent, Iris example, accuracy)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/iris_dataset/LogisticRegression.ipynb (cost function, gradient descent, logistic regression class)"}
verified: false
---
# Logistic regression from scratch on Iris: separable classes and why the default penalty exists

The course's gradient-descent notebook trains logistic regression by hand on the Iris flowers from week 5. It labels one species 1
and the other two 0, and runs a loop for up to a million iterations. This lesson writes that loop compactly. It then looks at what
happens to the weights, which teaches something every practitioner meets: **perfect separation**.

## The loop

With a ones column in X and p = σ(Xθ), the log-loss gradient is `(1/n) Xᵀ(p − y)` (lesson 3, sign flipped for descent):

```python
def logistic_gd(X, y, lr, iters):
    Xb = np.c_[np.ones(len(X)), X]
    theta = np.zeros(Xb.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(Xb @ theta)))
        theta -= lr * Xb.T @ (p - y) / len(y)
    return theta
```

It is lesson 5 of week 10 with one change: σ wraps the linear score.

## Two small bugs in the notebook

The notebook builds its labels like this:

```python
y = (iris["target"] == 0).astype(np.int)  # comment: 1 if Iris Versicolor
```

1. **The comment is wrong.** Class 0 in `load_iris()` is *setosa*. Versicolor is class 1. Check with `iris.target_names`.
2. **`np.int` no longer exists.** It was deprecated in NumPy 1.20 and removed in 1.24. In the course environment (NumPy 2.3) the line
   raises `AttributeError`. Use the built-in `int`: `.astype(int)`.

## Setosa: the weights never settle

Setosa is perfectly separable from the other two species: a straight boundary puts every setosa on one side. Watch the loop on
all four features with lr 0.1:

| Iterations | ‖θ‖ (size of the weights) | Log loss |
|---|---|---|
| 100 | 1.89 | 0.0577 |
| 1 000 | 3.65 | 0.0073 |
| 10 000 | 5.63 | 0.00093 |
| 100 000 | 7.86 | 0.00012 |

Accuracy is 100% early on, yet the loss keeps falling and the weights keep growing. Why? Once every point is on the correct side,
making θ larger pushes every p closer to exactly 0 or 1, which always lowers log loss a little more. The minimum is "at infinity".
The loss never reaches zero, so the loop's only stopping point is its iteration limit. The notebook's million iterations just make
the weights bigger.

Large weights mean an extremely steep sigmoid. The model becomes certain (p ≈ 0 or 1) even for new flowers near the boundary, which
is overconfidence, not knowledge.

## Versicolor: a proper minimum

Versicolor, class 1, cannot be split from the rest by a straight line: it sits between the other two species. Run the same loop
with versicolor as the positive class:

| Iterations | ‖θ‖ | Log loss |
|---|---|---|
| 1 000 | 2.63 | 0.516 |
| 10 000 | 6.37 | 0.487 |
| 100 000 | 8.47 | 0.484 |

The loss levels off near 0.48: a real minimum, approached slowly, as week 10's unscaled pie data was. Training accuracy is only
about 74%. A linear boundary cannot isolate a class in the middle. Lesson 6 handles three classes properly.

## The cure: regularisation

scikit-learn's `LogisticRegression` adds an L2 penalty by default, like ridge regression:

```
minimise   C · Σ (log loss of row i)  +  ½ ‖w‖²       (the intercept is not penalised)
```

`C` is the **inverse** strength: small C means the penalty term dominates, so regularisation is strong. Because the loss is summed,
not averaged, the same C acts more weakly on a larger dataset. The penalty makes large weights costly, so a finite best θ
always exists, even for separable data. On setosa:

| Setting | ‖w‖ | Training accuracy |
|---|---|---|
| C = 1 (default) | 2.71 | 100% |
| C = 100 | 6.32 | 100% |
| C = 10 000 | 9.69 | 100% |
| `penalty=None` | 9.4 (stops at its own tolerance) | 100% |

All four classify the training data perfectly. Only the penalised ones have a well-defined answer; the size of the unpenalised
weights depends on when the solver gives up. Tune C with cross-validation, as week 8 did for ridge's α.

## Practical rules

1. Standardise features before gradient-based fitting, for the reasons from week 10.
2. Keep the default L2 penalty unless you have a reason. Use `penalty=None` only to check a hand-written loop.
3. If the weights keep growing while accuracy is already 100%, suspect perfect separation.
