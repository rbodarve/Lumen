---
id: w04-04-overfitting-regularization
title: "Overfitting and regularization"
week: 4
order: 4
minutes: 45
objectives:
  - recognise underfitting and overfitting from two errors
  - name three ways to reduce overfitting
  - explain what the penalty on the weights does, and what λ controls
  - add L2 regularization to linear and logistic regression
sources:
  - {id: dlai-slides-mls, scope: "C1_W3.pdf p. 29-40 (overfitting, the cost with regularization), p. 41-48 (regularized linear and logistic regression)"}
verified: false
---
# Overfitting and regularization

A model that answers all training examples correctly can still be useless. It may have learned the noise and not the pattern. This lesson
shows how to see that, and how to prevent it with one extra term in the cost.

## Three curves for the same points

Ten points lie on a gentle curve, plus some random noise. Fit polynomials of different degrees, and measure the mean squared error on the
ten points and on 200 **new** points from the same source:

| Degree | Error on the 10 points | Error on new points | Verdict |
|---|---|---|---|
| 1 | 0.077 | 0.089 | too simple: both errors are high |
| 2 | 0.023 | 0.055 | about right |
| 4 | 0.023 | 0.057 | about right |
| 8 | 0.002 | 0.109 | too flexible: perfect here, bad on new points |

- **Underfitting** (high bias): the model cannot follow the pattern. It is bad even on its own training data.
- **Overfitting** (high variance): the model follows the noise. The error is tiny on the training data, but much higher on new data.

The error on the training data only goes down when the model becomes more flexible. So it can never tell you when to stop. You need data
that the model has not seen.

The same happens with classes: an overfitted boundary makes strange loops around single points.

## What you can do

1. **Get more data.** With many points, a flexible curve cannot pass through all the noise. This is the best remedy, but often an expensive
   one.
2. **Use fewer features.** The model becomes simpler. But you may throw away something useful.
3. **Regularize**: keep all the features, but make large weights expensive.

## The idea of the penalty

Look at the weights in the example. For degree 2 the largest weight is about 1.1. For degree 8 it is about **21,567**. Huge weights with
opposite signs almost cancel each other, and this lets the curve jump from point to point.

So add the squared weights to the cost:

$$J(\mathbf{w}, b) = \underbrace{\frac{1}{2m} \sum_{i=1}^{m} (\hat{y}^{(i)} - y^{(i)})^2}_{\text{fit the data}}
+ \underbrace{\frac{\lambda}{2m} \sum_{j=1}^{n} w_j^2}_{\text{keep the weights small}}$$

The number λ (lambda) sets the balance between the two goals. This is **L2 regularization**. For linear regression it is also called
**ridge regression**.

The bias $b$ has no penalty. It only moves the whole curve up or down, and it cannot make it jump.

## What λ does

The degree 8 model again, now with the penalty:

| λ | Error on the 10 points | Error on new points | Largest weight |
|---|---|---|---|
| 0 | 0.002 | 0.109 | 21,567 |
| 0.0001 | 0.022 | 0.057 | 3.6 |
| 0.01 | 0.023 | 0.057 | 0.9 |
| 1 | 0.038 | 0.068 | 0.4 |
| 100 | 0.149 | 0.131 | 0.02 |

- λ = 0: no penalty, so the model overfits.
- A small λ is enough here. The degree 8 model becomes as good as the degree 2 model.
- A very large λ presses all the weights to 0. Only $b$ is left, and the model always predicts the mean: it underfits.

So λ works in the opposite direction to flexibility. Choose it with data that were not used for training. Try values in steps of 10, and
keep the one with the lowest error. The next lesson explains how to split the data for this.

**Scale the features first.** The penalty compares the weights with each other. A length in millimetres has a weight 1,000 times smaller
than the same length in metres, so it would almost escape the penalty.

## In gradient descent: weight decay

The penalty adds one term to the gradient, $\frac{\lambda}{m} w_j$. Put it into the update and sort the terms:

$$w_j \leftarrow w_j \left(1 - \alpha \frac{\lambda}{m}\right) - \alpha \cdot (\text{the gradient as before})$$

With α = 0.1, λ = 1 and m = 50, the bracket is 0.998. So every step first shrinks the weight by 0.2%, and then moves it as usual. That is
why this method is also called **weight decay**. A weight stays large only if the data push it up again and again.

For logistic regression you add the same term to the log loss. It also stops the weights that grow without end when the classes can be
separated perfectly.

In week 3 you saw the same thing from another side: the penalty is a normal prior around 0 on the weights.

## In scikit-learn

```python
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ridge = make_pipeline(StandardScaler(), Ridge(alpha=1.0))            # alpha is our λ
classifier = make_pipeline(StandardScaler(), LogisticRegression(C=1.0))   # C is 1/λ
```

Three traps:

- In `Ridge` the name is `alpha`. It is **not** the learning rate.
- In `LogisticRegression` a **small** `C` means a **strong** penalty.
- `LogisticRegression` regularizes by default.

**L1 regularization** (lasso) adds the absolute values of the weights in place of the squares. It sets many weights to exactly 0. So it
also selects features.

## Summary

- Underfitting: high error everywhere. Overfitting: low training error, much higher error on new data.
- Remedies: more data, fewer features, or a penalty on large weights.
- λ = 0 gives no protection, and a very large λ leaves only the mean. Choose it on data that the model has not seen.
- Scale the features first, and do not penalise the bias.
