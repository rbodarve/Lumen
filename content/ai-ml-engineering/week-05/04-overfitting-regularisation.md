---
id: w05-04-overfitting-regularisation
title: "Overfitting and regularisation"
week: 5
order: 4
minutes: 50
objectives:
  - recognise underfitting and overfitting from training and validation errors
  - explain the bias-variance trade-off and read a validation curve
  - use learning curves to decide between "more data" and "a different model"
  - regularise with ridge (L2) and lasso (L1), and know what each does to the weights
  - connect these ideas to early stopping and to fine-tuning LLMs
sources:
  - {id: python-data-science-handbook, scope: "Notebook 5.03: the bias-variance trade-off, validation curves, learning curves"}
  - {id: python-data-science-handbook, scope: "Notebook 5.06: In Depth: Linear Regression (basis functions, ridge and lasso regularization)"}
verified: true
---
# Overfitting and regularisation

Lesson 3 showed how to measure a model on unseen data. This lesson is about what that measurement tells
you: a model can fail by being **too simple** or **too flexible**, and there are standard ways to find the
sweet spot.

## A curve-fitting experiment

Take 15 noisy points from a sine wave, $y = \sin(2\pi x) + \text{noise}$ (noise SD 0.2), and fit polynomials
of increasing degree. `PolynomialFeatures` turns $x$ into $[1, x, x^2, \dots, x^d]$, so an ordinary linear
regression on those columns fits a polynomial:

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
x = rng.uniform(0, 1, 15)
y = np.sin(2 * np.pi * x) + rng.normal(0, 0.2, 15)
model = make_pipeline(PolynomialFeatures(3), LinearRegression()).fit(x.reshape(-1, 1), y)
```

Mean squared errors, measured on the 15 training points and on 200 fresh points:

| Degree | Training MSE | Validation MSE | Diagnosis |
|---|---|---|---|
| 1 | 0.147 | 0.379 | **underfitting**: a line can't follow a sine |
| 3 | 0.017 | 0.050 | about right |
| 5 | 0.016 | 0.052 | about right |
| 9 | 0.010 | 0.82 | overfitting starts |
| 12 | 0.002 | 36.7 | **overfitting**: it threads every point and swings wildly between them |

The noise alone has variance $0.2^2 = 0.04$, so no model can get validation MSE much below 0.04. Training
error keeps falling as the degree rises; validation error falls, then rises steeply.

## Bias and variance

- **Underfitting (high bias):** the model is too simple for the pattern. Training *and* validation errors are
  high and close together. More data won't help; a more flexible model or better features will.
- **Overfitting (high variance):** the model is flexible enough to fit the noise. Training error is low,
  validation error much higher. Fit it to a different sample and you'd get a very different curve.

Plot validation error against model complexity (the degree here, or k in k-NN, or tree depth) and you get
a **validation curve**: a U shape with the best model at the bottom. `sklearn.model_selection.validation_curve`
computes it with cross-validation.

## Learning curves: would more data help?

A **learning curve** plots training and validation scores against the number of training examples
(`sklearn.model_selection.learning_curve`).

- If the two curves have **converged** at a poor score, the model is underfitting: more data won't help.
- If there's still a **gap** between them, the model is overfitting: more data will narrow it.

This is one of the most practical diagnostics in ML, because collecting data is expensive, and a learning
curve tells you in advance whether it'll pay off.

## Regularisation: penalise complexity

Rather than restricting the model (lower degree), keep it flexible but **penalise large weights**. The
overfitting degree-12 fit has enormous coefficients that cancel each other out: millions, after
standardising the features. Penalising size forces a smoother curve.

**Ridge regression (L2)** minimises

$$\frac{1}{n}\sum_i (y_i - \hat{y}_i)^2 \;+\; \alpha \sum_j w_j^2$$

(scikit-learn's `Ridge` uses the plain sum of squared errors, not the mean; the idea is the same). $\alpha$ is a
hyperparameter: $\alpha = 0$ is ordinary regression, and a large $\alpha$ shrinks all weights towards 0,
which in the end underfits. Choose it by validation.

```python
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
ridge = make_pipeline(PolynomialFeatures(12), StandardScaler(), Ridge(alpha=1e-3))
```

With degree 12 and $\alpha = 0.001$ the validation MSE drops from 36.7 to about 0.05, as good as the
degree-3 model, while the largest coefficient shrinks from millions to about 4. (Standardise first, so the
penalty treats all features equally.)

Ridge has a closed-form solution you can derive with week 4's gradient: set the gradient of the
(summed) loss to zero and you get

$$\mathbf{w} = (X^T X + \alpha I)^{-1} X^T \mathbf{y}$$

Adding $\alpha I$ also makes the matrix invertible even when features are redundant.

**Lasso (L1)** uses $\alpha\sum_j |w_j|$ instead. Its special property: it pushes many weights to *exactly*
zero, performing feature selection. Use it when you suspect only a few of many features matter.
**Elastic net** mixes both.

## The same idea in deep learning

- **Weight decay** shrinks every weight a little at each step. With plain SGD that's the same as L2 regularisation; with Adam it
  isn't, because Adam rescales the penalty's gradient. AdamW (the "W") applies the decay separately, which works better.
- **Early stopping**: watch validation loss during training and stop (or keep the checkpoint) when it
  starts rising, even though training loss is still falling.
- **Dropout** randomly switches off units during training so the network can't rely on any single one.
- **More data** is the most reliable regulariser of all.

When you fine-tune an LLM on a small dataset (week 8), the classic symptom is exactly the table above:
training loss keeps dropping while validation loss turns upward after an epoch or two. The model starts
reciting training examples and gets worse at everything else.

## Summary

- Underfitting: both errors high (too simple). Overfitting: training error low, validation error much higher (too flexible).
- The validation curve is U-shaped in model complexity; pick the bottom, using validation data.
- Learning curves: a persistent gap means more data helps; converged-but-poor means change the model.
- Ridge (L2) shrinks weights; lasso (L1) zeros some out; choose $\alpha$ by validation, after standardising.
- Deep-learning versions: weight decay, early stopping, dropout, more data.

**Read next:** PDSH notebook 5.03 (bias-variance, validation and learning curves) and notebook 5.06 (regularization section).
