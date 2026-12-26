---
id: w08-05-basis-regularization
title: "Curves with a linear model: basis functions, overfitting and regularisation"
week: 8
order: 5
minutes: 45
objectives:
  - fit curved relations with polynomial features while the model stays linear in its parameters
  - recognise overfitting from the gap between training and test error as the degree grows
  - explain how ridge (L2) and lasso (L1) regularisation limit overfitting, and what alpha controls
  - build a PolynomialFeatures + scaler + Ridge pipeline
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/Linear-Regression_In_Depth.ipynb (basis function regression: polynomial and Gaussian basis functions; regularisation: ridge (L2) and lasso (L1))"}
verified: false
---
# Curves with a linear model: basis functions, overfitting and regularisation

Lesson 2 showed residuals curving around a straight line. The fix in the course notebook is surprisingly simple: keep linear regression,
but feed it **transformed features**.

## Basis functions

"Linear" regression means linear **in the parameters**, not in $x$. Add $x^2$ and $x^3$ as extra columns, and the model

$$\hat y = w_0 + w_1 x + w_2 x^2 + w_3 x^3$$

is still a weighted sum of columns, so least squares and `LinearRegression` work unchanged. The new columns are **basis functions**.
Polynomials are one choice. The notebook also uses **Gaussian bumps** centred along the x axis.

```python
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression

poly_model = make_pipeline(PolynomialFeatures(degree=3), LinearRegression())
poly_model.fit(x.reshape(-1, 1), y)
PolynomialFeatures(degree=3).fit_transform([[2.0]])     # [[1, 2, 4, 8]]
```

## More flexibility, more overfitting

Fit $y = \sin x + \text{noise}$ on 30 points with polynomials of growing degree, and watch the training and test error:

```
 error ▲
       │╲  test
       │ ╲              ╱
       │  ╲____    ____╱
       │╲      ╲__╱
       │ ╲  train
       │  ╲___________________
       └───────────────────────► degree
        underfit   good   overfit
```

- **Low degree** (a line): both errors high, the model is too simple: **underfitting** (high bias).
- **Medium degree**: both errors low.
- **High degree** (15, 20): training error keeps falling, but test error rises. The curve wiggles wildly to pass through noisy points:
  **overfitting** (high variance). The fitted coefficients become huge, with large positive and negative values cancelling each other.

Measured on one such dataset (30 training points, 200 test points, noise standard deviation 0.3, features scaled):

| degree | 1 | 3 | 5 | 9 | 15 | 20 |
|---|---|---|---|---|---|---|
| training MSE | 0.26 | 0.22 | 0.056 | 0.040 | 0.031 | 0.015 |
| test MSE | 0.55 | 0.47 | 0.19 | 0.15 | 0.17 | 0.55 |
| largest \|coefficient\| | <1 | 3.8 | 25 | 6 200 | 2.5 × 10⁸ | 4.2 × 10¹¹ |

The gap between training and test error is the signature of overfitting. With only 30 training points there is some gap even for a line
(test error about 2 times the training error). At degree 20 the test error is about 38 times the training error. The additional topics at the end of this subject treat this
**bias-variance trade-off** in depth.

## Regularisation: penalise large coefficients

Overfit models have enormous coefficients. **Regularisation** adds a penalty on their size to the loss:

$$\text{ridge (L2): } \sum (y_i - \hat y_i)^2 + \alpha \sum_j w_j^2 \qquad \text{lasso (L1): } \frac{1}{2n}\sum (y_i - \hat y_i)^2 + \alpha \sum_j \lvert w_j \rvert$$

- **α** (alpha) sets the strength. α = 0 gives ordinary least squares; a very large α pushes all coefficients towards 0 (underfitting).
  Choose α on validation data or by cross-validation, like k in KNN.
- **Ridge** shrinks all coefficients smoothly and keeps them all.
- **Lasso** drives many coefficients to **exactly 0**. It *selects* features, which makes the model easier to read.
- The intercept is not penalised.

```python
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, Lasso

model = make_pipeline(PolynomialFeatures(15), StandardScaler(), Ridge(alpha=1.0))
model.fit(X_train, y_train)
```

**Scale before regularising.** The penalty treats all coefficients alike. Without scaling, a column like $x^{15}$ (with huge values) needs a
tiny coefficient and is barely penalised, while $x$ is penalised heavily. A `StandardScaler` after `PolynomialFeatures` puts the columns on
an equal footing.

## Summary

- Linear regression is linear in its parameters; basis functions (polynomials, Gaussians) let it fit curves.
- Growing flexibility: training error keeps falling, test error falls then rises. The gap shows overfitting.
- Ridge adds α·Σw² (shrinks all weights); lasso adds α·Σ|w| (sets some weights to exactly 0).
- Choose α on validation data; scale features before regularising; `make_pipeline(PolynomialFeatures(d), StandardScaler(), Ridge(alpha))`.
