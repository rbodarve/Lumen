---
id: w11-03-log-loss-and-gradient
title: "Training logistic regression: likelihood, log loss and its gradient"
week: 11
order: 3
minutes: 45
objectives:
  - write the likelihood of 0/1 labels under a logistic model and take its log
  - explain why log loss, not squared error, is the cost for logistic regression
  - derive the gradient (y − p)·x and run gradient ascent like the course's notebook
  - fit the same model with scikit-learn (penalty=None in the course environment)
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/Logistic Regression.ipynb (likelihood, log-likelihood, partial derivatives, gradient ascent loop, built-in solution)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/Gradient Descent for Logistics Regression.ipynb (−log(h(x)) and −log(1 − h(x)) plots, cost function)"}
verified: false
---
# Training logistic regression: likelihood, log loss and its gradient

Lesson 2 defined the model `p = σ(b + w·x)`. Now we need a way to choose b and w. Linear regression minimised squared error.
Logistic regression maximises the **likelihood**: the probability the model assigns to the labels we actually observed. This lesson
follows the formulas at the top of the course's notebook, one line at a time.

## Likelihood

For one row with label yᵢ ∈ {0, 1} and predicted pᵢ = P(yᵢ = 1):

- if yᵢ = 1, the model gave the observed label probability pᵢ;
- if yᵢ = 0, it gave probability 1 − pᵢ.

One expression covers both: `pᵢ^yᵢ · (1 − pᵢ)^(1 − yᵢ)`. Assuming the rows are independent, the likelihood of all labels is the
product:

```
Likelihood = Π pᵢ^yᵢ (1 − pᵢ)^(1 − yᵢ)
```

A product of many numbers below 1 underflows quickly, and products are awkward to differentiate. Take the log, which turns the
product into a sum and keeps the same maximiser:

```
LL = Σ [ yᵢ ln pᵢ + (1 − yᵢ) ln(1 − pᵢ) ]
```

The notebook's stated goal: **maximise the log-likelihood.**

## Log loss: the same thing, minimised

Machine-learning libraries prefer to minimise. Flip the sign and average, and you get **log loss**, also called binary
**cross-entropy**:

```
J = −(1/n) Σ [ yᵢ ln pᵢ + (1 − yᵢ) ln(1 − pᵢ) ]
```

The course's gradient-descent notebook plots its two halves. For a true 1, the cost is `−ln p`; for a true 0, it is `−ln(1 − p)`.

| Predicted p for a true 1 | 0.9 | 0.5 | 0.01 |
|---|---|---|---|
| Cost −ln p | 0.105 | 0.693 | 4.605 |

A confident correct prediction costs almost nothing. A confident wrong one costs a lot, and the cost grows without limit as p → 0.
That is exactly the pressure a classifier needs.

**Why not squared error?** Put the sigmoid inside `(y − p)²` and the cost surface is no longer convex in b and w: it has flat
plateaus where gradient descent stalls. Log loss with a sigmoid is convex: it has no false local minima to get stuck in.
Also, squared error caps the penalty for a confidently wrong prediction at 1.

## The gradient

The derivative of the sigmoid has a neat form, σ'(z) = σ(z)(1 − σ(z)). With it, the chain rule collapses to the notebook's result:

```
∂LL/∂β₀ = Σ (yᵢ − pᵢ)
∂LL/∂β₁ = Σ (yᵢ − pᵢ) xᵢ
```

In matrix form, with a ones column in X: `∇LL = Xᵀ(y − p)`. Compare linear regression's `Xᵀ(y − ŷ)`: the same shape, with the
sigmoid's p in place of the line's ŷ. The error, (label − prediction), weighted by the input.

There is **no closed form** this time. Setting the gradient to zero gives equations with p inside an exponential, which cannot be
solved algebraically. So we iterate.

## Gradient ascent, as in the notebook

The notebook climbs the log-likelihood:

```python
b = np.zeros(2)
eta = 0.1
while True:
    p = 1 / (1 + np.exp(-(b[0] + b[1] * x)))
    grad = np.array([np.sum(y - p), np.sum((y - p) * x)])
    if np.abs(grad).sum() <= 0.001:
        break
    b += eta * grad                     # + : ascent on LL
```

On the toy data from lesson 2, this stops after 294 iterations at β ≈ (4.996, −3.982). scikit-learn's answer is (4.998, −3.984).
The small gap comes from the stopping rule, not from a different model.

Gradient **ascent** on LL and gradient **descent** on J are the same algorithm with the sign flipped. The course's second notebook
uses descent and writes the gradient as `2/m · Xᵀ(p − y)`. The factor 2 is not part of log loss's gradient. It only doubles the
effective learning rate.

## The built-in solution, updated for 2026

The notebook ends with

```python
LogisticRegression(penalty='none')
```

That string was removed in scikit-learn 1.4. In the course environment (1.7.2) it raises `InvalidParameterError`. Write instead:

```python
LogisticRegression(penalty=None)
```

Newer versions change this again. `penalty` is deprecated from scikit-learn 1.8 and removed in 1.10. The replacement given in the
1.8 release notes is `LogisticRegression(C=np.inf)`, which also works in 1.7.2.

Why ask for no penalty at all? By default scikit-learn adds L2 regularisation with strength `C=1.0`, the same idea as ridge in week
8. To compare with a hand-written, unpenalised loop, switch it off. For real models, keep a penalty; lesson 4 shows why.

`sklearn.metrics.log_loss(y, model.predict_proba(X))` computes J directly. For the toy model it is 0.290.
