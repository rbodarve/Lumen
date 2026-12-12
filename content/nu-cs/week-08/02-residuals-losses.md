---
id: w08-02-residuals-losses
title: "Residuals and loss functions: SSE, MSE, RMSE and MAE"
week: 8
order: 2
minutes: 35
objectives:
  - compute residuals and the SSE of a regression line
  - convert between SSE, MSE and RMSE, and compute MAE
  - choose between squared and absolute error, knowing how each treats outliers
  - read a residual plot to check whether a straight line is adequate
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/Simple Linear Regression (new).pdf (residuals/errors, error/loss function, SSE = 2.4, finding the best fit line, other error measures)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/tv-ad-example/tv-advertisement.ipynb (step 8: loss function)"}
verified: false
---
# Residuals and loss functions: SSE, MSE, RMSE and MAE

A regression line never passes through every point. The vertical gaps between the points and the line, the **residuals**, are what
we measure, minimise and inspect.

## Residuals

The residual of point $i$ is $r_i = y_i - \hat y_i$: actual minus predicted. Positive means the line is too low there; negative means
too high. For the jeepney line $\hat y = 0.6x + 2.2$:

| x | y | ŷ | residual y − ŷ | squared |
|---|---|---|---|---|
| 1 | 2 | 2.8 | −0.8 | 0.64 |
| 2 | 4 | 3.4 | 0.6 | 0.36 |
| 3 | 5 | 4.0 | 1.0 | 1.00 |
| 4 | 4 | 4.6 | −0.6 | 0.36 |
| 5 | 5 | 5.2 | −0.2 | 0.04 |
| | | | **sum = 0** | **SSE = 2.4** |

The residuals of a least-squares line with an intercept always **sum to zero**: the first normal equation of lesson 1 says exactly that.

## Four ways to summarise the residuals

| Measure | Formula | Jeepney value | Units |
|---|---|---|---|
| **SSE** (sum of squared errors, residual sum of squares) | $\sum r_i^2$ | 2.4 | y² |
| **MSE** (mean squared error) | $\frac{1}{n}\sum r_i^2$ | 0.48 | y² |
| **RMSE** (root mean squared error) | $\sqrt{\text{MSE}}$ | 0.69 | **y** |
| **MAE** (mean absolute error) | $\frac{1}{n}\sum \lvert r_i\rvert$ | 0.64 | **y** |

- SSE grows with the number of points, so it can only compare lines on the *same* data. MSE divides by $n$ and can compare datasets of
  different sizes.
- RMSE and MAE are in the **units of y**, so they can be explained: "the fare predictions are off by about 0.7 units on a typical day".
  Report one of these to people.
- SSE, MSE and RMSE are all minimised by the same line, the least-squares line. MAE has its own best line, which is usually different.

```python
from sklearn.metrics import mean_squared_error, mean_absolute_error, root_mean_squared_error
mean_squared_error(y, y_pred), root_mean_squared_error(y, y_pred), mean_absolute_error(y, y_pred)
```

## Squared or absolute: the outlier question

Squaring makes big errors dominate: one residual of 10 adds 100 to the SSE, as much as a hundred residuals of 1. So:

- a **least-squares** line is pulled strongly towards outliers;
- **MAE** treats every unit of error equally, so the line it gives is more robust to a few wild points.

Neither is right in general. If large errors are truly much worse (a bridge-load estimate), squared error matches that cost. If the
data has occasional recording errors, absolute error (or cleaning the outliers first) gives a more typical line. Squared error is still
the default because it is smooth and leads to the closed form and simple gradients.

## Residual plots

Plot the residuals against $x$ (or against $\hat y$). For a good straight-line model they look like a **patternless band around 0**:

```
 good: random band         curve left in the data       spread grows with x
   r │ ·  ·   ·  ·           r │·              ·          r │            ·  ·
     │·  ·  ·   ·  ·           │  ·          ·              │     ·  ·  ·
   0 ┼──────────────         0 ┼─────·───·─────           0 ┼·─·──────────────
     │ ·   ·  ·  ·             │       · ·                  │  ·    ·  ·
     │   ·    ·                │                            │            ·  ·
```

- A **curved** pattern means the relation is not linear: try polynomial features (lesson 5) or a transformed variable.
- A **funnel** (spread growing with x) means the errors are larger for larger values: consider predicting $\log y$.
- A few points far from the band are **outliers**: check them before trusting the line.

## Summary

- Residual = actual − predicted; for least squares with an intercept, residuals sum to 0.
- SSE = Σr²; MSE = SSE/n; RMSE = √MSE (units of y); MAE = mean |r| (units of y). Jeepney: 2.4, 0.48, 0.69, 0.64.
- Squared error is pulled by outliers; absolute error is more robust.
- A residual plot should be a patternless band; curves and funnels signal a model problem.
