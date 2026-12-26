---
id: w08-04-sklearn-linear-regression
title: "Linear regression with scikit-learn: the TV advertising example"
week: 8
order: 4
minutes: 40
objectives:
  - fit, inspect and evaluate a LinearRegression model with a train/test split
  - explain why scikit-learn needs a 2-D feature array and how to reshape a single column
  - read coef_ and intercept_ in the units of the problem
  - report test RMSE and R² and compare them with a mean-only baseline
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/tv-ad-example/tv-advertisement.ipynb (steps 1-8: analyse, visualise, split, create the model, slope and intercept, regression line, loss function)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/Linear-Regression_In_Depth.ipynb (simple linear regression with LinearRegression, fit parameters with a trailing underscore)"}
verified: false
---
# Linear regression with scikit-learn: the TV advertising example

The course notebook models how **product sales** depend on **TV advertising spend**. It follows the pipeline of week 5 with
scikit-learn's `LinearRegression`. This lesson walks through it and points out the details that trip people up.

## The data

Each row is one market: TV ad spend (in thousands) and sales (in thousands of units). A scatter plot shows a clear upward trend, and the
spread widens as spend grows. Since the course file is not available offline here, the code generates similar data:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
tv = rng.uniform(0, 300, 200)
sales = 7 + 0.05 * tv + rng.normal(0, 0.5 + 0.01 * tv)       # noise grows with spend
df = pd.DataFrame({"TV": tv, "Sales": sales})
```

## Fit and inspect

```python
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

X = df[["TV"]]                 # 2-D: shape (200, 1)
y = df["Sales"]                # 1-D: shape (200,)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)

model = LinearRegression().fit(X_train, y_train)
model.coef_, model.intercept_          # [0.046] and 7.47 (the true values used to make the data: 0.05 and 7)
```

**Why 2-D?** scikit-learn always expects `X` with shape `(n_samples, n_features)`, even when there is only one feature. `df[["TV"]]`
(a list of one column) gives a DataFrame. `df["TV"]` gives a 1-D Series, and `fit` would reject it. With NumPy, use
`x.reshape(-1, 1)` (week 4). The notebook does exactly this, and later reshapes predictions back to 1-D for plotting.

**Trailing underscores**: attributes that are learned during `fit` end in `_`: `coef_`, `intercept_` (KMeans had `inertia_`). They do not
exist before `fit` is called.

**Interpretation in units**: a slope of 0.05 means each extra thousand spent on TV goes with about 0.05 thousand (50) more units sold,
on average. The intercept of about 7 is the predicted sales with no TV ads. Here the smallest spend is close to 0 (about 0.8), so it is a
meaningful estimate.

## Evaluate on the test set

```python
from sklearn.metrics import root_mean_squared_error, r2_score

y_pred = model.predict(X_test)
root_mean_squared_error(y_test, y_pred), r2_score(y_test, y_pred)

baseline = np.full(len(y_test), y_train.mean())           # predict the training mean every time
root_mean_squared_error(y_test, baseline)                  # the number to beat
# model: RMSE 2.56, R² 0.76;  baseline: RMSE 5.23
```

Always compare with the **mean-only baseline**. A model whose RMSE is barely below the baseline's has learned little, and its test
R² is close to 0 or even negative. The baseline uses the *training* mean, because the test targets are unknown at prediction time.

## Draw the line and the residuals

```python
import matplotlib.pyplot as plt
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
a1.scatter(X_test["TV"], y_test, alpha=0.6)
grid = pd.DataFrame({"TV": np.linspace(0, 300, 100)})
a1.plot(grid["TV"], model.predict(grid), "r-")
a1.set_xlabel("TV spend (thousands)"); a1.set_ylabel("sales (thousands)")
a2.scatter(y_pred, y_test - y_pred, alpha=0.6); a2.axhline(0, color="k")
a2.set_xlabel("predicted sales"); a2.set_ylabel("residual")
```

For this data, the residual plot shows a **funnel**: errors grow with spend (lesson 2). The mean absolute residual is about 0.9 for
markets spending under 100 and about 2.8 for those over 200. The line is still the best straight line, but its
predictions for big spenders are less precise than for small ones. One response is to model `log(Sales)`. Another is to report wider
uncertainty for large budgets.

## Summary

- `X` must be 2-D, `(n_samples, n_features)`: use `df[["col"]]` or `x.reshape(-1, 1)`; `y` is 1-D.
- `LinearRegression().fit(X_train, y_train)`; learned values end in `_`: `coef_`, `intercept_`.
- Interpret the slope in the problem's units; trust the intercept only when x = 0 is within or close to the data.
- Evaluate with test RMSE and R², and compare with the training-mean baseline.
- Plot the line and the residuals; a funnel means the error grows with x.
